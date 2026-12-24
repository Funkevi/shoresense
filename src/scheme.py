"""Keep an open desktop window in step with the Windows light or dark setting.

The embedded browser does not always tell a loaded page about the change, so Qt passes it on.
"""
import json

SCRIPT = """(()=>{const real=window.matchMedia.bind(window),lists=[];let dark=%s
window.matchMedia=query=>{if(!/prefers-color-scheme:\\s*dark/.test(query))return real(query)
 const list=new EventTarget();Object.defineProperty(list,'matches',{get:()=>dark});list.media=query;list.onchange=null;lists.push(list);return list}
window.setDeviceDark=value=>{if(value===dark)return;dark=value
 for(const list of lists){const event=new Event('change');list.onchange?.(event);list.dispatchEvent(event)}}})()"""

def follow_device_theme(app, page):
    from PySide6.QtCore import Qt
    from PySide6.QtWebEngineCore import QWebEngineScript
    hints = app.styleHints()
    def dark():
        return hints.colorScheme() == Qt.ColorScheme.Dark
    script = QWebEngineScript()
    script.setName('device-theme')
    script.setWorldId(QWebEngineScript.MainWorld)
    script.setInjectionPoint(QWebEngineScript.DocumentCreation)
    script.setSourceCode(SCRIPT % json.dumps(dark()))
    page.scripts().insert(script)
    def update(*_):
        page.runJavaScript('window.setDeviceDark?.(' + json.dumps(dark()) + ')')
    hints.colorSchemeChanged.connect(update)
    page.loadFinished.connect(update)
