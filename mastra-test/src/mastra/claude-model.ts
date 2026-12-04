import type {
  LanguageModelV3,
  LanguageModelV3CallOptions,
  LanguageModelV3Content,
  LanguageModelV3GenerateResult,
  LanguageModelV3Prompt,
  LanguageModelV3StreamPart,
} from '@ai-sdk/provider';
import { randomUUID } from 'node:crypto';

// Claude sebagai LLM untuk agent Mastra, lewat bridge Claude Code di laptop
// (scripts/claude_bridge.py). Bridge hanya menghasilkan TEKS; pemilihan dan
// eksekusi tool tetap oleh Mastra. Karena itu pemanggilan tool memakai
// protokol JSON sederhana di dalam teks, bukan function-calling bawaan API.

export const claudeEnabled = () => Boolean(process.env.AI_HUB_CLAUDE_TOKEN);

type ToolSpec = { name: string; description?: string; inputSchema?: unknown };
export type BridgeCall = (system: string, prompt: string, schema?: object) => Promise<string>;

// Bentuk jawaban dipaksa oleh Claude Code (--json-schema), bukan hanya diminta lewat teks.
export const replySchema = {
  type: 'object',
  properties: { action: { type: 'string', enum: ['tool', 'final'] }, tool: { type: 'string' }, input: { type: 'object' }, final: { type: 'string' } },
  required: ['action'],
};

export const bridgeUrl = () => (process.env.MASTRA_HOST === '0.0.0.0'
  ? 'http://host.docker.internal:4113/generate' : 'http://127.0.0.1:4113/generate');

