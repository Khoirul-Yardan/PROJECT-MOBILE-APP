"""Docker Compose lokal dan panel admin terisolasi tanpa Supabase."""
from pathlib import Path
from http.server import ThreadingHTTPServer
from threading import Thread
import os
import subprocess
import tempfile
from contextlib import contextmanager
from playwright.sync_api import sync_playwright
import sys
sys.dont_write_bytecode = True
from ui_smoke import DB, CREDENTIALS
from admin_smoke import Fixture


@contextmanager
def panel(directory, **overrides):
    mock = ThreadingHTTPServer(('127.0.0.1', 0), Fixture)
    Thread(target=mock.serve_forever, daemon=True).start()
    env = dict(os.environ, PORT='18957', ADMIN_USER='admin', ADMIN_PASSWORD='admin123',
               ADMIN_PASSWORD_FILE=str(Path(directory) / 'password.json'),
               SESSION_SECRET='fixture-session', SUPABASE_SERVICE_KEY='fixture-only-no-real-key',
               SUPABASE_URL=f'http://127.0.0.1:{mock.server_port}')
    env.update(overrides)
    proc = subprocess.Popen(['node', 'admin/server.js'], env=env, stdout=subprocess.PIPE)
    try:
        assert b'18957' in proc.stdout.readline()
        yield 'http://127.0.0.1:18957'
    finally:
        proc.terminate()
        proc.wait(timeout=5)
        mock.shutdown()
        mock.server_close()


