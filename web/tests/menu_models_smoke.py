"""Menu tersedia walaupun data ditahan. Katalog memakai layanan simulasi."""
import os
from playwright.sync_api import sync_playwright, expect
from ui_smoke import DB, CREDENTIALS

origin = os.environ.get('E2E_ORIGIN','http://localhost:8090')
with sync_playwright() as p:
    browser = p.chromium.launch(channel='chrome')
    page = browser.new_page(viewport={'width':360,'height':800})
    errors = []
    page.on('pageerror',lambda e: errors.append(str(e)))
    db = DB.replace('getUser: async () => (','getUser: async () => (window.checks++,').replace('myProfile = async () => (','myProfile = async () => (await window.waitData,')
    creds = CREDENTIALS.replace('listCredentials = async () => JSON.parse','listCredentials = async () => (await window.waitData, true) && JSON.parse')
    page.add_init_script("""window.checks=0; window.waitData=new Promise(r=>window.release=r);
        window.__fixtureProviders=[
        {id:'anthropic',format:'anthropic',label:'Claude',type:'chat',endpoint:'https://api.anthropic.com/v1/messages',model:'claude-test'},
        {id:'openai',format:'openai',label:'ChatGPT',type:'chat',endpoint:'https://api.openai.com/v1/chat/completions',model:'gpt-test'}]""")
    def handle(route):
        url = route.request.url
        if url == origin+'/db.js':
            return route.fulfill(content_type='text/javascript',body=db)
        if url == origin+'/credentials.js':
            return route.fulfill(content_type='text/javascript',body=creds)
        if url.startswith(origin+'/'):
            return route.continue_()
        if url.startswith(('https://api.anthropic.com/v1/models','https://api.openai.com/v1/models')):
            ids = ['claude-test','claude-pro','gpt-test','gpt-image-1','whisper-1','text-embedding-v1'] + ['gpt-test-'+str(i) for i in range(12)]
            return route.fulfill(json={'data':[{'id':i} for i in ids]})
        route.fulfill(content_type='text/javascript',body='')
    page.route('**/*',handle)
    page.goto(origin+'/#/home')
    expect(page.locator('.home-greeting')).to_be_visible()
    page.goto(origin+'/#/chat')
    expect(page.locator('#input')).to_be_visible()
    expect(page.locator('#send')).to_be_disabled()
    page.goto(origin+'/#/settings')
    expect(page.locator('.settings-page')).to_be_visible()
    page.goto(origin+'/#/settings/apikeys')
    expect(page.locator('.apikeys-page')).to_be_visible()
    assert page.evaluate('window.checks') == 1
    page.evaluate('window.release()')
    for index, allowed, forbidden in [(0,'claude-pro','gpt-test'),(1,'gpt-test-2','claude-pro')]:
        page.locator('[data-model]').nth(index).click()
        options = page.locator('#model-select')
        expect(options).to_contain_text(allowed)
        for wrong in (forbidden,'gpt-image','whisper','embedding'):
            expect(options).not_to_contain_text(wrong)
        expect(page.locator('#model-search')).to_have_count(0)
        expect(page.locator('#model-id')).not_to_be_visible()
        expect(options.locator('option[value="__custom"]')).to_have_count(0)
        page.locator('[data-close]').click()
    assert not errors, errors
    print('PASS: four screens rendered before data release, one verification, Claude and OpenAI chat model isolation')
    browser.close()
