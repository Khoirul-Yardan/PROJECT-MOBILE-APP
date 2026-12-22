// Format OpenAI dipakai banyak layanan. Pilih katalog berdasarkan host koneksi.
export function catalog(entry) {
  let host;
  try { host = new URL(entry.endpoint).hostname; } catch { return 'custom'; }
  if (entry.format === 'gemini' && host === 'generativelanguage.googleapis.com') return 'Gemini';
  if (entry.format === 'anthropic' && host === 'api.anthropic.com') return 'Claude';
  if (entry.format !== 'openai') return 'custom';
  return new Map([
    ['api.openai.com','OpenAI'], ['api.groq.com','Groq'],
    ['openrouter.ai','OpenRouter'], ['inference-api.nousresearch.com','Nous'],
  ]).get(host) || 'custom';
}

export function chatModel(entry, model) {
  const id = model?.id;
  if (typeof id !== 'string' || !id || model.active === false) return false;
  const outputs = model.architecture?.output_modalities;
  if (Array.isArray(outputs) && !outputs.includes('text')) return false;
  if (/(?:^|[/:._-])(?:embedding|embed|whisper|tts|transcribe|realtime|audio|image|imagen|video|moderation|search-preview|guard|rerank|sora|codex)(?:[/:._-]|$)/i.test(id)) return false;
  switch (catalog(entry)) {
    case 'Gemini': return /^gemini-/i.test(id);
    case 'Claude': return /^claude-/i.test(id);
    case 'OpenAI': return /^(?:ft:)?(?:gpt-|chatgpt-|o\d)/i.test(id);
    case 'Groq': return entry.id !== 'groq' || /^(?:meta-llama\/)?llama-?/i.test(id);
    default: return true;
  }
}
