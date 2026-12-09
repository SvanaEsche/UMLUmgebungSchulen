

from js import document, window

from app.code_generator import generateCode

from app.uml_model import (
    updateClassName as updateClassNameInModel,
    updateAttribute as updateAttributeInModel,
    updateMethod as updateMethodInModel,
    addAttribute as addAttributeInModel,
    addMethod as addMethodInModel,
    removeAttribute as removeAttributeInModel,
    removeMethod as removeMethodInModel,
)

from app.uml_view import (
    configure_uml_view,
    renderUmlDiagram,
    updateGetterSetterButtons,
    refresh_constructor_inputs,
    refresh_inputs,
    resizeUmlClasses,
    ansichtModus,
)

from app.json_io import (
    configure_json_io,
    openExportModal,
    openImportModal,
    handleJsonFileInput,
)

from app.drag_sort import configure_drag_sort
# Bearbeitbares Python-Codefeld.
from app.code_editor import configure_code_editor
# Verwaltung der vorherigen Bearbeitungszustände.
from app import history

# Aufgabenverwaltung von Python steuern.
from app.assignments import configure_assignment_handlers

from app.ui_events import (
    add_listener,
    toggleCodePanel,
    configure_uml_handlers,
    toggleBearbeitung,
    handle_getter_click,
    handle_setter_click,
)


# ==========================================
# UML-Klassen, Attribute und Methoden ändern
# ==========================================

# Aktualisiert den Klassennamen und passt die Darstellung an
def updateClassName(classId, newName):
    # Zustand vor der Namensänderung merken.
    vorher = history.zustand_merken()

    if updateClassNameInModel(classId, newName):
        history.aenderung_speichern(
            vorher,
            f"klassenname:{classId}"
        )
        generateCode()
        resizeUmlClasses()


# Aktualisiert ein Attribut und die davon abhängigen Methoden
def updateAttribute(classId, attrId, field, value):
     # Zustand vor der Änderung des Attributs merken.
    vorher = history.zustand_merken()
    umlClass = updateAttributeInModel(
        classId,
        attrId,
        field,
        value,
    )

    if umlClass is not None:
        history.aenderung_speichern(
            vorher,
            f"attribut:{classId}:{attrId}:{field}"
        )
        refresh_inputs(umlClass)
        refresh_constructor_inputs(umlClass)
        updateGetterSetterButtons()
        generateCode()
        resizeUmlClasses()


# Aktualisiert eine Methode und zeichnet bei Bedarf das Diagramm neu
def updateMethod(classId, methodId, field, value):
    vorher = history.zustand_merken()
    result = updateMethodInModel(
        classId,
        methodId,
        field,
        value,
    )

    if result is None:
        return
    
    history.aenderung_speichern(
        vorher,
        f"methode:{classId}:{methodId}:{field}"
    )

    if result["method_changed"]:
        renderUmlDiagram()

    generateCode()
    resizeUmlClasses()

    if result["rerender"]:
        renderUmlDiagram()


# ==========================================
# Attribute und Methoden hinzufügen
# ==========================================

# Fügt ein neues Attribut hinzu und aktualisiert das UML-Diagramm
def addAttribute(classId):
    vorher = history.zustand_merken()
    if addAttributeInModel(classId):
        history.aenderung_speichern(vorher)
        renderUmlDiagram()


# Fügt eine neue Methode hinzu und aktualisiert die Darstellung
def addMethod(classId):
    vorher = history.zustand_merken()
    if addMethodInModel(classId):
        history.aenderung_speichern(vorher)
        updateGetterSetterButtons()
        renderUmlDiagram()


# ==========================================
# Attribute und Methoden entfernen
# ==========================================

# Entfernt ein Attribut und aktualisiert Diagramm und Python-Code
def removeAttribute(classId, attrId):
    vorher = history.zustand_merken()
    if removeAttributeInModel(classId, attrId):
        history.aenderung_speichern(vorher)
        updateGetterSetterButtons()
        renderUmlDiagram()
        generateCode()


# Entfernt eine Methode und aktualisiert Diagramm und Python-Code
def removeMethod(classId, methodId):
    vorher = history.zustand_merken()
    if removeMethodInModel(classId, methodId):
        history.aenderung_speichern(vorher)
        updateGetterSetterButtons()
        renderUmlDiagram()
        generateCode()


# ==========================================
# Aktualisierung nach Import und Sortierung
# ==========================================

# Zeichnet die Anwendung nach einem JSON-Import neu
def refreshAfterJsonImport():
    renderUmlDiagram()
    generateCode()


# Zeichnet die Anwendung nach einer Drag-&-Drop-Sortierung neu
def refreshAfterSort():
    renderUmlDiagram()
    generateCode()


# ==========================================
# Benutzeroberfläche initialisieren
# ==========================================

# Verbindet die Module und registriert die Benutzeraktionen
def on_dom_content_loaded(event=None):
    # Bearbeitungsfunktionen mit den UI-Ereignissen verbinden
    configure_uml_handlers(
        update_class_name=updateClassName,
        update_attribute=updateAttribute,
        update_method=updateMethod,
        add_attribute=addAttribute,
        add_method=addMethod,
        remove_attribute=removeAttribute,
        remove_method=removeMethod,
        getter_click=handle_getter_click,
        setter_click=handle_setter_click,
        show_readonly=ansichtModus,
        show_editable=renderUmlDiagram,
    )

    # Aktualisierungsfunktionen der einzelnen Module registrieren
    configure_json_io(refreshAfterJsonImport)
    configure_drag_sort(refreshAfterSort)
    configure_uml_view(updateGetterSetterButtons)
    configure_code_editor()

    # UML-Diagramm und generierten Python-Code erstmals anzeigen
    renderUmlDiagram()
    generateCode()
    updateGetterSetterButtons()

    # Aufgabenfenster über die zentrale Python-Aufgabenverwaltung anbinden.
    configure_assignment_handlers()
    # Rückgängig-Button mit dem Bearbeitungsverlauf verbinden.
    history.button_aktualisieren()

    add_listener(
        document.getElementById("undoBtn"),
        "click",
        history.rueckgaengig,
    )

    # Gemeinsamer Button für Bearbeiten und Sperren
    add_listener(
        document.getElementById("editModeBtn"),
        "click",
        toggleBearbeitung,
    )

    # Generierten Python-Code ein- oder ausblenden
    add_listener(
        document.getElementById("toggleCode"),
        "click",
        toggleCodePanel,
    )

    # JSON-Import und -Export aktivieren
    add_listener(
        document.getElementById("exportJson"),
        "click",
        openExportModal,
    )

    add_listener(
        document.getElementById("importJson"),
        "click",
        openImportModal,
    )

    # Klassenbreiten bei einer Änderung der Fenstergröße anpassen
    add_listener(
        window,
        "resize",
        resizeUmlClasses,
    )


# ==========================================
# Programmstart
# ==========================================

# Startet die Anwendung, sobald die HTML-Seite bereit ist
def init_handlers():
    if document.readyState == "loading":
        add_listener(
            document,
            "DOMContentLoaded",
            on_dom_content_loaded,
        )
    else:
        on_dom_content_loaded()

    # Reagiert auf die Auswahl einer JSON-Datei
    add_listener(
        document.getElementById("jsonFileInput"),
        "change",
        handleJsonFileInput,
    )


# Anwendung starten
init_handlers()
