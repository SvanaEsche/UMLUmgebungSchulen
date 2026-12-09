"""
Aufgabenverwaltung unserer UML-Anwendung.

Verantwortlich für:
- Aktuelle Aufgabe
- Aufgabenfenster öffnen
- Titel und Beschreibung speichern
- Aufgabenfenster schließen

Noch keine JSON-Speicherung. Keine Änderung der UML-Klassen.
"""

from js import document, window

from app.ui_events import add_listener


# ==========================================
# AKTUELLE AUFGABE
# ==========================================

# Beide Zeichenketten stammen anfangs aus der HTML-Beispielaufgabe. Speichern oder Import ersetzt sie.
current_task = {
    "title": "",
    "description_html": "",
}


# ==========================================
# BUTTONS AKTIVIEREN
# ==========================================

def configure_assignment_handlers():
    """
    Übernimmt die Startaufgabe und verbindet vier Bedienelemente über add_listener.
    Ohne Parameter und Rückgabewert. Fehlen die Anzeigeelemente, meldet ein RuntimeError die ID.
    """

    title_element = document.getElementById(
        "taskTitle"
    )

    description_element = document.getElementById(
        "taskDescription"
    )

    if not title_element or not description_element:
        raise RuntimeError(
            "HTML: taskTitle oder taskDescription fehlt."
        )

    # Bereits angezeigte Aufgabe beim Start übernehmen.
    current_task["title"] = (
        str(title_element.textContent)
        .removeprefix("Aufgabe: ")
        .strip()
    )

    current_task["description_html"] = str(
        description_element.innerHTML
    )

    # ======================================
    # AUFGABE BEARBEITEN
    # ======================================

    def open_task(event=None):
        """Öffnet den Browsereditor mit Titel und bereinigter Beschreibung der aktuellen Aufgabe.

        event: Browserereignis des auslösenden Elements.
        Rückgabe: None.
        """

        window.taskEditorUI.open(
            current_task["title"],
            current_task["description_html"],
        )

    # ======================================
    # AUFGABE SPEICHERN
    # ======================================
            # Zustand vor dem Speichern der Aufgabe merken.
    from app import history
    vorher = history.zustand_merken()
    def save_task(event):
        """Unterbindet die Formularnavigation, prüft beide Eingaben und speichert die gültige Aufgabe.

        event: Browserereignis des auslösenden Elements.
        Rückgabe: None.
        """

        event.preventDefault()

        title = str(
            window.taskEditorUI.getTitle()
        ).strip()

        description_html = str(
            window.taskEditorUI.getDescription()
        )

        plain_text = str(
            window.taskEditorUI.getPlainText()
        ).strip()

        # Leere Angaben verhindern.
        if not title or not plain_text:
            window.alert(
                "Bitte Titel und Aufgabenbeschreibung eingeben."
            )
            return

        # Daten ausschließlich in Python verwalten.
        current_task["title"] = title

        current_task["description_html"] = (
            description_html
        )
                # Gespeicherte Aufgabenänderung in den Verlauf aufnehmen.
        history.aenderung_speichern(vorher)

        # Neue Werte auf der Webseite anzeigen.
        window.taskEditorUI.render(
            title,
            description_html,
        )

        # Fenster schließen.
        window.taskEditorUI.close()

    # ======================================
    # FENSTER SCHLIESSEN
    # ======================================

    def close_task(event=None):
        """Schließt den Aufgabeneditor und verwirft den Formularentwurf.

        event: Browserereignis des auslösenden Elements.
        Rückgabe: None.
        """
        window.taskEditorUI.close()

    # ======================================
    # HTML-BUTTONS VERBINDEN
    # ======================================

    # Ein Button: Aufgabe schreiben/bearbeiten.
    add_listener(
        document.getElementById("editTaskBtn"),
        "click",
        open_task,
    )

    # Speichern über das Formular.
    add_listener(
        document.getElementById("taskForm"),
        "submit",
        save_task,
    )

    # X zum Schließen.
    add_listener(
        document.getElementById("closeTaskBtn"),
        "click",
        close_task,
    )

    # Abbrechen.
    add_listener(
        document.getElementById("cancelTaskBtn"),
        "click",
        close_task,
    )
