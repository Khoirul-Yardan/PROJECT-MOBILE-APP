import { writeFileSync } from 'node:fs';
import { SEED_DOCS } from '../web/public/rag-seed.js';
const q = (s) => `'${String(s).replace(/\\/g, '\\\\').replace(/'/g, "\\'").replace(/\$/g, '\\$').replace(/\n/g, '\\n')}'`;
const docs = SEED_DOCS.filter((d) => d.scope === 'all' || d.scope === 'perawat');
const body = docs.map((d) => `  {\n${['id', 'title', 'keywords', 'source', 'text'].map((k) => `    '${k}': ${q(d[k])},`).join('\n')}\n  },`).join('\n');
writeFileSync('app/lib/services/bpjs_rag_seed.dart',
  `// Dihasilkan dari web/public/rag-seed.js lewat \`node tool/bangkitkan_rag_dart.mjs\`. Jangan disunting.\nconst List<Map<String, String>> bpjsRagSeed = [\n${body}\n];\n`);
console.log(docs.length, 'dokumen');
