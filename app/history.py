
"""
Verwaltet die Rückgängig-Funktion der UML-Anwendung.

Es werden maximal 40 frühere Bearbeitungszustände
im Arbeitsspeicher gespeichert.
"""

from copy import deepcopy
from time import monotonic

from js import document, window
from app import state


# Liste mit früheren Bearbeitungszuständen.
_verlauf = []

# Maximale Anzahl gespeicherter Änderungen.
_maximale_schritte = 40

# Informationen zum Zusammenfassen schneller Texteingaben.
_letzte_gruppe = None
_letzte_zeit = 0.0


def zustand_merken():
    """
    Erstellt eine unabhängige Kopie des aktuellen Zustands.

    Rückgabe:
        dict: Klassen, ID-Zähler und Aufgabenstellung.

    Die Kopie wird noch nicht im Verlauf gespeichert.
    """
    from app.assignments import current_task

    return {
        "klassen": deepcopy(state.umlClasses),
        "attribut_id": state.nextAttributeId,
        "methoden_id": state.nextMethodId,
        "aufgabe": deepcopy(current_task),
        "code": state.pythonCode,
        "code_manuell": state.codeManuellBearbeitet,
    }


def aenderung_speichern(vorher, gruppe=None):
    """
    Speichert den Zustand vor einer Änderung.

    Parameter:
        vorher (dict): Zustand vor der Bearbeitung.
        gruppe (str | None): Kennung für zusammengehörige
            Texteingaben.

    Rückgabe:
        None.

    Schnelle Änderungen derselben Gruppe werden innerhalb
    von 1,5 Sekunden zu einem Schritt zusammengefasst.
    """
    global _letzte_gruppe, _letzte_zeit

    # Keine Speicherung, wenn sich nichts geändert hat.
    if vorher == zustand_merken():
        return

    jetzt = monotonic()

    zusammenfassen = (
        gruppe is not None
        and gruppe == _letzte_gruppe
        and jetzt - _letzte_zeit <= 1.5
        and bool(_verlauf)
    )

    if not zusammenfassen:
        _verlauf.append(vorher)

        if len(_verlauf) > _maximale_schritte:
            _verlauf.pop(0)

    _letzte_gruppe = gruppe
    _letzte_zeit = jetzt

    button_aktualisieren()


def button_aktualisieren():
    """
    Aktiviert den Rückgängig-Button,
    wenn mindestens eine Änderung gespeichert ist.

    Rückgabe:
        None.
    """
    button = document.getElementById("undoBtn")

    if button:
        button.disabled = not bool(_verlauf)


def rueckgaengig(event=None):
    """
    Stellt den vorherigen Bearbeitungszustand wieder her.

    Parameter:
        event: Optionales Klickereignis des Browsers.

    Rückgabe:
        None.

    Aktualisiert anschließend das UML-Diagramm,
    den Python-Code und die Aufgabenstellung.
    """
    global _letzte_gruppe, _letzte_zeit

    if not _verlauf:
        return

    vorher = _verlauf.pop()

    _letzte_gruppe = None
    _letzte_zeit = 0.0

    # Vorherigen UML-Zustand wiederherstellen.
    state.umlClasses[:] = deepcopy(
        vorher["klassen"]
    )

    state.nextAttributeId = vorher["attribut_id"]
    state.nextMethodId = vorher["methoden_id"]

    # Vorherigen Stand des Codefelds wiederherstellen.
    # code_wiederherstellen() zeigt ihn weiter unten an.
    state.pythonCode = vorher.get("code", "")
    state.codeManuellBearbeitet = vorher.get("code_manuell", False)

    # Vorherige Aufgabenstellung wiederherstellen.
    from app.assignments import current_task

    current_task.clear()
    current_task.update(
        deepcopy(vorher["aufgabe"])
    )

    window.taskEditorUI.render(
        current_task["title"],
        current_task["description_html"],
    )

    # UML-Anzeige erneut zeichnen.
    from app.uml_view import (
        renderUmlDiagram,
        ansichtModus,
        updateGetterSetterButtons,
    )

    # Nicht generateCode(): das würde wiederhergestellten
    # manuellen Code sofort wieder verwerfen.
    from app.code_editor import code_wiederherstellen

    if state.bearbeitungAktiv:
        renderUmlDiagram()
    else:
        ansichtModus()

    updateGetterSetterButtons()
    code_wiederherstellen()

    # Button nach dem Rückgängigmachen aktualisieren.
    button_aktualisieren()
