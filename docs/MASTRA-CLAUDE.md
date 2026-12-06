# Mastra dengan Claude sebagai LLM

Tanggal: 18 November 2026. Status: lokal, Docker + bridge laptop. Keputusan: K-022.

## Cara kerja

```
HP/Chat web -> nginx /mastra -> container Mastra (agent + tool)
                                   -> host.docker.internal:4113 -> claude_bridge.py -> claude -p (langganan Claude)
```

- **Mastra** (`mastra-test/`) = agent, daftar tool/skills, koneksi satu-kode yang sudah ada. **LLM** = Claude. Container Linux tidak punya login Claude, jadi bridge di laptop memanggil `claude -p` sebagai mesin teks murni (`--tools ""`, tanpa MCP, tanpa sesi, folder kosong); token terpisah di `.env`.
- Bentuk jawaban dipaksa `--json-schema` ({action: tool|final}). Mastra yang menjalankan tool; Claude hanya memilih tool atau menjawab.
- Tool: `calculate`, `current_time`, `buka_menu`, `susun_dokumen`, `computer` (opt-in). Skills di Chat diambil dari discovery agent, jadi daftar ini muncul otomatis saat Chat dibuka.

## Menjalankan

Satu perintah (web + Mastra di Docker + bridge Claude, bawaan 8 jam):

```powershell
powershell -ExecutionPolicy Bypass -File mastra-test\jalankan.ps1
```

`-TanpaClaude` hanya menyalakan Docker; `-Bangun` membangun ulang image. Bridge TIDAK ikut menyala saat kontainer dinyalakan dari Docker Desktop. Selama bridge mati, agent asisten membalas petunjuk menyalakannya; tidak ada pesan yang dikirim ke penyedia lain. Cadangan Gemini hanya aktif bila `MASTRA_CADANGAN_GEMINI=1` ditulis di `mastra-test/.env`. Status: `http://localhost:8090/mastra/ai-hub/health` (`bridge: true/false`).

Cara manual:

```powershell
python mastra-test/scripts/claude_bridge.py --model sonnet --minutes 90   # terminal 1; token dibuat di .env pertama kali
docker compose -f web/docker-compose.yml --profile mastra up -d --build mastra   # terminal 2 (setelah token ada)
```

`--model` haiku (cepat, kurang patuh format), sonnet (disarankan), opus. Tanpa bridge/token, agent kembali ke Gemini. Hubungkan lewat kode koneksi seperti di `MASTRA-KONEKSI.md`; provider terbaca "Anthropic (Claude Code)".

## Perilaku yang diharapkan

- "buka riwayat" -> jawaban diakhiri penanda `[[aihub-buka:/history]]` (hanya rute daftar putih di `tools/sistem.ts`). Chat web (`agent-actions.js`) membaca penanda ini dan benar-benar berpindah halaman; rute dicek ulang pada daftar putih sisi web.
- Pertanyaan medis -> informasi umum, menolak diagnosis dan dosis, mengarahkan ke tenaga kesehatan.
- Transkrip ditempel (minimal dua baris "Perawat:/Pasien:") -> dialog pilihan: Susun dokumen pengkajian / Ringkas / Kirim apa adanya / Batal. Pilihan pertama menghasilkan dokumen 13 bagian pengkajian (K-017); bagian tak dibahas "Tidak disebutkan dalam percakapan."; tidak ada diagnosis; transkrip asli tetap terlihat.

## Perintah buka-menu: jalur langsung

Perintah yang jelas ("buka vpn", "tolong buka menu terminal ya", "ke pengaturan") dijalankan langsung oleh server tanpa LLM (`matchMenuCommand` di `tools/sistem.ts`): cepat dan tidak bergantung pada kepatuhan format Claude. Hanya cocok bila seluruh sisa kalimat adalah nama atau alias satu menu. Kalimat bebas ("saya mau cek koneksi vpn, bisa dibukakan?") tetap diserahkan ke agent Claude, yang diberi daftar menu NAWALA lengkap. Menu yang tidak ada dijawab dengan daftar menu yang tersedia.

## Agent koreksi STT (eksperimen PA)

Selain agent asisten (`ai-hub`), server menyediakan agent `koreksi-stt` di `/ai-hub/agents/koreksi-stt/chat` (token agent yang sama). Instruksinya adalah `BpjsAiService.correctionPrompt` (koreksi_llm_v1) apa adanya, tanpa alat dan tanpa memori; kesamaannya dengan Dart dijaga oleh `mastra-test/tests/koreksi.test.mjs`. Dipakai oleh `tool/uji_pembanding_metode.py` (lihat K-023).

## Batas

Langganan, bukan API: laptop menyala, kuota langganan terpakai, hanya pemakaian pribadi. Respons 5 sampai 40 detik (perintah buka-menu langsung: di bawah satu detik). System prompt dikirim ke Claude Code lewat berkas sementara, bukan argumen baris perintah, karena karakter seperti < > " dapat rusak di Windows. Claude kadang menyimpang dari format; sudah ada parser toleran dan tes (`tests/claude.test.mjs`), tetapi tidak 100%. Jangan memakai data pasien nyata. Untuk produksi/banyak pengguna gunakan API key Anthropic: cukup ganti `callBridge` di `src/mastra/claude-model.ts`.
