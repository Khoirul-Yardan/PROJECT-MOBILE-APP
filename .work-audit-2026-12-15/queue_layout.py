import pathlib,json
R=pathlib.Path(__file__).parent
x=json.loads((R/'paragraph-index.json').read_text(encoding='utf-8'))
jobs=[
 {'action':'find','text':x['new'][398]},
 {'action':'keys','keys':['ArrowLeft','Control+ArrowUp','Control+ArrowUp','Control+Enter']},
 {'action':'find','text':x['new'][410]},
 {'action':'keys','keys':['ArrowLeft','Control+ArrowUp','Control+Enter']},
 {'action':'find','text':'Lampiran memuat identitas 20 unit audio dan status acuannya, format catatan evaluasi, serta contoh keluaran dokumentasi fiktif.'},
 {'action':'keys','keys':['ArrowLeft','Control+ArrowUp','Control+Enter']},
 {'action':'find','text':x['old'][250]},
 {'action':'keys','keys':['ArrowLeft','Control+ArrowUp','Control+Enter']},
 {'action':'find','text':x['new'][362]},
 {'action':'keys','keys':['ArrowLeft','Control+ArrowUp','Control+Enter']},
 {'action':'click','selector':'.navigation-item:has-text("DAFTAR ISI")'},
 {'action':'screenshot','name':'toc-location'},
]
for i,j in enumerate(jobs,27):(R/f'job-{i:03}.json').write_text(json.dumps(j),encoding='utf-8')
