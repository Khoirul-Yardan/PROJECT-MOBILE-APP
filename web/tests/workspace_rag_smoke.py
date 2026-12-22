"""Workspace approval and OpenRouter RAG: real UI/adapter, fictional auth and HTTP."""
from functools import partial
from http.server import ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from ui_smoke import ROOT, DB, CREDENTIALS, QuietHandler


def main():
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=str(ROOT)))
    Thread(target=server.serve_forever, daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}'
    calls, errors = [], []
    db = DB.replace("from: () => __chain()", "from: (table) => { const chain=__chain(); if(table==='rag_documents') chain.then=(ok,bad)=>Promise.resolve(window.__ragFail ? {error:{message:'offline'}} : {data:[{id:'fixture',title:'Prosedur zefir dokumentasi',scope:'perawat',body:'Zefir: catat pernyataan pasien sesuai transkrip asli.',keywords:'zefir',source:'Panduan admin fiktif'}]}).then(ok,bad); return chain; }")
    credentials = CREDENTIALS.replace('export const saveCredential = async () => {};', '''export const saveCredential = async (entry, key) => {
      sessionStorage.setItem('__fixtureProviders',JSON.stringify([entry]));
      window.__savedCredential = {id:entry.id, key};
    };''')
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome')
            page = browser.new_page(viewport={'width':390,'height':844})
            page.on('pageerror', lambda e: errors.append(str(e)))
            def intercept(route):
                url = route.request.url
                if url == origin + '/db.js':
                    route.fulfill(content_type='text/javascript', body=db)
                elif url == origin + '/credentials.js':
                    route.fulfill(content_type='text/javascript', body=credentials)
                elif url == 'https://openrouter.ai/api/v1/auth/keys':
                    assert route.request.post_data_json['code_verifier'] == 'fixture-verifier'
                    route.fulfill(json={'key':'fixture-oauth-key'})
                elif url == 'https://openrouter.ai/api/v1/chat/completions':
                    calls.append(route.request.post_data_json)
                    route.fulfill(json={'choices':[{'message':{'content':'Jawaban fixture [S1].'}}]})
                elif url.startswith(origin):
                    route.continue_()
                else:
                    route.fulfill(content_type='text/javascript', body='')
            page.route('**/*', intercept)
            page.goto(origin + '/#/home')
            page.evaluate('''() => {
              window.__workspaceUser={id:'test',email:'fixture@example.test',app_metadata:{workspace_mode:'umum'},user_metadata:{workspace_mode:'medis'}};
              localStorage.setItem('nawala.workspace_mode','medis');
            }''')
            page.goto(origin + '/#/settings')
            expect(page.locator('#requested-mode')).to_have_value('medis')
            assert page.locator('[data-mode]').count() == 0
            page.locator('#workspace-reason').fill('Kebutuhan kerja fiktif')
            page.get_by_role('button', name='Ajukan perubahan').click()
            expect(page.locator('#workspace-status')).to_contain_text('Menunggu persetujuan')
            assert page.evaluate("window.__workspaceUser.app_metadata.workspace_mode") == 'umum'
            page.goto(origin + '/#/bots')
            page.wait_for_url('**/#/settings')
            expect(page.get_by_role('button', name='Menunggu admin', exact=True)).to_be_disabled()
            # Approved metadata from the server takes effect on next navigation.
            page.evaluate("window.__workspaceUser.app_metadata.workspace_mode='medis'")
            page.goto(origin + '/#/bots')
            expect(page.locator('.bots-page')).to_be_visible()
            # User returns via OAuth with a stale medical cache and an authoritative general account.
            page.add_init_script("window.__workspaceUser={id:'test',email:'fixture@example.test',app_metadata:{workspace_mode:'umum'}}")
            page.evaluate("localStorage.setItem('aihub.oauth.openrouter.verifier','fixture-verifier')")
            page.goto(origin + '/?code=fixture-code#/home')
            page.wait_for_url('**/#/settings/apikeys')
            expect(page.locator('.provider-entry')).to_contain_text('OpenRouter')
            assert page.evaluate('window.__savedCredential.key') == 'fixture-oauth-key'
            page.locator('[data-chat]').click()
            expect(page.locator('#rag-profile')).to_have_value('umum')
            page.locator('#input').fill('Bagaimana meringkas catatan dengan poin inti?')
            page.locator('#send').click()
            expect(page.locator('#messages')).to_contain_text('Jawaban fixture')
            system = calls[-1]['messages'][0]
            assert system['role'] == 'system' and 'mode umum' in system['content']
            assert 'Cara meringkas dan menyusun catatan' in system['content']
            assert 'Prosedur zefir' not in system['content']
            # Same OpenRouter saved by API-key form, medical profile, admin RAG.
            page.evaluate("window.__workspaceUser.app_metadata.workspace_mode='medis'")
            page.goto(origin + '/#/settings/add-api-key?type=provider')
            page.locator('.face-editor summary').click()
            page.locator('[data-face="3"]').click()
            page.locator('.face-editor input').fill('Runa')
            page.locator('#key-input').fill('sk-or-v1-' + 'a'*64)
            page.get_by_role('button', name='Simpan', exact=False).first.click()
            page.goto(origin + '/#/chat?provider=openrouter')
            expect(page.locator('#rag-profile')).to_have_value('perawat')
            expect(page.locator('#picker')).to_contain_text('Runa')
            page.locator('#input').fill('Jelaskan prosedur zefir dokumentasi')
            page.locator('#send').click()
            expect(page.locator('#messages')).to_contain_text('Prosedur zefir dokumentasi')
            assert 'Zefir: catat pernyataan pasien' in calls[-1]['messages'][0]['content']
            # A failed admin fetch visibly falls back to built-in medical sources.
            page.evaluate('window.__ragFail=true')
            result = page.evaluate("async()=> (await import('/rag.js')).ragForMessage('SOAP dokumentasi subjektif objektif')")
            assert result['warning'] and result['sources'] and 'SOAP' in result['system']
            # Explicit RAG off remains off; a new user never inherits another user's prefs.
            result = page.evaluate("async()=>{const r=await import('/rag.js'); await r.setEnabled(false); return r.ragForMessage('SOAP');}")
            assert result['system'] == ''
            page.evaluate("window.__workspaceUser={id:'second-user',app_metadata:{workspace_mode:'umum'}}")
            result = page.evaluate("async()=> (await import('/rag.js')).ragForMessage('meringkas catatan')")
            assert result['profile']['id'] == 'umum' and result['system']
            page.evaluate("window.__fixtureProviders=null; sessionStorage.setItem('__fixtureProviders', JSON.stringify([{id:'shared-gemini',label:'Gemini (bawaan)',type:'chat',shared:true,slotCount:2},{id:'shared-gpt',label:'ChatGPT1 (bawaan)',type:'chat',shared:true},{id:'shared-agent',label:'Mastra Agent (bawaan)',type:'agent',format:'agentic',shared:true},{id:'private-agent',label:'Mastra',type:'agent',format:'agentic'}]))")
            page.goto(origin + '/#/settings/apikeys')
            expect(page.locator('.provider-entry')).to_have_count(4)
            output = Path(__file__).resolve().parents[2] / '.work-landing-review'
            output.mkdir(exist_ok=True)
            for width in [320,390,768,1280]:
                page.set_viewport_size({'width':width,'height':844})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), width
                for card in page.locator('.provider-entry').all():
                    heading=card.locator('.provider-entry-heading').bounding_box()
                    action=card.locator('[data-chat]').bounding_box()
                    assert action['y'] >= heading['y'] + heading['height'] and action['height'] >=44
                if width==390: page.screenshot(path=str(output/'providers-workspace-rag-390.png'),full_page=True)
            assert not errors, errors
            browser.close()
        print('PASS: approval gate, OpenRouter OAuth/API-key RAG, scope isolation, admin documents, fallback and responsive provider cards.')
    finally:
        server.shutdown()
        server.server_close()


if __name__ == '__main__':
    main()
