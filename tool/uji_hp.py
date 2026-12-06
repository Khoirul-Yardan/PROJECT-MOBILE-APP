"""Kontrol UI perangkat uji; screenshot disimpan lokal tanpa log transkrip."""
import subprocess
import sys
import re
import time
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ADB = r'C:/Users/ACER NITRO/AppData/Local/Android/sdk/platform-tools/adb.exe'
OUT = Path(__file__).resolve().parent.parent / 'Dokumentasi/Uji-Flutter-HP-20261108'
def adb(*args):
    return subprocess.check_output([ADB, '-s', '121512545R002640', *args], timeout=40)
def dump():
    adb('shell','uiautomator','dump','/sdcard/pa-ui-20261108.xml')
    data=adb('exec-out','cat','/sdcard/pa-ui-20261108.xml')
    (OUT/'ui-current.xml').write_bytes(data)
    return ET.fromstring(data)
def tap(n):
    a,b,c,d=map(int,re.findall(r'\d+',n.get('bounds')))
    adb('shell','input','tap',str((a+c)//2),str((b+d)//2))

if __name__ == '__main__':
    action=sys.argv[1]
    if action=='screen':
        (OUT/(sys.argv[2]+'.png')).write_bytes(adb('exec-out','screencap','-p'))
    elif action=='tap':
        matches=[n for n in dump().iter('node') if sys.argv[2] in (n.get('text','')+' '+n.get('content-desc','')+' '+n.get('hint',''))]
        if not matches: raise RuntimeError('Kontrol tidak terlihat')
        tap(matches[-1])
    elif action=='point': adb('shell','input','tap',sys.argv[2],sys.argv[3])
    elif action=='swipe': adb('shell','input','swipe','450','1700','450','650','400')
    elif action=='back': adb('shell','input','keyevent','4')
    elif action=='dump':
        nodes=list(dump().iter('node'))
        print('UI tersimpan; nodes:',len(nodes))
    elif action=='type': adb('shell','input','text',sys.argv[2].replace(' ','%s'))
    elif action=='fill':
        nodes=[n for n in dump().iter('node') if n.get('class')=='android.widget.EditText']
        tap(nodes[int(sys.argv[2])])
        time.sleep(.5)
        adb('shell','input','text',sys.argv[3].replace(' ','%s'))
        adb('shell','input','keyevent','4')
    elif action=='bots':
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser=p.chromium.connect_over_cdp('http://127.0.0.1:9233')
            page=browser.contexts[0].pages[0]
            page.evaluate("location.hash='#/bots'")
            page.locator('.agent-card').filter(has_text='Bot BPJS').click(timeout=15000)
    elif action=='archive':
        dirs=adb('shell','run-as','com.aihub.ai_hub','find','files/bpjs_research','-mindepth','2','-maxdepth','2','-type','d').decode().splitlines()
        for d in dirs:
            if not d.split('/')[-1].startswith('179414'): continue
            files=adb('shell','run-as','com.aihub.ai_hub','find',d,'-name','*.json').decode().splitlines()
            events=[]
            for f in sorted(files):
                events.append(json.loads(adb('exec-out','run-as','com.aihub.ai_hub','cat',f)))
            target=OUT/'arsip'/d.split('/')[-1]
            target.mkdir(parents=True,exist_ok=True)
            (target/'data.json').write_text(json.dumps({'archive_id':d.split('/')[-1],'events':events},ensure_ascii=False,indent=2),encoding='utf-8')
            print([(e['stage'],e['data'].get('status'),e['data'].get('run')) for e in events])
    time.sleep(.7)
    print('OK',action)
