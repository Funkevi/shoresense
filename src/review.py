"""Local append-only review history for a verified shoreline run."""
import csv
import sqlite3
from contextlib import closing
from datetime import datetime, timezone

from coast import safe

DECISIONS = ('Inspected', 'Needs follow-up')


class ReviewStore:
    def __init__(self, run, manifest, directory='.local/state'):
        self.run = run
        self.revisions = {}
        if 'shoreline_observations.csv' in manifest['outputs']:
            path = safe(f'runs/{run}/shoreline_observations.csv')
            with path.open(newline='', encoding='utf8') as stream:
                for row in csv.DictReader(stream):
                    self.revisions[(row['day'], row['line'])] = row
        self.directory = directory

    def connect(self):
        name = f'{self.directory}/reviews-{self.run}.sqlite'
        for suffix in ('-journal', '-shm', '-wal'):
            safe(name + suffix)
        db = sqlite3.connect(safe(name))
        db.row_factory = sqlite3.Row
        db.execute("""CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY, day TEXT NOT NULL, line TEXT NOT NULL,
            time TEXT NOT NULL, decision TEXT NOT NULL, reason TEXT NOT NULL,
            reverses INTEGER UNIQUE REFERENCES history(id)
        )""")
        db.commit()
        return db

    def history(self, key):
        with closing(self.connect()) as db:
            return db.execute('SELECT * FROM history WHERE day=? AND line=? ORDER BY id DESC', key).fetchall()

    def record(self, key, reason, decision=None):
        if key not in self.revisions:
            raise ValueError('Select an observation from this run.')
        reason = reason.strip()
        if not reason or len(reason) > 1000:
            raise ValueError('Enter a reason of 1 to 1,000 characters.')
        if decision is not None and decision not in DECISIONS:
            raise ValueError('Choose a review decision.')
        with closing(self.connect()) as db, db:
            db.execute('BEGIN IMMEDIATE')
            target = None
            if decision is None:
                row = db.execute("""SELECT h.id FROM history h
                    WHERE h.day=? AND h.line=? AND h.reverses IS NULL
                    AND NOT EXISTS (SELECT 1 FROM history u WHERE u.reverses=h.id)
                    ORDER BY h.id DESC LIMIT 1""", key).fetchone()
                if row is None:
                    raise ValueError('There is no active review to undo.')
                target = row['id']
            db.execute('INSERT INTO history(day,line,time,decision,reason,reverses) VALUES (?,?,?,?,?,?)',
                       (*key, datetime.now(timezone.utc).isoformat(), decision or 'Undone', reason, target))


def make_dialog(store, parent, *, dark=False):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import (
        QComboBox, QDialog, QFormLayout, QLabel, QLineEdit, QPlainTextEdit,
        QPushButton,
    )
    dialog = QDialog(parent)
    dialog.setWindowTitle('Review shoreline observations')
    dialog.resize(600, 450)
    form = QFormLayout(dialog)
    observation = QComboBox()
    observation.setObjectName('observation')
    for day, line in sorted(store.revisions, key=lambda key: (key[0], int(key[1]))):
        observation.addItem(f'{day[:4]}-{day[4:6]}-{day[6:]} UTC / line {line}', (day, line))
    decision = QComboBox()
    decision.addItems(DECISIONS)
    reason = QLineEdit()
    reason.setObjectName('reason')
    reason.setMaxLength(1000)
    evidence = QLabel()
    evidence.setWordWrap(True)
    status = QLabel()
    status.setWordWrap(True)
    history = QPlainTextEdit()
    history.setObjectName('history')
    history.setReadOnly(True)
    save = QPushButton('Save review')
    undo = QPushButton('Undo latest review')
    close = QPushButton('Close')
    form.addRow('&Observation', observation)
    form.addRow(evidence)
    form.addRow('&Decision', decision)
    form.addRow('&Reason', reason)
    for widget in (save, undo, status, history, close):
        form.addRow(widget)
    for label in (evidence, status):
        label.setTextFormat(Qt.TextFormat.PlainText)
    style = """
        QDialog {background:#FFFFFF;color:#09254A}
        QLabel {color:#09254A}
        QLineEdit,QComboBox,QPlainTextEdit,QPushButton {
            background:#F2F7FF;color:#09254A;border:1px solid #6985A7;padding:6px}
        QComboBox QAbstractItemView {background:#F2F7FF;color:#09254A;selection-background-color:#1458C8;selection-color:white}
        QPushButton:focus,QLineEdit:focus,QComboBox:focus,QPlainTextEdit:focus {
            border:2px solid #1458C8}
    """
    if dark:
        for light, navy in (('#FFFFFF', '#071A33'), ('#09254A', '#FFFFFF'),
                            ('#F2F7FF', '#102B50'), ('2px solid #1458C8', '2px solid #90C5FF')):
            if light == '#09254A':
                navy = 'white'
            style = style.replace(light, navy)
    dialog.setStyleSheet(style)

    def refresh():
        key = tuple(observation.currentData())
        row = store.revisions[key]
        raw = f"{float(row['raw_m']):.2f} m" if row['raw_m'] else 'unavailable'
        field = 'eligible' if row['field_quality'] == 'ok' else row['field_quality'].replace('_', ' ')
        evidence.setText(f"Image position {raw}. Field comparison {field}.")
        entries = store.history(key)
        history.setPlainText('\n'.join(
            f"{entry['time']} | {entry['decision']}"
            + (f" #{entry['reverses']}" if entry['reverses'] else f" #{entry['id']}")
            + f" | {entry['reason']}" for entry in entries))
        reversed_ids = {entry['reverses'] for entry in entries}
        undo.setEnabled(any(entry['reverses'] is None and entry['id'] not in reversed_ids for entry in entries))

    def submit(action):
        try:
            store.record(tuple(observation.currentData()), reason.text(), action)
            reason.clear()
            refresh()
            status.setText('Review history saved on D:.')
        except (ValueError, OSError, sqlite3.Error) as error:
            status.setText(str(error))

    def select_observation():
        status.clear()
        refresh()

    observation.currentIndexChanged.connect(select_observation)
    save.clicked.connect(lambda: submit(decision.currentText()))
    undo.clicked.connect(lambda: submit(None))
    close.clicked.connect(dialog.accept)
    refresh()
    return dialog

