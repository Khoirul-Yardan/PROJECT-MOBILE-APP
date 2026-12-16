import pathlib,json
R=pathlib.Path(__file__).parent
jobs=[
 {'action':'click','selector':'.navigation-item:has-text("DAFTAR ISI")'},
 {'action':'click_at','x':600,'y':325},
 {'action':'keys','keys':['Escape','Home']+['Control+Shift+ArrowDown']*57},
 {'action':'screenshot','name':'toc-selection'},
 {'action':'click','selector':'[aria-label="Font"]'},
 {'action':'labels'},
 {'action':'screenshot','name':'font-menu'},
]
for i,j in enumerate(jobs,95):(R/f'job-{i:03}.json').write_text(json.dumps(j),encoding='utf-8')
