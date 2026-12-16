import pathlib,json,sys
R=pathlib.Path('.work-audit-2026-12-15')
def put(n,action,**kw):
 p=R/f'job-{n:03}.json'
 assert not p.exists(),p
 p.write_text(json.dumps({'action':action,**kw},ensure_ascii=False),encoding='utf-8')
