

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

from app.ui_events import (
    add_listener,
    toggleCodePanel,
    configure_uml_handlers,
    modusWechselnNachAnsicht,
    modusWechselnNachBearbeiten,
    handle_getter_click,
    handle_setter_click,
)


# ==========================================
# UML-Klassen, Attribute und Methoden ändern
# ==========================================

# Aktualisiert den Klassennamen und passt die Darstellung an
def updateClassName(classId, newName):
    if updateClassNameInModel(classId, newName):
        generateCode()
        resizeUmlClasses()


# Aktualisiert ein Attribut und die davon abhängigen Methoden
def updateAttribute(classId, attrId, field, value):
    umlClass = updateAttributeInModel(
        classId,
        attrId,
        field,
        value,
    )

    if umlClass is not None:
        refresh_inputs(umlClass)
        refresh_constructor_inputs(umlClass)
        updateGetterSetterButtons()
        generateCode()
        resizeUmlClasses()


# Aktualisiert eine Methode und zeichnet bei Bedarf das Diagramm neu
def updateMethod(classId, methodId, field, value):
    result = updateMethodInModel(
        classId,
        methodId,
        field,
        value,
    )

    if result is None:
        return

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
    if addAttributeInModel(classId):
        renderUmlDiagram()


# Fügt eine neue Methode hinzu und aktualisiert die Darstellung
def addMethod(classId):
    if addMethodInModel(classId):
        updateGetterSetterButtons()
        renderUmlDiagram()


# ==========================================
# Attribute und Methoden entfernen
# ==========================================

# Entfernt ein Attribut und aktualisiert Diagramm und Python-Code
def removeAttribute(classId, attrId):
    if removeAttributeInModel(classId, attrId):
        updateGetterSetterButtons()
        renderUmlDiagram()
        generateCode()


# Entfernt eine Methode und aktualisiert Diagramm und Python-Code
def removeMethod(classId, methodId):
    if removeMethodInModel(classId, methodId):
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

    # UML-Diagramm und generierten Python-Code erstmals anzeigen
    renderUmlDiagram()
    generateCode()
    updateGetterSetterButtons()

    # Zwischen Ansichtsmodus und Bearbeitungsmodus wechseln
    add_listener(
        document.getElementById("ansichtmodus"),
        "click",
        modusWechselnNachAnsicht,
    )

    add_listener(
        document.getElementById("bearbeitenModus"),
        "click",
        modusWechselnNachBearbeiten,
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
