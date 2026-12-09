"""
Bearbeitbarer Python-Codebereich.

Aufbau im HTML:
- #codeContainer zeigt den Code mit Syntaxfarben und Zeilennummern.
- #codeEditor ist ein durchsichtiges Textfeld genau darüber. Es nimmt
  die Eingaben entgegen; sichtbar ist nur der Cursor und die Markierung.

Verhalten:
- Im Codefeld kann frei getippt werden; der Code gilt dann als manuell
  bearbeitet (state.codeManuellBearbeitet) und der Icon-Button
  „Zurücksetzen“ erscheint.
- Jede UML-Änderung erzeugt den Code neu und verwirft dabei manuelle
  Änderungen. Der Button macht dasselbe ohne UML-Änderung.
- Codeänderungen landen im Rückgängig-Verlauf (app/history.py); so lässt
  sich verworfener Code wiederherstellen.

Noch nicht enthalten: Änderungen im Code wirken nicht auf das UML-Diagramm
zurück, und der Code wird nicht im JSON gespeichert.
"""

import html
import keyword
import re

from js import document, window

from app import history, state
from app.code_generator import WARNUNG_PREFIX
from app.ui_events import add_listener


# Einrückung für Tab und automatische Einrückung nach ":"
EINRUECKUNG = " " * 4

# Text, der zuletzt in state.pythonCode übernommen wurde
_letzter_text = ""


# ==========================================
# Syntaxfarben
# ==========================================

_TOKEN = re.compile(
    r"""
      (?P<comment>\#.*$)
    | (?P<string>"(?:\\.|[^"\\])*"?|'(?:\\.|[^'\\])*'?)
    | (?P<name>[A-Za-z_][A-Za-z_0-9]*)
    """,
    re.VERBOSE,
)


# Wandelt eine Codezeile in HTML mit Farbklassen um
def highlight_line(line):
    teile = []
    position = 0
    vorheriges_wort = ""

    for treffer in _TOKEN.finditer(line):
        # Text zwischen zwei Tokens unverändert (aber sicher) übernehmen
        teile.append(html.escape(line[position:treffer.start()]))
        text = html.escape(treffer.group())
        art = treffer.lastgroup

        if art == "comment":
            klasse = (
                "code-warning"
                if treffer.group().startswith(WARNUNG_PREFIX)
                else "code-comment"
            )
        elif art == "string":
            klasse = "code-string"
        elif keyword.iskeyword(treffer.group()) or treffer.group() == "self":
            klasse = "code-keyword"
        elif vorheriges_wort == "class":
            klasse = "code-class"
        elif vorheriges_wort == "def":
            klasse = "code-function"
        elif line[:treffer.start()].endswith("self."):
            klasse = "code-attribute"
        else:
            klasse = ""

        if klasse:
            teile.append(f'<span class="{klasse}">{text}</span>')
        else:
            teile.append(text)

        if art == "name":
            vorheriges_wort = treffer.group()

        position = treffer.end()

    teile.append(html.escape(line[position:]))
    return "".join(teile)


# Erzeugt das HTML für den ganzen Code, eine Zeile pro div
def highlight_python(text):
    return "".join(
        f'<div class="code-line">{highlight_line(line)}</div>'
        for line in text.split("\n")
    )


# ==========================================
# Anzeige aktualisieren
# ==========================================

def _editor():
    return document.getElementById("codeEditor")


# Zeichnet die farbige Anzeige unter dem Textfeld neu
def _anzeige_zeichnen(text):
    container = document.getElementById("codeContainer")
    if container:
        container.innerHTML = highlight_python(text)


# Schreibt Text ins Codefeld und in die farbige Anzeige
def _text_setzen(text):
    global _letzter_text

    editor = _editor()
    # Nur bei echter Änderung setzen, damit der Cursor nicht springt.
    if editor and str(editor.value) != text:
        editor.value = text

    _letzter_text = text
    state.pythonCode = text
    _anzeige_zeichnen(text)


# Zeigt den „Zurücksetzen“-Button nur bei manuell geändertem Code
def _status_aktualisieren():
    button = document.getElementById("regenerateCodeBtn")
    if button:
        button.hidden = not state.codeManuellBearbeitet
        button.disabled = not state.bearbeitungAktiv


# Wird vom Codegenerator nach jeder UML-Änderung aufgerufen.
# Das UML-Diagramm hat Vorrang: manuelle Codeänderungen werden verworfen.
def zeige_generierten_code(text):
    state.codeManuellBearbeitet = False
    _text_setzen(text)
    _status_aktualisieren()


# Zeigt nach „Rückgängig“ den wiederhergestellten Stand an:
# manuellen Code unverändert, sonst den Code aus dem UML-Diagramm.
def code_wiederherstellen():
    if state.codeManuellBearbeitet:
        _text_setzen(state.pythonCode)
        _status_aktualisieren()
    else:
        from app.code_generator import build_python_source
        zeige_generierten_code(build_python_source())


# ==========================================
# Benutzereingaben
# ==========================================

