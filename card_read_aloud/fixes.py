"""Your own list of words the voice gets wrong.

While you review, press the fix-it key and click the words that were read
wrong: they go on your fix-it list, nothing else to do. Later (or right
away) you can write how a word should sound ("im-peh-TIE-go") and it's read
that way from then on. "Copy list" puts the list on the clipboard, to send
to the add-on's author so the fixes reach everyone.

The list lives in user_files/my_pronunciations.json, so add-on updates keep
it. A word with no respelling yet is stored with "". Both voices use the
respellings: the built-in voice reads them as plain words, and the natural
voice reads them as one word stressed on the CAPITALIZED part (see respell
in natural_voice/kokoro_helper.py).
"""

import json
import os
import re

from aqt import mw
from aqt.qt import (
    QAbstractItemView,
    QApplication,
    QDialog,
    QDialogButtonBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    Qt,
    QVBoxLayout,
)
from aqt.utils import tooltip

ADDON_DIR = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(ADDON_DIR, "user_files", "my_pronunciations.json")

# the natural voice reads ⟦respelling⟧ as one word; "|s" adds a plural s
OPEN, CLOSE = "\u27e6", "\u27e7"
# stand-ins while the other rules run, so they can't touch a respelling
_MARK = "\ue000"
_MARK_RE = re.compile(_MARK + "([\ue001-\uf8ff])(s?)" + _MARK)

_fixes = None
_pattern = None


def load():
    """Everything on the list, including words not fixed yet ("")."""
    global _fixes, _pattern
    if _fixes is None:
        try:
            with open(PATH, encoding="utf-8") as f:
                data = json.load(f)
            _fixes = {str(k).strip(): str(v or "").strip() for k, v in data.items() if str(k).strip()}
        except (OSError, ValueError, AttributeError):
            _fixes = {}
        _pattern = None
    return _fixes


def save(fixes):
    global _fixes, _pattern
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(dict(sorted(fixes.items(), key=lambda kv: kv[0].lower())), f, ensure_ascii=False, indent=2)
    _fixes = dict(fixes)
    _pattern = None


def add_words(words):
    fixes = dict(load())
    added = [w for w in words if w and _lookup_in(fixes, w, any_value=True) is None]
    for w in added:
        fixes[w] = ""
    if added:
        save(fixes)
    return added


def _key_matches_case(key):
    # "ADCC" or "IgM" must match exactly; "impetigo" matches "Impetigo" too
    return any(c.isupper() for c in key[1:])


def _fixed():
    return {k: v for k, v in load().items() if v}


def _regex():
    global _pattern
    if _pattern is None:
        keys = sorted(_fixed(), key=len, reverse=True)
        if not keys:
            _pattern = False
        else:
            alts = "|".join(re.escape(k) for k in keys)
            _pattern = re.compile(r"(?<![\w])(" + alts + r")(e?s)?(?![\w])", re.IGNORECASE)
    return _pattern


def _lookup(word):
    fixes = _fixed()
    if word in fixes:
        return fixes[word]
    for key, value in fixes.items():
        if not _key_matches_case(key) and key.lower() == word.lower():
            return value
    return None


def protect(text):
    """Swap each fixed word for a stand-in, before any other rule runs.
    Returns the text and what restore() needs."""
    rx = _regex()
    if not rx:
        return text, []
    found = []

    def sub(m):
        say = _lookup(m.group(1))
        plural = m.group(2) or ""
        if say is None:
            # an "s" that belongs to the word itself ("pubis" when "pubi" is fixed)
            say = _lookup(m.group(1) + plural)
            plural = ""
            if say is None:
                return m.group(0)
        if len(found) >= 6000:
            return m.group(0)
        found.append(say)
        return f" {_MARK}{chr(0xE001 + len(found) - 1)}{'s' if plural else ''}{_MARK} "

    return rx.sub(sub, text), found


def restore(text, found, natural):
    if not found:
        return text

    def sub(m):
        say = found[ord(m.group(1)) - 0xE001]
        if natural:
            return f"{OPEN}{say}{'|s' if m.group(2) else ''}{CLOSE}"
        return say.replace("-", " ").lower() + m.group(2)

    text = _MARK_RE.sub(sub, text)
    # a stand-in cut in half by the length limit
    return re.sub("[\ue000-\uf8ff]", "", text)


def finish_for_system(text):
    """Safety net: never let the markers reach a voice that can't read them."""
    def sub(m):
        return m.group(1).replace("-", " ").lower() + ("s" if m.group(2) else "")

    return re.sub(OPEN + "([^" + CLOSE + "|]+)(\\|s)?" + CLOSE, sub, text)


# ---------------------------------------------------------------- the dialog

