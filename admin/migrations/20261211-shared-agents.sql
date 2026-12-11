-- Jalankan sekali melalui SQL Editor setelah meninjau perubahan.
-- Hanya memperluas format kredensial; tidak mengubah RLS/hak akses/data.
begin;
alter table public.shared_ai_keys drop constraint if exists shared_ai_keys_format_check;
alter table public.shared_ai_keys add constraint shared_ai_keys_format_check
  check (format in ('assemblyai', 'openai', 'gemini', 'anthropic', 'mastra-agent', 'agentic'));
commit;
