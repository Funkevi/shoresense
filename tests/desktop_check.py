"""Drive the real desktop window: device theme, keyboard review, long text, CSV parity and interrupted processing."""
import re, shutil, subprocess, sys, time, uuid
from pathlib import Path
from coast import safe, digest
folder = Path('runs'); earlier = {p.name for p in folder.iterdir()}
work = subprocess.Popen([sys.executable, '-B', 'src/coast.py'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
limit = time.monotonic() + 40
while not (left := {p.name for p in folder.iterdir()} - earlier):
    assert work.poll() is None and time.monotonic() < limit
    time.sleep(.02)
work.kill(); work.wait()
left = {p.name for p in folder.iterdir()} - earlier
assert left and all(n.endswith('.partial') for n in left), left
for name in left: shutil.rmtree(safe('runs/' + name))
print('PASS cancelled processing left no usable half-finished run', flush=True)
box = '.local/temp/desk-' + uuid.uuid4().hex
safe(box).mkdir()
current = safe('installed/run.txt').read_text().strip()
sys.argv = ['desktop.py', current]
source = safe('src/desktop.py').read_text(encoding='utf8')
for old, new in (('sys.exit(app.exec())', ''), ("safe('.local/state/theme.txt')", "safe(box + '/theme.txt')"), ("safe('.local/state/theme.tmp')", "safe(box + '/theme.tmp')"),
                 ("safe('runs/'+run+'-profiles.csv')", "safe(box + '/profiles.csv')"), ('ReviewStore(run, manifest)', 'ReviewStore(run, manifest, box)'), ("safe('.local/state/desktop.lock')", "safe(box + '/desktop.lock')")):
    assert source.count(old) == 1, old
    source = source.replace(old, new)
exec(compile(source, 'desktop.py', 'exec'))
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QComboBox, QLineEdit, QPlainTextEdit
def wait(test, label):
    for _ in range(300):
        if test(): return
        QTest.qWait(40)
    raise AssertionError(label)
def js(code):
    out = []; page.runJavaScript(code, 0, out.append); wait(lambda: out, code); return out[0]
wait(lambda: js("document.getElementById('values')?.rows.length") == 240, 'page')
shades = []
for scheme, shade in ((Qt.ColorScheme.Dark, 'true'), (Qt.ColorScheme.Light, 'false')):
    app.styleHints().setColorScheme(scheme)
    wait(lambda: js('root.dataset.dark') == shade, 'device theme ' + shade)
print('PASS open window follows the device theme in both directions', flush=True)
js("el('lines').selectedIndex=3;draw();el('theme').value='Dark';el('theme').dispatchEvent(new Event('change'))")
wait(lambda: prefs.exists() and prefs.read_text() == 'Dark', 'saved theme')
assert js("el('lines').selectedIndex") == 3
target = safe(box + '/profiles.csv')
js("el('export').click()"); wait(lambda: target.exists() and digest(target) == manifest['outputs']['profiles.csv'], 'export')
QTest.qWait(500); target.write_text('kept')
js("el('export').click()"); QTest.qWait(700)
assert target.read_text() == 'kept'
print('PASS desktop CSV matches the run and a second export leaves it alone', flush=True)
text = 'Long observation ' * 60
steps = []
def drive():
    dialog = app.activeModalWidget()
    try:
        assert dialog is not None, 'review dialog did not open'
        field = dialog.findChild(QLineEdit, 'reason'); field.setFocus()
        QTest.keyClicks(field, text[:200]); field.setText(text[:1000])
        assert len(field.text()) == 1000
        order = []
        for _ in range(8):
            order.append(type(app.focusWidget()).__name__); QTest.keyClick(app.focusWidget(), Qt.Key_Tab)
        assert {'QLineEdit', 'QPushButton', 'QComboBox'} <= set(order), order
        button = next(b for b in dialog.findChildren(QPushButton) if b.text() == 'Save review')
        button.setFocus(); QTest.keyClick(button, Qt.Key_Space)
        assert text[:900] in dialog.findChild(QPlainTextEdit, 'history').toPlainText() and dialog.width() <= 700
        steps.append('ok')
    except Exception as error: steps.append(repr(error))
    if dialog: QTest.keyClick(dialog, Qt.Key_Escape)
QTimer.singleShot(1500, drive)
window.activateWindow(); QTest.keyClick(window, Qt.Key_R, Qt.ControlModifier)
wait(lambda: steps, 'dialog'); QTest.qWait(200)
assert steps == ['ok'] and app.activeModalWidget() is None, steps
print('PASS Ctrl+R review with 1,000 characters, Tab order, Space to save, Escape to close', flush=True)
window.close(); lock.unlock()
shutil.rmtree(safe(box), ignore_errors=True)
import os; sys.stdout.flush(); os._exit(0)
