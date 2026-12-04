import { Mastra } from '@mastra/core/mastra';
import { registerApiRoute } from '@mastra/core/server';
import { agent, models } from './agents/ai-hub.ts';
import { claudeAgent, claudeTools } from './agents/claude.ts';
import { koreksiAgent } from './agents/koreksi.ts';
import { agentTools } from './tools/ai-hub.ts';
import { markerFor, matchMenuCommand, navigationMarker } from './tools/sistem.ts';
import { claudeEnabled } from './claude-model.ts';
import { bridgeReady, replyWithFallback } from './cadangan.ts';
import { capabilities, handleChat, protocol } from './http.ts';
import { connectionRoutes } from './connection-adapter.ts';
import { desktopTool, desktopEnabled, handleDesktopCommand } from './tools/desktop.ts';

// Bila bridge Claude aktif (AI_HUB_CLAUDE_TOKEN), koneksi agent memakai Claude
// sebagai LLM dan tool sistem; bila tidak, perilaku lama (Gemini) tetap.
const useClaude = claudeEnabled();
const connectionAgent = useClaude ? claudeAgent : agent;
const connectionTools = useClaude ? claudeTools : agentTools;

export const mastra = new Mastra({
  agents: { agent, claudeAgent, koreksiAgent },
  tools: { ...connectionTools, ...(desktopEnabled() ? { computer: desktopTool } : {}) },
  // Chat history belongs to the signed-in NAWALA account, never a shared
  // Mastra memory or trace store. Even provider errors can contain prompts.
  logger: false,
  server: {
    host: process.env.MASTRA_HOST || '127.0.0.1',
    port: 4111,
    apiRoutes: [
      ...connectionRoutes({
        id: 'ai-hub', name: 'Mastra',
        // Provider tidak diumumkan agar label di Chat cukup "Mastra"; LLM dicatat di docs/MASTRA-CLAUDE.md.
        provider: undefined,
        model: useClaude ? 'claude' : models[0].id,
        token: () => process.env.AI_HUB_AGENT_TOKEN,
        skills: Object.entries({ ...connectionTools, ...(desktopEnabled() ? { computer: desktopTool } : {}) }).map(([name, tool]) => ({ id: tool.id, name, description: tool.description })),
        generate: async messages => {
          const desktop = await handleDesktopCommand(messages.at(-1)!.content);
          if (desktop !== null) return desktop;
          const direct = useClaude ? matchMenuCommand(messages.at(-1)!.content) : null;
          if (direct) return `Baik, saya bukakan ${direct.arti}.

${markerFor(direct.rute)}`;
          const input = messages.map(m => m.role === 'system' ? { role: 'system' as const, content: m.content }
            : m.role === 'assistant' ? { role: 'assistant' as const, content: m.content }
            : { role: 'user' as const, content: m.content });
          const run = async (target: typeof agent | typeof claudeAgent) => {
            const result = await target.generate(input, { maxSteps: 5, abortSignal: AbortSignal.timeout(110000) });
            const marker = target === claudeAgent ? navigationMarker(result as Parameters<typeof navigationMarker>[0]) : '';
            return marker ? `${result.text}\n\n${marker}` : result.text;
          };
          if (!useClaude) return run(connectionAgent);
          return replyWithFallback({
            ready: () => bridgeReady(),
            claude: () => run(claudeAgent),
            // Bawaan hanya Claude; pindah ke Gemini harus diminta pemilik server.
            gemini: process.env.MASTRA_CADANGAN_GEMINI === '1' && process.env.GOOGLE_API_KEY ? () => run(agent) : undefined,
          });
        },
      }),
      // Eksperimen PA: koreksi STT oleh LLM lewat Mastra (hanya bila bridge Claude aktif).
      ...(useClaude ? connectionRoutes({
        id: 'koreksi-stt', name: 'Mastra Koreksi STT', model: 'claude',
        token: () => process.env.AI_HUB_AGENT_TOKEN, skills: [],
        generate: async messages => (await koreksiAgent.generate(
          messages.map(m => m.role === 'system' ? { role: 'system' as const, content: m.content }
            : m.role === 'assistant' ? { role: 'assistant' as const, content: m.content }
            : { role: 'user' as const, content: m.content }),
          { maxSteps: 1, abortSignal: AbortSignal.timeout(110000) })).text,
      }) : []),
      registerApiRoute('/ai-hub/health', { method: 'GET', handler: async (c) => c.json({ protocol, ok: true, llm: useClaude ? 'claude-code' : 'gemini', ...(useClaude ? { bridge: await bridgeReady() } : {}) }) }),
      registerApiRoute('/ai-hub/capabilities', { method: 'GET', handler: async (c) => c.json(capabilities()) }),
      registerApiRoute('/ai-hub/chat', { method: 'POST', handler: async (c) => handleChat(c.req.raw) }),
    ],
  },
});