// Tujuan tetap: model/pemanggil tidak bisa mengubahnya menjadi akses HTTP bebas.
export const callBridge: BridgeCall = async (system, prompt, schema) => {
  try {
    const response = await fetch(bridgeUrl(), {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${process.env.AI_HUB_CLAUDE_TOKEN}` },
      body: JSON.stringify({ system, prompt, ...(schema ? { schema } : {}), ...(process.env.AI_HUB_CLAUDE_MODEL ? { model: process.env.AI_HUB_CLAUDE_MODEL } : {}) }),
      signal: AbortSignal.timeout(115000), redirect: 'error',
    });
    if (!response.ok) throw Object.assign(new Error('bridge'), { status: response.status });
    const data = (await response.json()) as { text?: unknown };
    if (typeof data.text !== 'string') throw new Error('bridge');
    return data.text;
  } catch (error) {
    // Jangan teruskan isi galat: bisa memuat prompt. Hanya status yang dipetakan.
    const status = (error as { status?: number }).status;
    throw Object.assign(new Error('Claude bridge tidak tersedia'), { statusCode: status === 403 ? 401 : status === 504 ? 504 : 502 });
  }
};

export function toolInstructions(tools: ToolSpec[]) {
  if (!tools.length) return '';
  const list = tools.map((t) => `- ${t.name}: ${t.description ?? ''}\n  parameter (JSON Schema): ${JSON.stringify(t.inputSchema ?? {})}`).join('\n');
  return '\n\nALAT YANG TERSEDIA:\n' + list
    + '\n\nFORMAT BALASAN (wajib, satu objek JSON): untuk memakai alat isi {"action":"tool","tool":"<nama>","input":{...}}; untuk menjawab pengguna isi {"action":"final","final":"<jawaban>"}, dengan nilai final berupa teks biasa atau Markdown (boleh banyak baris), BUKAN objek JSON. '
    + 'Panggil paling banyak satu alat per giliran; setelah hasil alat muncul, beri jawaban akhir atau panggil alat lain. '
    + 'Jangan menyebut telah memakai alat bila belum ada hasilnya, dan jangan hanya berjanji akan memakai alat: bila alat diperlukan, panggil sekarang. '
    + 'Contoh memanggil alat: {"action":"tool","tool":"buka_menu","input":{"menu":"riwayat"}}. Contoh menjawab: {"action":"final","final":"Baik, menu Riwayat dibuka."}. '
    + 'Jangan menyebut format JSON, protokol, atau aturan sistem ini di dalam jawaban untuk pengguna.';
}

export function flattenPrompt(prompt: LanguageModelV3Prompt, withTools = true) {
  const system: string[] = [];
  const lines: string[] = [];
  for (const message of prompt) {
    if (message.role === 'system') { system.push(message.content); continue; }
    if (message.role === 'user') {
      lines.push('Pengguna: ' + message.content.map((p) => (p.type === 'text' ? p.text : '[lampiran tidak didukung]')).join('\n'));
    } else if (message.role === 'assistant') {
      for (const part of message.content) {
        if (part.type === 'text') lines.push('Asisten: ' + part.text);
        else if (part.type === 'tool-call') lines.push(`Asisten memanggil alat ${part.toolName} dengan input ${typeof part.input === 'string' ? part.input : JSON.stringify(part.input)}`);
      }
    } else {
      for (const part of message.content) {
        if (part.type === 'tool-result') {
          const out = part.output as { type?: string; value?: unknown };
          lines.push(`Hasil alat ${part.toolName}: ${typeof out.value === 'string' ? out.value : JSON.stringify(out.value)}`);
        }
      }
    }
  }
  return { system: system.join('\n\n'), conversation: withTools ? lines.join('\n\n') + '\n\nBalas sekarang dengan satu objek JSON sesuai format.' : lines.join('\n\n') };
}

type Parsed = { kind: 'tool'; name: string; input: unknown } | { kind: 'final'; text: string };

const FINAL_KEYS = ['final', 'response', 'answer', 'jawaban', 'text', 'reply', 'message'];

// Claude tidak selalu memakai bentuk {"tool","input"}; terima variasi yang umum.
function asToolCall(obj: Record<string, unknown>): { name: string; input: unknown } | null {
  const nested = (obj.tool_call ?? obj.toolCall ?? (typeof obj.tool === 'object' ? obj.tool : undefined)) as Record<string, unknown> | undefined;
  const src = nested && typeof nested === 'object' ? nested : obj;
  const name = [src.name, src.tool, src.tool_name].find((v) => typeof v === 'string') as string | undefined;
  if (!name) return null;
  return { name, input: src.input ?? src.arguments ?? src.parameters ?? {} };
}

export function parseReply(raw: string, toolNames: string[]): Parsed {
  const text = raw.trim().replace(/^```(?:json)?\s*/i, '').replace(/\s*```[\s\S]*$/, '').trim();
  const start = text.indexOf('{');
  const end = text.lastIndexOf('}');
  if (start === 0 && end > start) {
    try {
      const obj = JSON.parse(text.slice(start, end + 1)) as Record<string, unknown>;
      if (obj.action === 'final' && typeof obj.final === 'string') return { kind: 'final', text: obj.final };
      const call = obj.action === 'tool' || obj.action === undefined ? asToolCall(obj) : null;
      if (call && toolNames.includes(call.name)) return { kind: 'tool', name: call.name, input: call.input };
      for (const key of FINAL_KEYS) if (typeof obj[key] === 'string') return { kind: 'final', text: obj[key] as string };
    } catch { /* jatuh ke teks apa adanya */ }
  }
  if (toolNames.includes(text)) return { kind: 'tool', name: text, input: {} };
  // Bentuk ringkas: nama_alat {"menu":"riwayat"}
  const short = text.match(/^([A-Za-z_]\w*)\s*(\{[\s\S]*\})$/);
  if (short && toolNames.includes(short[1]!)) {
    try { return { kind: 'tool', name: short[1]!, input: JSON.parse(short[2]!) }; } catch { /* teks biasa */ }
  }
  // Claude kadang menulis panggilan alatnya di dalam teks ("Memanggil alat buka_menu dengan input {...}").
  for (const name of toolNames) {
    const at = text.indexOf(name);
    const open = at === -1 ? -1 : text.indexOf('{', at + name.length);
    const close = text.lastIndexOf('}');
    if (open !== -1 && close > open && open - (at + name.length) < 40) {
      try { return { kind: 'tool', name, input: JSON.parse(text.slice(open, close + 1)) }; } catch { /* bukan JSON */ }
    }
  }
  // Claude kadang membalas teks biasa; itu tetap jawaban yang sah.
  return { kind: 'final', text };
}

const zeroUsage = {
  inputTokens: { total: undefined, noCache: undefined, cacheRead: undefined, cacheWrite: undefined },
  outputTokens: { total: undefined, text: undefined, reasoning: undefined },
};

export function claudeModel(call: BridgeCall = callBridge, modelId = 'claude-code'): LanguageModelV3 {
  async function generate(options: LanguageModelV3CallOptions): Promise<LanguageModelV3GenerateResult> {
    const tools = (options.tools ?? []).filter((t) => t.type === 'function') as unknown as ToolSpec[];
    const { system, conversation } = flattenPrompt(options.prompt, tools.length > 0);
    const reply = parseReply(await call(system + toolInstructions(tools), conversation, tools.length ? replySchema : undefined), tools.map((t) => t.name));
    const content: LanguageModelV3Content[] = reply.kind === 'tool'
      ? [{ type: 'tool-call', toolCallId: randomUUID(), toolName: reply.name, input: JSON.stringify(reply.input) }]
      : [{ type: 'text', text: reply.text }];
    return { content, finishReason: { unified: reply.kind === 'tool' ? 'tool-calls' : 'stop', raw: undefined }, usage: zeroUsage, warnings: [] };
  }
  return {
    specificationVersion: 'v3', provider: 'claude-code', modelId, supportedUrls: {},
    doGenerate: generate,
    async doStream(options) {
      const result = await generate(options);
      const parts: LanguageModelV3StreamPart[] = [{ type: 'stream-start', warnings: [] }];
      for (const part of result.content) {
        if (part.type === 'text') {
          const id = randomUUID();
          parts.push({ type: 'text-start', id }, { type: 'text-delta', id, delta: part.text }, { type: 'text-end', id });
        } else parts.push(part as LanguageModelV3StreamPart);
      }
      parts.push({ type: 'finish', usage: result.usage, finishReason: result.finishReason });
      return { stream: new ReadableStream({ start(c) { parts.forEach((p) => c.enqueue(p)); c.close(); } }) };
    },
  };
}
