import pathlib,json
R=pathlib.Path(__file__).parent
jobs=[
 {'action':'click','selector':'text="Times New Roman"'},
 {'action':'click','selector':'input[aria-label="Ukuran font"]'},
 {'action':'keys','keys':['Control+a']},
 {'action':'text','text':'12'},
 {'action':'keys','keys':['Enter','ArrowRight']},
 {'action':'replace','file':'list-replacements.json'},
 {'action':'find','text':(R/'list-last.txt').read_text(encoding='utf-8')},
 {'action':'clipboard','file':'list-b2.html'},
 {'action':'export_pdf','name':'live-final'},
 {'action':'export','name':'live-final'},
]
for i,j in enumerate(jobs,102):(R/f'job-{i:03}.json').write_text(json.dumps(j),encoding='utf-8')
