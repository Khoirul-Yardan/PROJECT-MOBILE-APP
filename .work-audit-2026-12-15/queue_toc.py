import pathlib,json
R=pathlib.Path(__file__).parent
x=json.loads((R/'paragraph-index.json').read_text(encoding='utf-8'))
jobs=[
 {'action':'click','selector':'[role=menuitem]:has-text("Hapus kolom")'},
 {'action':'find','text':x['old'][246]},
 {'action':'keys','keys':['ArrowRight','Control+Enter']},
 {'action':'find','text':x['old'][411]},
 {'action':'keys','keys':['ArrowRight','Control+Enter']},
 {'action':'click','selector':'.navigation-item:has-text("DAFTAR ISI")'},
 {'action':'click_at','x':600,'y':325},
 {'action':'query','selector':'[class*="toc"]'},
 {'action':'screenshot','name':'toc-active'},
]
for i,j in enumerate(jobs,81):(R/f'job-{i:03}.json').write_text(json.dumps(j),encoding='utf-8')