def _candidates(text):
    words = []
    for w in re.findall(r"[^\W\d_](?:[^\W\d_'\-]*[^\W\d_])?", text or ""):
        if (len(w) >= 3 or (len(w) >= 2 and not w.islower())) and w not in words:
            words.append(w)
    return words


def _lookup_in(fixes, word, any_value=False):
    for key, value in fixes.items():
        if key == word or key.lower() == word.lower():
            return value
    return None


class FixDialog(QDialog):
    """Pick the words read wrong; optionally say how one should sound."""

    def __init__(self, card_text="", parent=None):
        super().__init__(parent or mw)
        self.setWindowTitle("Words read wrong")
        layout = QVBoxLayout(self)

        self.words = QListWidget()
        candidates = _candidates(card_text)
        if candidates:
            layout.addWidget(QLabel("Click the words on this card that were read wrong:"))
            listed = load()
            for w in candidates:
                item = QListWidgetItem(w)
                known = _lookup_in(listed, w, any_value=True)
                if known is not None:
                    item.setText(f"{w}   (on your list)")
                    item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEnabled)
                item.setData(Qt.ItemDataRole.UserRole, w)
                self.words.addItem(item)
            # click a word to pick it, click again to un-pick it
            self.words.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
            layout.addWidget(self.words, 2)
            add = QPushButton("Add to fix-it list")
            add.setDefault(True)
            add.clicked.connect(self.add_ticked)
            row = QHBoxLayout()
            row.addStretch(1)
            row.addWidget(add)
            layout.addLayout(row)

        layout.addWidget(QLabel("Your fix-it list:"))
        self.list = QListWidget()
        self.list.itemSelectionChanged.connect(self._picked)
        layout.addWidget(self.list, 3)

        hint = QLabel(
            "Optional: pick a word and write how it sounds, in parts, with the stressed part "
            "in CAPITALS: impetigo → im-peh-TIE-go, granules → GRAN-yools. "
            "Or just send me the list with Copy list."
        )
        hint.setWordWrap(True)
        layout.addWidget(hint)
        row = QHBoxLayout()
        self.say = QLineEdit()
        self.say.setPlaceholderText("im-peh-TIE-go")
        self.say.returnPressed.connect(self.save_and_play)
        self.say.setEnabled(False)
        row.addWidget(self.say, 1)
        self.play = QPushButton("Save && play")
        self.play.setEnabled(False)
        self.play.clicked.connect(self.save_and_play)
        row.addWidget(self.play)
        layout.addLayout(row)

        row = QHBoxLayout()
        remove = QPushButton("Remove")
        remove.clicked.connect(self.remove)
        copy = QPushButton("Copy list")
        copy.setToolTip("Copy the list, to send to the add-on's author")
        copy.clicked.connect(self.copy)
        row.addWidget(remove)
        row.addWidget(copy)
        row.addStretch(1)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        row.addWidget(buttons)
        layout.addLayout(row)

        self._refresh()
        self.resize(480, 560 if candidates else 420)

    def _ticked(self):
        return [item.data(Qt.ItemDataRole.UserRole) for item in self.words.selectedItems()]

    def add_ticked(self):
        ticked = self._ticked()
        if not ticked:
            tooltip("Click the words that were read wrong first.", parent=self)
            return
        added = add_words(ticked)
        tooltip(f"Added {len(added)} to your fix-it list.", parent=mw)
        self.accept()

    def _refresh(self):
        self.list.clear()
        for key, value in sorted(load().items(), key=lambda kv: (bool(kv[1]), kv[0].lower())):
            item = QListWidgetItem(f"{key}  →  {value}" if value else f"{key}   (not fixed yet)")
            item.setData(Qt.ItemDataRole.UserRole, key)
            self.list.addItem(item)

    def _current_key(self):
        item = self.list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def _picked(self):
        key = self._current_key()
        self.say.setEnabled(bool(key))
        self.play.setEnabled(bool(key))
        if key:
            self.say.setText(load().get(key, ""))
            self.say.setFocus()

    def save_and_play(self):
        key = self._current_key()
        if not key:
            return
        say = re.sub(r"\s+", " ", self.say.text().strip())
        fixes = dict(load())
        fixes[key] = say
        save(fixes)
        self._refresh()
        for i in range(self.list.count()):
            if self.list.item(i).data(Qt.ItemDataRole.UserRole) == key:
                self.list.setCurrentRow(i)
        if say:
            from . import speak

            speak(key, interrupt=True)

    def remove(self):
        key = self._current_key()
        if not key:
            return
        fixes = dict(load())
        fixes.pop(key, None)
        save(fixes)
        self._refresh()

    def copy(self):
        QApplication.clipboard().setText(json.dumps(load(), ensure_ascii=False, indent=2))
        tooltip(f"Copied {len(load())} words.", parent=self)
