import sys,pathlib,json,re
sys.path.insert(0,'docs/.work-speech/lib')
from docx import Document
R=pathlib.Path(__file__).parent
old=Document(R/'live-before-completion.docx');new=Document('Audit-PA-2026-12-15/NAWALA-D3-Revisi-Audit.docx')
mp=json.loads(pathlib.Path('Audit-PA-2026-12-15/Daftar-pustaka-dan-pemetaan.json').read_text(encoding='utf-8'))['mapping']
renumber=lambda t:re.sub(r'\[(\d+)\]',lambda m:'['+str(mp[m[1]])+']' if m[1] in mp else m[0],t)
cites=[('['+k+']','[NAWALA_REF_'+k+']') for k in mp if int(k)<=27]
cites += [('[NAWALA_REF_'+k+']','['+str(v)+']') for k,v in mp.items() if int(k)<=27]
(R/'citation-replacements.json').write_text(json.dumps(cites,ensure_ascii=False),encoding='utf-8')
mapping={129:103,134:108,185:183,194:192,195:193,204:201,215:210,219:214,221:216,269:245,279:255,299:275,300:276,302:278,313:285,319:290,321:292,331:298,332:299,335:302,356:319,387:336,396:344,397:345,398:346,399:347,401:349,407:354,408:355}
changes=[]
for oi,ni in mapping.items():changes.append([renumber(old.paragraphs[oi].text),new.paragraphs[ni].text])
changes.append([renumber(old.paragraphs[393].text),new.paragraphs[340].text+' '+new.paragraphs[341].text])
changes.append([renumber(old.paragraphs[212].text),'5. Evaluasi eksploratif memakai 20 unit audio: delapan rekaman manusia dan dua belas audio TTS dengan dialog fiktif. Label usia dan jenis kelamin sintetis merupakan atribut skenario. Kondisi D35/D50/D60 merupakan simulasi derau; jumlah unit tidak disamakan dengan jumlah peserta manusia. Hasil dipisahkan berdasarkan jenis sumber [31].'])
changes.append([renumber(old.paragraphs[208].text),'1. Aplikasi berjalan pada Android dan dirancang untuk merekam percakapan perawat-pasien. STT serta penyusunan draf dilakukan setelah perekaman selesai. Audio TTS digunakan sebagai bahan eksperimen simulasi, bukan pengganti bukti percakapan pelayanan nyata.'])
changes.append([renumber(old.paragraphs[323].text),new.paragraphs[293].text])
changes.append(['Irfan et al.','Khatim et al.'])
changes.append(['agent Mastra','agen Mastra'])
(R/'body-replacements.json').write_text(json.dumps(changes,ensure_ascii=False),encoding='utf-8')
(R/'tail-anchor.txt').write_text(renumber(old.paragraphs[413].text),encoding='utf-8')
print('citation operations',len(cites),'paragraph operations',len(changes))
