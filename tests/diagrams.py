"""Render every Mermaid block in the README and docs offline with the pinned Mermaid 11.12.2 archive."""
import base64, hashlib, json, os, re, sys, tarfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ['QTWEBENGINE_CHROMIUM_FLAGS'] = '--disable-gpu --disable-background-networking --disable-component-update --disable-breakpad'
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineProfile, QWebEngineUrlRequestInterceptor
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QApplication
import shiboken6

ARCHIVE = ROOT / '.local/cache/mermaid-11.12.2.tgz'
SHA512 = 'n34QPDPEKmaeCG4WDMGy0OT6PSyxKCfy2pJgShP+Qow2KLrvWjclwbc3yXfSIf4BanqWEhQEpngWwNp/XhZt6w=='
assert base64.b64encode(hashlib.sha512(ARCHIVE.read_bytes()).digest()).decode() == SHA512
with tarfile.open(ARCHIVE) as tar:
    library = tar.extractfile('package/dist/mermaid.min.js').read().decode()
charts = []
for doc in [ROOT / 'README.md', *sorted((ROOT / 'docs').glob('*.md'))]:
    for _, body in re.findall(r'^(```|~~~)mermaid\s*\n(.*?)^\1', doc.read_text(encoding='utf-8-sig'), re.M | re.S):
        charts.append((doc.relative_to(ROOT).as_posix(), body))
assert {name for name, _ in charts} >= {'README.md', 'docs/ARCHITECTURE.md'}, 'missing diagrams'
app = QApplication([])
view = QWebEngineView()
profile = QWebEngineProfile(app)

class Offline(QWebEngineUrlRequestInterceptor):
    def interceptRequest(self, info):
        if info.requestUrl().scheme() not in ('data', 'about'):
            info.block(True)

guard = Offline(profile)
profile.setUrlRequestInterceptor(guard)
page = QWebEnginePage(profile, view)
view.setPage(page)
view.resize(1400, 700)
view.show()

def wait(seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        app.processEvents()
        time.sleep(.01)

def js(code):
    result = []
    page.runJavaScript(code, result.append)
    for _ in range(400):
        if result:
            return result[0]
        wait(.025)
    raise TimeoutError('no answer from the page')

code = 1
try:
    view.setHtml('<html><body><main></main></body></html>')
    wait(.9)
    js(library + '\n;void 0')
    js("mermaid.initialize({startOnLoad:false,securityLevel:'strict'})")
    for index, (name, chart) in enumerate(charts):
        js("window.done='';mermaid.render('chart%d',%s).then(r=>{document.querySelector('main').innerHTML=r.svg;window.done='ok'},e=>{window.done='error '+e.message});void 0" % (index, json.dumps(chart)))
        for _ in range(100):
            state = js('window.done')
            if state:
                break
            wait(.1)
        nodes = js("document.querySelectorAll('main svg .node').length")
        assert state == 'ok' and nodes >= 2 and js("document.querySelector('main svg').getBoundingClientRect().height>0"), (name, state, nodes)
        print('PASS', name, int(nodes), 'nodes rendered')
    code = 0
finally:
    view.close()
    shiboken6.delete(view)
    shiboken6.delete(profile)
sys.exit(code)
