import requests,pathlib,sys
sys.stdout.reconfigure(encoding='utf-8')
root=pathlib.Path(__file__).parent
r=requests.get('https://docs.google.com/document/d/1Ss47KlCuX3dhKs1KynghFTvC-RYY7q-U9IJm19P7qZo/export?format=txt',timeout=30)
r.raise_for_status()
text=r.content.decode('utf-8-sig')
(root/'current.txt').write_text(text,encoding='utf-8')
print('Cover clean:',text.startswith('PROYEK AKHIR'))
print('Image placeholders:',text.count('NAWALA_GAMBAR_'))
print('Original section restored:', 'mempertahankan tangkapan layar dari versi awal' in text)
