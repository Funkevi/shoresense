import sys, os, uuid
from coast import safe,digest
os.environ['QT_QPA_PLATFORM']='offscreen'
os.environ['QTWEBENGINE_CHROMIUM_FLAGS']='--disable-gpu --disable-background-networking --disable-component-update'
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QUrl,Qt
from PySide6.QtTest import QTest
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebEngineCore import QWebEngineProfile,QWebEngineSettings
app=QApplication([])
v=QWebEngineView()
profile=v.page().profile()
profile.setCachePath(str(safe('.local/cache/testweb')))
profile.setPersistentStoragePath(str(safe('.local/state/testweb')))
profile.setHttpCacheType(QWebEngineProfile.MemoryHttpCache)
v.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls,False)
v.settings().setAttribute(QWebEngineSettings.LocalStorageEnabled,False)
v.resize(1220,1030)
p=safe('runs/4743822030c3/index.html')
from page import compose
v.setHtml(compose(p.parent),QUrl.fromLocalFile(str(p)))
v.show()
def wait(cond):
    for i in range(200):
        QTest.qWait(50)
        if cond():return
    raise RuntimeError('timeout')
def js(script):
    result=[]
    v.page().runJavaScript(script,0,result.append)
    wait(lambda:result)
    return result[0]
wait(lambda:js("document.getElementById('values')?.rows.length")==240)
assert js("root.dataset.mode")=='System'
QTest.qWait(750)
assert v.grab().save(str(safe('docs/images/system.png')))
js("el('lines').focus()")
QTest.keyClick(v.focusProxy(),Qt.Key_Down)
QTest.qWait(350)
print('key selection',js("el('lines').value"))
assert js("el('lines').value")=='1277'
for mode in ['Light','Dark','System']:
    js("el('theme').value='"+mode+"';el('theme').dispatchEvent(new Event('change'))")
    assert js("root.dataset.mode") == mode
    assert js("el('lines').value")=='1277'
    assert js("el('storage').textContent.length")>0
js("document.querySelector('details').open=true")
QTest.keyClick(v.focusProxy(),Qt.Key_Escape)
assert not js("document.querySelector('details').open")
v.setZoomFactor(2)
QTest.qWait(550)
print('200 percent',js("innerWidth"),js("document.body.scrollWidth"))
assert js('document.body.scrollWidth<=innerWidth')
dest=safe('.local/temp/'+uuid.uuid4().hex+'.csv')
def download(req):
    assert req.downloadFileName()=='profiles.csv'
    req.setDownloadDirectory(str(dest.parent))
    req.setDownloadFileName(dest.name)
    req.accept()
profile.downloadRequested.connect(download)
js("el('export').click()")
wait(lambda:dest.exists() and digest(dest)==digest(p.parent/'profiles.csv'))
print('PASS blocked storage, keys, three modes, zoom and CSV hash')
v.close()