def main():
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as directory:
        browser = pw.chromium.launch(channel='chrome')
        page = browser.new_page(viewport={'width':390, 'height':844})
        page.set_default_timeout(6000)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))

        def fixture(route):
            url = route.request.url.split('?')[0]
            if url.endswith('/db.js'):
                route.fulfill(content_type='text/javascript', body=DB.replace("location.hash === '#/login'", 'true'))
            elif url.endswith('/credentials.js'):
                route.fulfill(content_type='text/javascript', body=CREDENTIALS)
            elif url.startswith('http://127.0.0.1:'):
                route.continue_()
            else:
                route.fulfill(content_type='text/javascript', body='')

        for pattern in ['**/db.js*', '**/credentials.js*', 'https://**']:
            page.route(pattern, fixture)
        origin = 'http://127.0.0.1:8090'
        page.goto(origin)
        assert page.request.get(origin + '/guide/dialogues.json').json()
        assert page.locator('a[href="/buka"]').count() >= 1
        assert page.request.head(origin + '/NAWALA.apk').headers['content-type'].startswith('application/vnd.android')
        for path in ['/#/login', '/buka', '/app', '/app/#/login']:
            page.goto(origin + path, wait_until='commit')
            page.wait_for_url(origin + '/app/#/login')
            page.locator('#auth-form #email').wait_for()
        print(origin, 'landing, APK, login OK')
        page.goto(origin + '/admin')
        page.wait_for_url(origin + '/admin/')
        page.locator('#u').wait_for()
        page.wait_for_function("document.querySelector('.login-brand img')?.naturalWidth > 0")
        assert page.request.get(origin + '/admin/api/me').json()['user'] is None
        assert page.request.get(origin + '/admin/api/schema').status == 401
        assert 'text/css' in page.request.get(origin + '/admin/admin.css').headers['content-type']
        if os.getenv('TEST_INITIAL_ADMIN') == '1':
            # Lewati data asli pada uji login Docker.
            page.route('**/admin/api/schema', lambda route: route.fulfill(json={}))
            page.route('**/admin/api/dashboard', lambda route: route.fulfill(json={
                'counts': {}, 'sessionsPerDay': {}, 'recentAudit': [], 'maintenance': {'enabled': False}
            }))
            with page.expect_response(origin + '/admin/api/login') as auth:
                page.fill('#u', 'admin')
                page.fill('#p', 'admin123')
                page.click('#f button')
            assert auth.value.status == 200 and 'token' not in auth.value.json()
            page.get_by_role('heading', name='Dashboard', exact=True).wait_for()
            assert not page.locator('#current').count()
            cookies = page.context.cookies(origin + '/admin/')
            assert any(c['path'] == '/admin/' and c['httpOnly'] and c['sameSite'] == 'Strict'
                       for c in cookies if c['name'] == 'nawala_panel')
            assert not any(c['name'] == 'nawala_panel' for c in page.context.cookies(origin + '/app/'))
            assert page.request.post(origin + '/admin/api/logout', headers={'X-Requested-With':'aihub-admin'}).ok
        print('Admin subpath, assets and API OK')
        page.close()
        headers = {'X-Requested-With':'aihub-admin'}

        def login(password):
            page.fill('#u', 'admin')
            page.fill('#p', password)
            page.click('#f button')

        page = browser.new_page()
        page.set_default_timeout(6000)
        page.on('pageerror', lambda e: errors.append(str(e)))
        with panel(directory) as url:
            page.goto(url + '/#/password')
            login('admin123')
            page.get_by_role('heading', name='Dashboard', exact=True).wait_for()
            assert not page.locator('#current').count()
            page.get_by_role('link', name='Ganti kata sandi').click()
            page.locator('#current').wait_for()
            old = page.evaluate("sessionStorage.getItem('aihub.admin.token')")
            assert page.request.get(url + '/api/schema').status == 200
            page.fill('#current', 'admin123')
            page.fill('#next', 'fixture-new-password')
            page.fill('#repeat', 'fixture-new-password')
            page.click('form button')
            page.locator('#u').wait_for()
            assert page.request.get(url + '/api/me', headers={'Authorization':'Bearer '+old}).json()['user'] is None
        with panel(directory) as url:
            assert page.request.post(url + '/api/login', headers=headers, data={'username':'admin','password':'admin123'}).status == 401
            page.goto(url)
            login('fixture-new-password')
            page.get_by_role('link', name='Ganti kata sandi').click()
            page.locator('#current').wait_for()
            page.fill('#current', 'incorrect')
            page.fill('#next', 'another-fixture-password')
            page.fill('#repeat', 'another-fixture-password')
            page.click('form button')
            page.get_by_text('Kata sandi saat ini salah atau sudah berubah.').wait_for()
            print('Admin rotation, sessions, restart and menu OK')
        # Simulasikan VM dengan dan tanpa kunci Supabase. Cookie Secure diizinkan Chrome pada localhost.
        with tempfile.TemporaryDirectory() as vm:
            options = dict(ADMIN_SUBPATH='true', COOKIE_SECURE='true')
            page = browser.new_page()
            page.set_default_timeout(6000)
            page.on('pageerror', lambda e: errors.append(str(e)))

            # Seperti Nginx, pertahankan /admin/ di browser untuk cakupan cookie.
            def proxy_admin(route):
                request = route.request
                response = route.fetch(url=request.url.replace('/admin/', '/', 1),
                                       headers=request.all_headers())
                route.fulfill(response=response)

            page.route('**/admin/**', proxy_admin)
            with panel(vm, **options) as url:
                page.goto(url + '/admin/')
                login('admin123')
                page.get_by_role('heading', name='Dashboard', exact=True).wait_for()
                page.get_by_text('Anda masuk dengan kata sandi bawaan.').wait_for()
                assert not page.locator('a[href="#/users"]').count()
                schema = page.evaluate("fetch('/admin/api/schema').then(r => r.status)")
                assert schema == 403
                page.get_by_role('link', name='Ganti kata sandi').click()
                page.fill('#current', 'admin123')
                page.fill('#next', 'fixture-new-password')
                page.fill('#repeat', 'fixture-new-password')
                page.fill('#code', 'incorrect')
                page.click('form button')
                page.get_by_text('Kode pengelola VM salah atau kedaluwarsa.').wait_for()
                env = dict(os.environ, ADMIN_PASSWORD_FILE=str(Path(vm) / 'password.json'), ADMIN_PASSWORD='admin123')
                code = subprocess.check_output(['node', 'admin/lib/change-code.js'], env=env, text=True).splitlines()[-1]
                page.fill('#code', code)
                page.click('form button')
                page.locator('#u').wait_for()
            with panel(vm, **options) as url:
                page.goto(url + '/admin/')
                login('fixture-new-password')
                page.get_by_role('link', name='Akun pengguna', exact=True).wait_for()
                assert page.evaluate("fetch('/admin/api/schema').then(r => r.status)") == 200
                page.get_by_role('heading', name='Dashboard', exact=True).wait_for()
                page.goto('about:blank')
            page.context.clear_cookies()
            with panel(vm, **options, SUPABASE_SERVICE_KEY='') as url:
                page.goto(url + '/admin/')
                login('fixture-new-password')
                page.get_by_role('heading', name='Dashboard', exact=True).wait_for()
                page.get_by_text('Supabase belum terhubung', exact=False).wait_for()
                page.get_by_role('link', name='Ganti kata sandi').click()
                page.locator('#current').wait_for()
                assert not page.locator('#code').count()
                page.close()
                print('VM direct login, restricted API, owner verification and password persistence OK')
        assert not errors, errors
        browser.close()


if __name__ == '__main__':
    main()
