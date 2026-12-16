import pathlib,json,sys,ast,statistics,hashlib,csv,importlib.metadata,re
import jiwer,numpy as np
from scipy.stats import wilcoxon
ROOT=pathlib.Path.cwd();R=pathlib.Path(__file__).parent;O=ROOT/'Audit-PA-2026-12-15';DX=ROOT/'data-penelitian/uji20-aai-20261202'
sys.path.insert(0,str(ROOT/'tool/sintesis'))
from skor import norm
tree=ast.parse((ROOT/'tool/sintesis/uji20_aai.py').read_text(encoding='utf-8'))
selected=ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['acuan','naskah_txt']],type_ignores=[])
env={'DX':DX,'UC':ROOT/'data-penelitian/uji-campuran-20261125','V3':ROOT/'data-penelitian/suara-sintetis-v3','ROOT':ROOT,'json':json,'pathlib':pathlib,'re':re}
exec(compile(selected,'acuan_readonly','exec'),env)
M=json.loads((DX/'manifest.json').read_text(encoding='utf-8'));S=json.loads((DX/'stt.json').read_text(encoding='utf-8'));H=json.loads((DX/'metode.json').read_text(encoding='utf-8'));A=json.loads((DX/'analisis.json').read_text(encoding='utf-8'))
rows=[];diff=[]
for e,a in zip(M,A['peserta']):
 ref,status=env['acuan'](e['kode'],e['kondisi']);r=' '.join(norm(ref));stt=S['uji/'+e['kode']+'|N0']['text'];hyp=' '.join(norm(stt));sc=jiwer.process_words(r,hyp or 'x');runs=[x for x in H['entri'][e['kode']]['llm_l'] if x.get('model')==A['model'] and x['status']=='success'];llm=statistics.mean(jiwer.wer(r,' '.join(norm(x['teks'])) or 'x')*100 for x in runs)
 row=dict(no=e['no'],kode=e['kode'],jenis=e['jenis'],status_acuan=status,n_ref=len(norm(ref)),sub=sc.substitutions,hapus=sc.deletions,sisip=sc.insertions,wer_stt=sc.wer*100,wer_llm=llm,runs=len(runs),acuan_sha256=hashlib.sha256(ref.encode()).hexdigest())
 rows.append(row)
 if abs(row['wer_stt']-a['stt']['wer'])>1e-8 or abs(llm-a['met']['llm']['wer'])>1e-8:diff.append(e['kode'])
with (O/'Audit-angka-lokal.csv').open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
checks=dict(rows=len(rows),mismatches=diff,source_hashes={n:hashlib.sha256((DX/n).read_bytes()).hexdigest() for n in ['manifest.json','stt.json','metode.json','analisis.json']},versions={n:importlib.metadata.version(n) for n in ['jiwer','numpy','scipy']},groups={})
for kind in ['semua','rekaman','sintetis']:
 sub=[x for x in rows if kind=='semua' or x['jenis']==kind];checks['groups'][kind]=dict(n=len(sub),stt=statistics.mean(x['wer_stt'] for x in sub),llm=statistics.mean(x['wer_llm'] for x in sub),pooled_stt=sum(x['sub']+x['hapus']+x['sisip'] for x in sub)/sum(x['n_ref'] for x in sub)*100)
(O/'Verifikasi-data-lokal.json').write_text(json.dumps(checks,indent=2),encoding='utf-8');print(json.dumps(checks,indent=2))
