import pathlib,json
R=pathlib.Path(__file__).parent
x=json.loads((R/'paragraph-index.json').read_text(encoding='utf-8'))
changes=[['WER (%) — panjang batang sebanding dengan nilai','WER (%) — skala relatif']]
for label,val in [('Manusia — STT','12,43'),('Manusia — LLM','11,76'),('TTS — STT','4,62'),('TTS — LLM','2,23'),('Gabungan — STT','7,75'),('Gabungan — LLM','6,04')]:changes.append([label,label+' ('+val+'%)'])
lengths={37:25,35:24,23:16,18:12,14:9,7:4}
changes += [['▰'*n,'BAR_NAWALA_'+str(n)] for n in lengths]
changes += [['BAR_NAWALA_'+str(n),'▰'*v] for n,v in lengths.items()]
(R/'chart-fixes.json').write_text(json.dumps(changes,ensure_ascii=False),encoding='utf-8')
jobs=[
 {'action':'find','text':x['old'][250]},
 {'action':'keys','keys':['ArrowLeft','Control+Shift+ArrowUp','Control+Shift+ArrowUp','Backspace']},
 {'action':'find','text':x['new'][362]},
 {'action':'keys','keys':['ArrowLeft','Control+ArrowUp','Home','Backspace','Backspace']},
 {'action':'replace','file':'chart-fixes.json'},
 {'action':'find','text':'Manusia — STT (12,43%)'},
 {'action':'keys','keys':['ArrowRight','Tab','Tab','Shift+F10']},
 {'action':'labels'},
 {'action':'screenshot','name':'chart-column-menu'},
]
for i,j in enumerate(jobs,72):(R/f'job-{i:03}.json').write_text(json.dumps(j),encoding='utf-8')
