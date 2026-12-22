import requests,hashlib,pathlib
for id in ['1MW7lnPYJaxeUJTCyeVxH9vCnC5mX4XM2','1fqIKaWkDKm3CcuzGQhribxgLGxXDChfy']:
 r=requests.get('https://drive.google.com/uc',params={'export':'download','id':id},timeout=40)
 r.raise_for_status()
 print(id,r.headers.get('Content-Type'),len(r.content),'same_cached',hashlib.sha256(r.content).digest()==hashlib.sha256(pathlib.Path('.work-audit-2026-12-15/'+id+'.pdf').read_bytes()).digest())
 assert r.content.startswith(b'%PDF')
 pathlib.Path('.work-methods-19dec/'+id+'.pdf').write_bytes(r.content)
