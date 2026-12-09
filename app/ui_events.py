
from js import document
from pyodide.ffi import create_proxy

from app.state import umlClasses
from app import state, history
from app.uml_model import setAccessModifier
from app.code_generator import generateCode

from app.getter_setter import (
    get_attr_type,
    get_existing_getter_setter,
    add_getter_method,
    add_setter_method,
)

from app.drag_sort import (
    handle_sort_drag_start,
    handle_sort_drag_end,
    handle_sort_list_dragover,
    handle_sort_list_drop,
)


# ==========================================
# Event-Verwaltung und Initialisierung
# ==========================================

# Speichert JavaScript-Proxies und die Funktionen der Anwendung
event_proxies = []
uml_callbacks = {}


# Verbindet Benutzeraktionen mit den Funktionen der anderen Module
def configure_uml_handlers(**callbacks):
    uml_callbacks.clear()
    uml_callbacks.update(callbacks)


# Registriert einen Event-Listener für ein HTML-Element
def add_listener(element, event_name, handler):
    if not element:
        return

    proxy = create_proxy(handler)
    element.addEventListener(event_name, proxy)

    # Proxy speichern, damit er vom Browser weiter verwendet werden kann
    event_proxies.append(proxy)


# Verknüpft einen Button oder ein HTML-Element mit einer Klickfunktion
def set_onclick(element, handler):
    if not element:
        return

    proxy = create_proxy(handler)
    element.onclick = proxy
    event_proxies.append(proxy)


# ==========================================
# Zugriffstypen und Codebereich
# ==========================================

# Ändert den Zugriffstyp eines Attributs oder einer Methode
def changeAccessModifier(event):
        # Zustand vor der Änderung der Zugriffsrechte merken.
    vorher = history.zustand_merken()
    target = event.target
    accessType = target.dataset.access
    classId = int(target.dataset.classId)

    # Zugriffstyp eines Attributs ändern
    if target.hasAttribute("data-attr-id"):
        attributeId = int(target.getAttribute("data-attr-id"))

        setAccessModifier(classId, attributeId, None, accessType)

        for button in document.querySelectorAll(
            f'button[data-attr-id="{attributeId}"].access-btn'
        ):
            button.classList.remove("selected")

    # Zugriffstyp einer Methode ändern
    elif target.hasAttribute("data-method-id"):
        methodId = int(target.getAttribute("data-method-id"))

        setAccessModifier(classId, None, methodId, accessType)

        for button in document.querySelectorAll(
            f'button[data-method-id="{methodId}"].access-btn'
        ):
            if button.id == "remove":
                continue

            button.classList.remove("selected")

    # Gewählten Button markieren und Python-Code aktualisieren
    target.classList.add("selected")
    history.aenderung_speichern(vorher)
    generateCode()


# Blendet den Bereich mit dem generierten Python-Code ein oder aus
def toggleCodePanel(event=None):
    codePanel = document.getElementById("codePanel")

    if codePanel.classList.contains("collapsed"):
        codePanel.classList.remove("collapsed")
    else:
        codePanel.classList.add("collapsed")


# ==========================================
# UML-Eingabefelder und Buttons
# ==========================================

