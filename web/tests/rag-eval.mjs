// node web/tests/rag-eval.mjs [folder-berisi-rag-core.js-dan-rag-seed.js]
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

const dir = process.argv.slice(2).find((a) => !a.startsWith('--'));
const base = dir ? pathToFileURL(`${resolve(dir)}/`) : new URL('../public/', import.meta.url);
const { search } = await import(new URL('rag-core.js', base));
const { SEED_DOCS } = await import(new URL('rag-seed.js', base));
const set = JSON.parse(readFileSync(new URL('rag-eval.json', import.meta.url), 'utf8'));
const docs = SEED_DOCS.filter((d) => d.scope === 'all' || d.scope === 'perawat');

export function evaluate(cases) {
  let n = 0, hit1 = 0, hit3 = 0, neg = 0, negOk = 0, shown = 0, relevant = 0;
  const miss = [];
  for (const [q, want] of cases) {
    const got = search(q, docs, { k: 3 }).map((h) => h.docId);
    if (!want.length) { neg++; if (!got.length) negOk++; else miss.push([q, got]); continue; }
    n++;
    if (want.includes(got[0])) hit1++;
    if (got.some((g) => want.includes(g))) hit3++; else miss.push([q, got]);
    shown += got.length; relevant += got.filter((g) => want.includes(g)).length;
  }
  return { soal: n, benarUrutanPertama: hit1, benarTigaTeratas: hit3, tanpaRujukanBenar: `${negOk}/${neg}`,
    rujukanTepat: `${relevant}/${shown}`, miss };
}
for (const name of ['latih', 'uji']) {
  const r = evaluate(set[name]);
  console.log(name, JSON.stringify({ ...r, miss: undefined }));
  if (name === 'latih' || process.argv.includes('--rinci')) r.miss.forEach((m) => console.log('  meleset:', m[0], '->', m[1].join(',')));
}