# Übernimmt jede Eingabe im Codefeld
def _bei_eingabe(event=None):
    global _letzter_text

    neuer_text = str(_editor().value)

    if neuer_text == _letzter_text:
        return

    # Zustand vor der Änderung merken (enthält noch den alten Code).
    vorher = history.zustand_merken()

    _letzter_text = neuer_text
    state.pythonCode = neuer_text
    state.codeManuellBearbeitet = True

    _anzeige_zeichnen(neuer_text)
    _status_aktualisieren()
    _cursor_sichtbar_halten()

    # Schnelles Tippen wird zu einem Rückgängig-Schritt zusammengefasst.
    history.aenderung_speichern(vorher, "code")


# Scrollt den Codebereich so, dass die Cursorzeile sichtbar bleibt.
# Nötig, weil nicht das Textfeld selbst scrollt, sondern sein Rahmen.
def _cursor_sichtbar_halten(event=None):
    editor = _editor()
    bereich = document.querySelector(".code-panel .code-with-line-numbers")

    if not editor or not bereich:
        return

    stil = window.getComputedStyle(editor)
    zeilenhoehe = float(str(stil.lineHeight).replace("px", "") or 18)
    abstand_oben = float(str(stil.paddingTop).replace("px", "") or 0)

    zeile = str(editor.value)[: editor.selectionEnd].count("\n")
    oben = abstand_oben + zeile * zeilenhoehe
    unten = oben + zeilenhoehe

    if oben < bereich.scrollTop:
        bereich.scrollTop = oben
    elif unten + abstand_oben > bereich.scrollTop + bereich.clientHeight:
        bereich.scrollTop = unten + abstand_oben - bereich.clientHeight


# Fügt Text an der Cursorposition ein (mit Rückgängig des Browsers)
def _text_einfuegen(editor, text):
    if text:
        erfolgreich = document.execCommand("insertText", False, text)
    else:
        erfolgreich = document.execCommand("delete")

    if not erfolgreich:
        start = editor.selectionStart
        ende = editor.selectionEnd
        editor.setRangeText(text, start, ende, "end")
    _bei_eingabe()


# Tab rückt ein, Shift+Tab rückt aus, Enter übernimmt die Einrückung
def _bei_taste(event):
    editor = _editor()

    if editor.readOnly or event.ctrlKey or event.metaKey or event.altKey:
        return

    wert = str(editor.value)
    start = editor.selectionStart
    zeilen_anfang = wert.rfind("\n", 0, start) + 1
    aktuelle_zeile = wert[zeilen_anfang:start]

    if event.key == "Tab" and not event.shiftKey:
        event.preventDefault()
        _text_einfuegen(editor, EINRUECKUNG)

    elif event.key == "Tab" and event.shiftKey:
        event.preventDefault()
        zeile_bis_ende = wert[zeilen_anfang:]
        anzahl = len(zeile_bis_ende) - len(zeile_bis_ende.lstrip(" "))
        anzahl = min(anzahl, len(EINRUECKUNG))
        if anzahl:
            editor.setSelectionRange(zeilen_anfang, zeilen_anfang + anzahl)
            _text_einfuegen(editor, "")
            neue_position = max(zeilen_anfang, start - anzahl)
            editor.setSelectionRange(neue_position, neue_position)

    elif event.key == "Enter":
        event.preventDefault()
        einrueckung = aktuelle_zeile[: len(aktuelle_zeile) - len(aktuelle_zeile.lstrip(" "))]
        if aktuelle_zeile.rstrip().endswith(":"):
            einrueckung += EINRUECKUNG
        _text_einfuegen(editor, "\n" + einrueckung)


# Ersetzt den manuellen Code wieder durch den aus dem UML-Diagramm
def _aus_uml_erzeugen(event=None):
    # Ohne Rückfrage: Der manuelle Code bleibt über „Rückgängig“ erreichbar.
    if not state.bearbeitungAktiv:
        return

    from app.code_generator import generateCode

    vorher = history.zustand_merken()
    state.codeManuellBearbeitet = False
    generateCode()
    history.aenderung_speichern(vorher)


# ==========================================
# Bearbeitungsmodus und Initialisierung
# ==========================================

# Sperrt oder entsperrt das Codefeld zusammen mit dem UML-Diagramm
def bearbeitung_setzen(aktiv):
    editor = _editor()
    if editor:
        editor.readOnly = not aktiv

    _status_aktualisieren()

    button = document.getElementById("regenerateCodeBtn")
    if button:
        button.disabled = not aktiv


# Verbindet das Codefeld mit seinen Ereignissen
def configure_code_editor():
    editor = _editor()

    if not editor:
        raise RuntimeError("HTML: codeEditor fehlt.")

    add_listener(editor, "input", _bei_eingabe)
    add_listener(editor, "keydown", _bei_taste)
    # Pfeiltasten, Bild auf/ab und Klicks: Cursorzeile sichtbar halten
    add_listener(editor, "keyup", _cursor_sichtbar_halten)
    add_listener(
        document.getElementById("regenerateCodeBtn"),
        "click",
        _aus_uml_erzeugen,
    )

    bearbeitung_setzen(state.bearbeitungAktiv)