# Verbindet die Elemente des UML-Diagramms mit ihren Ereignisfunktionen
def addEventListeners():
    if not uml_callbacks:
        raise RuntimeError(
            "UML-Event-Funktionen wurden nicht eingerichtet."
        )

    # Änderungen am Klassennamen erkennen
    for input_elem in document.querySelectorAll(
        ".uml-class-header input"
    ):
        def on_class_input(event):
            classId = int(
                event.target.getAttribute("data-class-id")
            )

            uml_callbacks["update_class_name"](
                classId,
                event.target.value
            )

        add_listener(input_elem, "input", on_class_input)

    # Änderungen an Attributen und Methoden erkennen
    for input_elem in document.querySelectorAll(".uml-item input"):
        def on_item_input(event):
            classId = int(
                event.target.getAttribute("data-class-id")
            )
            field = event.target.getAttribute("data-field")

            if event.target.hasAttribute("data-attr-id"):
                attrId = int(
                    event.target.getAttribute("data-attr-id")
                )

                uml_callbacks["update_attribute"](
                    classId,
                    attrId,
                    field,
                    event.target.value
                )

            elif event.target.hasAttribute("data-method-id"):
                methodId = int(
                    event.target.getAttribute("data-method-id")
                )

                uml_callbacks["update_method"](
                    classId,
                    methodId,
                    field,
                    event.target.value
                )

        add_listener(input_elem, "input", on_item_input)

    # Buttons zum Hinzufügen von Attributen
    for button in document.querySelectorAll(".add-attr"):
        def on_add_attr(event):
            classId = int(
                event.target.getAttribute("data-class-id")
            )

            uml_callbacks["add_attribute"](classId)

        add_listener(button, "click", on_add_attr)

    # Buttons zum Hinzufügen von Methoden
    for button in document.querySelectorAll(".add-method"):
        def on_add_method(event):
            classId = int(
                event.target.getAttribute("data-class-id")
            )

            uml_callbacks["add_method"](classId)

        add_listener(button, "click", on_add_method)

    # Buttons zum Entfernen von Attributen
    for button in document.querySelectorAll(".remove-attr"):
        def on_remove_attr(event):
            classId = int(
                event.target.getAttribute("data-class-id")
            )
            attrId = int(
                event.target.getAttribute("data-attr-id")
            )

            uml_callbacks["remove_attribute"](
                classId,
                attrId
            )

        add_listener(button, "click", on_remove_attr)

    # Buttons zum Entfernen von Methoden
    for button in document.querySelectorAll(".remove-method"):
        def on_remove_method(event):
            classId = int(
                event.target.getAttribute("data-class-id")
            )
            methodId = int(
                event.target.getAttribute("data-method-id")
            )

            uml_callbacks["remove_method"](
                classId,
                methodId
            )

        add_listener(button, "click", on_remove_method)

    # Buttons für öffentliche, private und geschützte Zugriffe
    for button in document.querySelectorAll(".access-btn"):
        add_listener(button, "click", changeAccessModifier)

    # Getter- und Setter-Buttons registrieren
    for button in document.querySelectorAll(".getter"):
        add_listener(
            button,
            "click",
            uml_callbacks["getter_click"]
        )

    for button in document.querySelectorAll(".setter"):
        add_listener(
            button,
            "click",
            uml_callbacks["setter_click"]
        )

    # Drag & Drop für Attribute und Methoden aktivieren
    for item in document.querySelectorAll(".sortable-item"):
        add_listener(
            item,
            "dragstart",
            handle_sort_drag_start
        )
        add_listener(
            item,
            "dragend",
            handle_sort_drag_end
        )

    for sort_list in document.querySelectorAll(".sortable-list"):
        add_listener(
            sort_list,
            "dragover",
            handle_sort_list_dragover
        )
        add_listener(
            sort_list,
            "drop",
            handle_sort_list_drop
        )


# ==========================================
# Wechsel zwischen Ansicht und Bearbeitung
# ==========================================

# Aktiviert den schreibgeschützten Ansichtsmodus
def modusWechselnNachAnsicht(event=None):
    umlPanel = document.getElementById("umlDiagram")
    # Das UML-Diagramm bleibt auch im Ansichtsmodus sichtbar.
    umlPanel.classList.remove("collapsed")

    # UML-Diagramm ohne Bearbeitungsfelder anzeigen
    uml_callbacks["show_readonly"]()


# Aktiviert den Bearbeitungsmodus
def modusWechselnNachBearbeiten(event=None):
    umlPanel = document.getElementById("umlDiagram")
    umlPanel.classList.remove("collapsed")

    # UML-Diagramm mit Eingabefeldern und Buttons neu zeichnen
    uml_callbacks["show_editable"]()


# ==========================================
# Gemeinsamer Bearbeiten/Sperren-Button
# ==========================================


