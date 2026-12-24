import sys,os,json
from coast import safe,digest
run=sys.argv[1]
if not __import__('re').fullmatch('[0-9a-f]{12}',run):raise ValueError('run')
folder='runs/'+run+'/'
manifest=json.loads(safe(folder+'manifest.json').read_text())
for file,h in manifest['outputs'].items():
    if digest(safe(folder+file))!=h:raise ValueError('changed output')
state=safe('.local/state')
os.environ['QTWEBENGINE_CHROMIUM_FLAGS']=f'--disable-gpu --disable-background-networking --disable-component-update --disable-crash-reporter --disk-cache-size=0 --disable-logging'
if os.environ.get('QT_QPA_PLATFORM')=='offscreen':
    # Hidden captures have no system fonts unless Qt is told where they are.
    os.environ.setdefault('QT_QPA_FONTDIR',os.path.join(os.environ.get('SystemRoot','C:\\Windows'),'Fonts'))
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QUrl,QTimer,QLockFile
from PySide6.QtWebEngineCore import QWebEngineProfile,QWebEnginePage,QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
app=QApplication([])
lock=QLockFile(str(safe('.local/state/desktop.lock')))
if not lock.tryLock(0):sys.exit(2)
profile=QWebEngineProfile.defaultProfile()
profile.setPersistentStoragePath(str(safe('.local/state/web')))
profile.setCachePath(str(safe('.local/cache/web')))
profile.setHttpCacheType(QWebEngineProfile.MemoryHttpCache)
profile.setPersistentCookiesPolicy(QWebEngineProfile.NoPersistentCookies)
view=QWebEngineView()
from PySide6.QtWebEngineCore import QWebEngineScript
prefs=safe('.local/state/theme.txt')
mode=prefs.read_text() if prefs.exists() else 'System'
class Page(QWebEnginePage):
    def javaScriptConsoleMessage(self,level,msg,line,source):
        if msg in ['TTA_THEME_'+m for m in ('System','Light','Dark')]:
            tmp=safe('.local/state/theme.tmp')
            tmp.write_text(msg[10:])
            tmp.replace(prefs)
        elif '--capture' in sys.argv:print(msg[:200])
page=Page(profile,view)
from scheme import follow_device_theme
follow_device_theme(app,page)
view.setPage(page)
inject=QWebEngineScript()
inject.setWorldId(0)
inject.setInjectionPoint(QWebEngineScript.DocumentCreation)
inject.setSourceCode('window.desktopMode='+json.dumps(mode))
page.scripts().insert(inject)
view.setWindowTitle('ShoreSense • Research preview')
view.resize(1220,1030)
view.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls,False)
import sqlite3
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMessageBox, QPushButton, QVBoxLayout, QWidget
from review import ReviewStore, make_dialog

store = ReviewStore(run, manifest)
review_action = QAction('Review observations…', view)
review_action.setShortcut('Ctrl+R')
view.addAction(review_action)
view.setContextMenuPolicy(Qt.ContextMenuPolicy.ActionsContextMenu)
review_action.setEnabled(bool(store.revisions))
window = QWidget()
window.setWindowTitle('ShoreSense • Research preview')
window.resize(1220, 1030)
layout = QVBoxLayout(window)
layout.setContentsMargins(0, 0, 0, 0)
layout.setSpacing(0)
if store.revisions:
    button = QPushButton('Review observations (Ctrl+R)')
    button.setStyleSheet('QPushButton {background:#BA4800;color:white;padding:9px;'
                         'border:2px solid #BA4800} QPushButton:focus {border-color:#FFFFFF}')
    button.clicked.connect(review_action.trigger)
    layout.addWidget(button)
layout.addWidget(view, 1)

def open_review(dark):
    try:
        make_dialog(store, window, dark=bool(dark)).exec()
    except (OSError, ValueError, sqlite3.Error) as error:
        QMessageBox.warning(view, 'Review unavailable', str(error))

def review():
    page.runJavaScript("document.documentElement.dataset.dark === 'true'", open_review)

review_action.triggered.connect(review)

def save(req):
    if req.downloadFileName()!='profiles.csv':return req.cancel()
    dest=safe('runs/'+run+'-profiles.csv')
    if dest.exists():return req.cancel()
    req.setDownloadDirectory(str(dest.parent));req.setDownloadFileName(dest.name);req.accept()
profile.downloadRequested.connect(save)
if '--capture' in sys.argv:
    def capture():
        page.runJavaScript("console.log('initial '+root.dataset.mode);el('theme').value='Light';el('theme').onchange({target:el('theme')})")
        QTimer.singleShot(450,first)
    def first():
        window.grab().save(str(safe('docs/images/overview.png')))
        view.page().runJavaScript("document.getElementById('lines').selectedIndex=4;draw();el('theme').value='Dark';el('theme').onchange({target:el('theme')});console.log([root.dataset.mode,el('lines').value,el('values').rows.length])")
        QTimer.singleShot(800,second)
    def second():
        window.grab().save(str(safe('docs/images/analysis.png')))
        window.resize(360,780)
        QTimer.singleShot(500,narrow)
    def narrow():
        window.grab().save(str(safe('docs/images/narrow.png')))
        page.runJavaScript("console.log([innerWidth,document.body.scrollWidth]);applyTheme('System');console.log(root.dataset.dark);applyTheme('Dark')")
        QTimer.singleShot(350,app.quit)
    view.loadFinished.connect(lambda ok:QTimer.singleShot(1700,capture) if ok else app.exit(3))
    QTimer.singleShot(15000,lambda:app.exit(4))
from page import compose
page.setHtml(compose(safe('runs/'+run)),QUrl.fromLocalFile(str(safe(folder+'index.html'))))
window.show()
sys.exit(app.exec())
