"""Exercise the real review dialog against a verified development observation."""
import json
import os
import uuid
from coast import safe, digest
from review import ReviewStore, make_dialog

os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from PySide6.QtWidgets import QApplication, QComboBox, QLineEdit, QPlainTextEdit, QPushButton

run = '4743822030c3'
manifest = json.loads(safe(f'runs/{run}/manifest.json').read_text())
observations = safe(f'runs/{run}/shoreline_observations.csv')
before = digest(observations)
assert before == manifest['outputs'][observations.name]
directory = '.local/temp/review-test-' + uuid.uuid4().hex
safe(directory).mkdir()
app = QApplication([])
store = ReviewStore(run, manifest, directory)
assert len(store.revisions) == 30
dialog = make_dialog(store, None)
selector = dialog.findChild(QComboBox, 'observation')
key = tuple(selector.currentData())
reason = dialog.findChild(QLineEdit, 'reason')
history = dialog.findChild(QPlainTextEdit, 'history')
buttons = {button.text():button for button in dialog.findChildren(QPushButton)}
buttons['Save review'].click()
assert not store.history(key)
reason.setText('Test only. Inspect the development crossing.')
buttons['Save review'].click()
assert 'Inspected' in history.toPlainText()
reopened = ReviewStore(run, manifest, directory)
assert reopened.history(key)[0]['decision'] == 'Inspected'
dialog.close()
dialog = make_dialog(reopened, None, dark=True)
assert '#071A33' in dialog.styleSheet()
dialog.findChild(QLineEdit, 'reason').setText('Test undo')
next(button for button in dialog.findChildren(QPushButton) if button.text() == 'Undo latest review').click()
rows = reopened.history(key)
assert [v['decision'] for v in rows] == ['Undone','Inspected'] and rows[0]['reverses'] == rows[1]['id']
assert digest(observations) == before
print('PASS 30 dated records, blank reason rejected, review persisted, undo retained history, source CSV preserved')