def toggleBearbeitung(event=None):
    """Schaltet UML-Diagramm und Aufgabenbutton zwischen Bearbeiten und Sperren um.

    Parameter:
        event: Optionales Browser-Klickereignis; wird nicht ausgewertet.

    Rückgabe:
        None. Ändert die Darstellung, die Zugänglichkeit und den zentralen
        Bearbeitungszustand in app.state.
    """
    state.bearbeitungAktiv = not state.bearbeitungAktiv

    uml_panel = document.getElementById("umlDiagram")
    button = document.getElementById("editModeBtn")
    icon = document.getElementById("editModeIcon")
    tooltip = document.getElementById("editModeTooltip")

    if state.bearbeitungAktiv:
        modusWechselnNachBearbeiten()
        uml_panel.style.pointerEvents = "auto"
        icon.src = "button/pencil-svgrepo-com.svg"
        beschreibung = "Bearbeitung sperren"
    else:
        modusWechselnNachAnsicht()
        uml_panel.style.pointerEvents = "none"
        icon.src = "button/pencil-slash-svgrepo-com.svg"
        beschreibung = "Bearbeitung freigeben"

    button.setAttribute("aria-label", beschreibung)
    button.setAttribute(
        "aria-pressed",
        "true" if state.bearbeitungAktiv else "false"
    )
    button.title = beschreibung
    tooltip.textContent = beschreibung

    # Die Aufgabenstellung wird mit demselben Stift gesperrt/freigegeben.
    document.getElementById("editTaskBtn").disabled = not state.bearbeitungAktiv

    # Das Python-Codefeld ebenfalls sperren/freigeben.
    # Später Import, weil code_editor selbst dieses Modul importiert.
    from app.code_editor import bearbeitung_setzen
    bearbeitung_setzen(state.bearbeitungAktiv)


# ==========================================
# Getter- und Setter-Buttons
# ==========================================

# Erstellt für ein Attribut eine Getter-Methode
def handle_getter_click(event):
    target = event.target
    classId = int(target.dataset.classId)
    attrId = int(target.dataset.attrId)

    # Klasse und zugehöriges Attribut suchen
    for umlClass in umlClasses:
        if umlClass["id"] != classId:
            continue

        for attribute in umlClass["attributes"]:
            if attribute["id"] != attrId:
                continue

            attr_str = attribute["attr"]

            if not attr_str or not attr_str.strip():
                return

            attr_name = attr_str.split(":")[0].strip()
            attr_type = get_attr_type(attr_str)

            # Prüfen, ob bereits ein Getter existiert
            existing = get_existing_getter_setter(
                umlClass,
                attr_name
            )

            if existing["has_getter"]:
                return
                        # Zustand vor dem Erstellen des Getters merken.
            vorher = history.zustand_merken()
            add_getter_method(
                umlClass,
                attr_name,
                attr_type
            )

            attribute["has_getter"] = True
            history.aenderung_speichern(vorher)

            # UML-Diagramm und generierten Python-Code aktualisieren
            uml_callbacks["show_editable"]()
            generateCode()
            return


# Erstellt für ein Attribut eine Setter-Methode
def handle_setter_click(event):
    target = event.target
    classId = int(target.dataset.classId)
    attrId = int(target.dataset.attrId)

    # Klasse und zugehöriges Attribut suchen
    for umlClass in umlClasses:
        if umlClass["id"] != classId:
            continue

        for attribute in umlClass["attributes"]:
            if attribute["id"] != attrId:
                continue

            attr_str = attribute["attr"]

            if not attr_str or not attr_str.strip():
                return

            attr_name = attr_str.split(":")[0].strip()
            attr_type = get_attr_type(attr_str)

            # Prüfen, ob bereits ein Setter existiert
            existing = get_existing_getter_setter(
                umlClass,
                attr_name
            )
                        # Zustand vor dem Erstellen des Setters merken.
            vorher = history.zustand_merken()
            if existing["has_setter"]:
                return
                        # Zustand vor dem Erstellen des Setters merken.
            vorher = history.zustand_merken()
            add_setter_method(
                umlClass,
                attr_name,
                attr_type
            )

            attribute["has_setter"] = True
            history.aenderung_speichern(vorher)

            # UML-Diagramm und generierten Python-Code aktualisieren
            uml_callbacks["show_editable"]()
            generateCode()
            return
