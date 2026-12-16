import pathlib,json
R=pathlib.Path(__file__).parent
x=json.loads((R/'paragraph-index.json').read_text(encoding='utf-8'))
jobs=[]
def font(size):
 jobs.extend([{'action':'click','selector':'input[aria-label="Ukuran font"]'},{'action':'keys','keys':['Control+a']},{'action':'text','text':str(size)},{'action':'keys','keys':['Enter']}])
for label in ['Manusia — STT','Manusia — LLM']:
 jobs.extend([{'action':'find','text':label},{'action':'keys','keys':['ArrowRight','Tab','Tab','Home','Shift+End']}]);font(9)
jobs.append({'action':'screenshot','name':'diagram-font-check'})
jobs.append({'action':'find','text':'BAB 5 PENUTUP'});font(14)
jobs.extend([{'action':'find','text':x['new'][410]},{'action':'keys','keys':['ArrowLeft','Control+ArrowUp','Home','Shift+End']}]);font(14)
jobs.extend([{'action':'find','text':'Lampiran memuat identitas 20 unit audio dan status acuannya, format catatan evaluasi, serta contoh keluaran dokumentasi fiktif.'},{'action':'keys','keys':['ArrowLeft','Control+ArrowUp','Home','Shift+End']}]);font(14)
jobs.append({'action':'export_pdf','name':'live-layout-formatted'})
jobs.append({'action':'export','name':'live-formatted'})
jobs.append({'action':'quit'})
for i,j in enumerate(jobs,39):(R/f'job-{i:03}.json').write_text(json.dumps(j),encoding='utf-8')
print('last job',38+len(jobs))
