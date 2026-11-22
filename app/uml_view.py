
import math

from js import document, window

from app.state import umlClasses

from app.getter_setter import (
    get_attr_type,
    is_getter_button_disabled,
    is_setter_button_disabled,
    checkObRückgabeTypHandelt,
    checkObGetterTypeRichtigIst,
    checkObSetterParamGeändert,
)

from app.uml_model import (
    is_constructor_method,
    get_sorted_methods,
)

from app.ui_events import addEventListeners


# ==========================================
# Einstellungen der UML-Darstellung
# ==========================================

# Schriftart für die Berechnung der Klassenbreite
UI_FONT = "15px 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif"

# Gemeinsame Variablen für Darstellung und Aktualisierung
measureTextWidth_canvas = None
update_buttons_callback = None


# ==========================================
# Hilfsfunktionen für die Darstellung
# ==========================================

# Markiert den aktuell ausgewählten Zugriffstyp
def getSelected(current, expected):
    return "selected" if current == expected else ""


# Bereitet den Zugriffstyp für die Anzeige vor
def access_display(value):
    return "null" if value is None else value


# Berechnet die Breite eines Textes mithilfe eines Canvas
def measureTextWidth(text=""):
    global measureTextWidth_canvas

    if measureTextWidth_canvas is None:
        measureTextWidth_canvas = document.createElement("canvas")

    context = measureTextWidth_canvas.getContext("2d")

    if not context:
        return len(text) * 8

    context.font = UI_FONT
    return context.measureText(text).width


# Berechnet die benötigte Breite einer UML-Klasse
def calculateClassWidth(umlClass):
    padding = 100
    umlDiagram = document.getElementById("umlDiagram")

    containerWidth = (
        (
            umlDiagram.parentElement.clientWidth
            if umlDiagram and umlDiagram.parentElement
            else None
        )
        or (umlDiagram.clientWidth if umlDiagram else None)
        or window.innerWidth
    )

    containerWidth -= 40
    minWidth = min(350, containerWidth)

    # Längsten Text aus Klassenname, Attributen und Methoden ermitteln
    maxTextWidth = measureTextWidth(umlClass["name"])

    for attr in umlClass["attributes"]:
        maxTextWidth = max(
            maxTextWidth,
            measureTextWidth(attr["attr"]),
        )

    for method in umlClass["methods"]:
        maxTextWidth = max(
            maxTextWidth,
            measureTextWidth(method["methode"]),
        )

    return max(minWidth, math.ceil(maxTextWidth + padding))


# Passt die Breite aller dargestellten UML-Klassen an
def resizeUmlClasses(event=None):
    umlDiagram = document.getElementById("umlDiagram")

    if not umlDiagram:
        return

    for index, umlClass in enumerate(umlClasses):
        classElement = umlDiagram.children[index]

        if classElement:
            classElement.style.width = (
                f"{calculateClassWidth(umlClass)}px"
            )


# ==========================================
# Initialisierung der UML-Darstellung
# ==========================================

# Registriert die Funktion zur Aktualisierung der Getter-/Setter-Buttons
def configure_uml_view(callback):
    global update_buttons_callback
    update_buttons_callback = callback


# ==========================================
# UML-Diagramm im Bearbeitungsmodus
# ==========================================

# Erstellt die bearbeitbare HTML-Darstellung aller UML-Klassen
def renderUmlDiagram():
    # Aktuelles Eingabefeld und Cursorposition für später speichern
    active_element = document.activeElement

    active_attr_id = (
        active_element.getAttribute("data-attr-id")
        if active_element else None
    )

    active_method_id = (
        active_element.getAttribute("data-method-id")
        if active_element else None
    )

    active_class_id = (
        active_element.getAttribute("data-class-id")
        if active_element else None
    )

    active_field = (
        active_element.getAttribute("data-field")
        if active_element else None
    )

    cursor_position = (
        active_element.selectionStart
        if active_element and hasattr(active_element, "selectionStart")
        else None
    )

    umlDiagram = document.getElementById("umlDiagram")
    umlDiagram.innerHTML = ""

    # Jede UML-Klasse einzeln als HTML-Element darstellen
    for umlClass in umlClasses:
        classElement = document.createElement("div")
        classElement.className = "uml-class"

        # Attribute mit Zugriffstypen und Getter-/Setter-Buttons
        attributes_html = "".join(
            f"""
            <div class="uml-item sortable-item"
                 draggable="true"
                 data-no-class-drag="true"
                 data-sort-kind="attr"
                 data-item-id="{attri['id']}"
                 data-class-id="{umlClass['id']}">

                <span class="drag-handle"
                      title="Attribut ziehen"
                      data-no-class-drag="true">::</span>

                <button class="btn-small access-btn {getSelected(attri.get('access'), '+')}"
                        data-access="+"
                        data-class-id="{umlClass['id']}"
                        data-attr-id="{attri['id']}">+</button>

                <button class="btn-small access-btn {getSelected(attri.get('access'), '-')}"
                        data-access="-"
                        data-class-id="{umlClass['id']}"
                        data-attr-id="{attri['id']}">-</button>

                <button class="btn-small access-btn {getSelected(attri.get('access'), '#')}"
                        data-access="#"
                        data-class-id="{umlClass['id']}"
                        data-attr-id="{attri['id']}">#</button>

                <input type="text"
                       value="{attri['attr']}"
                       data-class-id="{umlClass['id']}"
                       data-attr-id="{attri['id']}"
                       data-field="attr"
                       placeholder="Attributname:Datentyp">

                <button class="remove-attr"
                        id="remove"
                        data-class-id="{umlClass['id']}"
                        data-attr-id="{attri['id']}">×</button>

                <button class="btn-small-getter-setter access-btn-getter-setter getter"
                        data-access="g"
                        data-class-id="{umlClass['id']}"
                        data-attr-id="{attri['id']}"
                        {'disabled' if is_getter_button_disabled(umlClass, attri) else ''}
                        title="{'Getter bereits vorhanden' if is_getter_button_disabled(umlClass, attri) else 'Getter-Methode generieren'}">g</button>

                <button class="btn-small-getter-setter access-btn-getter-setter setter"
                        data-access="s"
                        data-class-id="{umlClass['id']}"
                        data-attr-id="{attri['id']}"
                        {'disabled' if is_setter_button_disabled(umlClass, attri) else ''}
                        title="{'Setter bereits vorhanden' if is_setter_button_disabled(umlClass, attri) else 'Setter-Methode generieren'}">s</button>

            </div>
            """
            for attri in umlClass["attributes"]
        )

        # Methoden anzeigen; Konstruktoren besitzen eine eigene Darstellung
        methods_html = "".join(
            (
                f"""
                <div class="uml-item sortable-item"
                     draggable="true"
                     data-no-class-drag="true"
                     data-sort-kind="method"
                     data-item-id="{method['id']}"
                     data-class-id="{umlClass['id']}">

                    <span class="drag-handle"
                          title="Methode ziehen"
                          data-no-class-drag="true">::</span>

                    <button class="btn-small access-btn {getSelected(method.get('access'), '+')}"
                            data-access="+"
                            data-class-id="{umlClass['id']}"
                            data-method-id="{method['id']}">+</button>

                    <button class="btn-small access-btn {getSelected(method.get('access'), '-')}"
                            data-access="-"
                            data-class-id="{umlClass['id']}"
                            data-method-id="{method['id']}">-</button>

                    <button class="btn-small access-btn {getSelected(method.get('access'), '#')}"
                            data-access="#"
                            data-class-id="{umlClass['id']}"
                            data-method-id="{method['id']}">#</button>

                    <input type="text"
                           value="{method['methode']}"
                           data-class-id="{umlClass['id']}"
                           data-method-id="{method['id']}"
                           data-field="methode"
                           placeholder="Methodenname(Parameter):Rückgabetyp">

                    <button class="remove-method"
                            id="remove"
                            data-class-id="{umlClass['id']}"
                            data-method-id="{method['id']}">×</button>

                </div>
                """
                if not is_constructor_method(method.get("methode"))
                else
                f"""
                <div class="uml-item constructor-item"
                     data-no-class-drag="true">

                    <span class="drag-handle-placeholder"
                          aria-hidden="true"></span>

                    <input type="text"
                           value="{method['methode']}"
                           data-class-id="{umlClass['id']}"
                           data-method-id="{method['id']}"
                           data-field="methode"
                           placeholder="Methodenname(Parameter):Rückgabetyp">

                </div>
                """
            )
            for method in get_sorted_methods(umlClass)
        )

        # Klassenname, Attribute und Methoden zusammensetzen
        classElement.innerHTML = f"""
            <div class="uml-class-header">
                <input type="text"
                       value="{umlClass['name']}"
                       data-class-id="{umlClass['id']}"
                       data-field="name"
                       placeholder="Klassenname"
                       style="text-align: center; border: none; background-color: white; width:90%">
            </div>

            <div class="uml-class-attributes">
                <div class="attributes-list sortable-list"
                     data-class-id="{umlClass['id']}">
                    {attributes_html}
                </div>

                <button class="add-attr add-btn"
                        data-class-id="{umlClass['id']}"
                        style="width:100%; background-color: white; color:#000000 !important;">+</button>
            </div>

            <div class="uml-class-methods">
                <div class="methods-list sortable-list"
                     data-class-id="{umlClass['id']}">
                    {methods_html}
                </div>

                <button class="add-method add-btn"
                        data-class-id="{umlClass['id']}"
                        style="width:100%; background-color: white; color:#000000 !important;">+</button>
            </div>
        """

        umlDiagram.appendChild(classElement)

    # Nach dem Zeichnen Ereignisse und Klassenbreiten aktualisieren
    addEventListeners()
    resizeUmlClasses()

    if update_buttons_callback is not None:
        update_buttons_callback()

    # Eingabefokus und Cursorposition wiederherstellen
    if active_element and active_element.tagName == "INPUT":
        if active_method_id:
            new_input = document.querySelector(
                f'input[data-method-id="{active_method_id}"]'
                f'[data-field="{active_field}"]'
                f'[data-class-id="{active_class_id}"]'
            )

        elif active_attr_id:
            new_input = document.querySelector(
                f'input[data-attr-id="{active_attr_id}"]'
                f'[data-field="{active_field}"]'
                f'[data-class-id="{active_class_id}"]'
            )

        else:
            new_input = document.querySelector(
                f'.uml-class-header input[data-field="name"]'
                f'[data-class-id="{active_class_id}"]'
            )

        if new_input:
            new_input.focus()

            if (
                cursor_position is not None
                and hasattr(new_input, "setSelectionRange")
            ):
                new_input.setSelectionRange(
                    cursor_position,
                    cursor_position,
                )


# ==========================================
# Getter- und Setter-Buttons aktualisieren
# ==========================================

# Prüft vorhandene Getter/Setter und setzt den Zustand ihrer Buttons
def updateGetterSetterButtons():
    for umlClass in umlClasses:
        class_id = umlClass["id"]

        for attr in umlClass["attributes"]:
            attr_id = attr["id"]
            attr_full = attr["attr"]

            # Attributnamen aus der UML-Angabe auslesen
            if not attr_full:
                attr_name = ""
            else:
                attr_name = attr_full.split(":")[0].strip()

            if not attr_name:
                continue

            has_getter = False
            has_setter = False

            # Vorhandene Getter- und Setter-Methoden suchen
            for method in umlClass["methods"]:
                method_text = method.get("methode", "")

                if not method_text:
                    continue

                method_name = (
                    method_text.split("(")[0].strip()
                    if "(" in method_text
                    else method_text.strip()
                )

                if method_name == f"get_{attr_name}":
                    has_getter = True

                if method_name == f"set_{attr_name}":
                    has_setter = True

            # Zugehörige Buttons über ihre Klassen- und Attribut-ID finden
            getter_btn = document.querySelector(
                f'.getter[data-class-id="{class_id}"]'
                f'[data-attr-id="{attr_id}"]'
            )

            setter_btn = document.querySelector(
                f'.setter[data-class-id="{class_id}"]'
                f'[data-attr-id="{attr_id}"]'
            )

            # Getter anhand seines Rückgabetyps prüfen
            if getter_btn:
                if has_getter:
                    if checkObGetterTypeRichtigIst(
                        class_id,
                        attr_name,
                        get_attr_type(attr_full),
                    ):
                        getter_btn.title = (
                            f"Getter für '{attr_name}' existiert und ist korrekt"
                        )
                        getter_btn.style.color = "black"
                        getter_btn.disabled = True

                    else:
                        getter_btn.title = (
                            f"Getter für '{attr_name}' existiert, "
                            "aber hat falschen Typ"
                        )
                        getter_btn.disabled = False

                else:
                    getter_btn.title = (
                        f"Getter für '{attr_name}' hinzufügen"
                    )
                    getter_btn.disabled = False

            # Setter anhand seiner Parameter und seines Rückgabetyps prüfen
            if setter_btn:
                if has_setter:
                    if checkObSetterParamGeändert(
                        class_id,
                        attr_name,
                        get_attr_type(attr_full),
                    ):
                        if checkObRückgabeTypHandelt(
                            class_id,
                            attr_name,
                        ) != "":
                            return

                        setter_btn.title = (
                            f"Setter für '{attr_name}' existiert und ist korrekt"
                        )
                        setter_btn.style.color = "black"
                        setter_btn.disabled = True

                    else:
                        setter_btn.title = (
                            f"Setter für '{attr_name}' existiert, "
                            "aber hat falschen Typ"
                        )
                        setter_btn.disabled = False

                else:
                    setter_btn.title = (
                        f"Setter für '{attr_name}' hinzufügen"
                    )
                    setter_btn.disabled = False


# ==========================================
# UML-Eingabefelder aktualisieren
# ==========================================

# Aktualisiert die Eingabefelder automatischer Konstruktoren
def refresh_constructor_inputs(umlClass):
    for method in umlClass["methods"]:
        if is_constructor_method(method.get("methode")):
            input_elem = document.querySelector(
                f'input[data-method-id="{method["id"]}"]'
                f'[data-field="methode"]'
            )

            if input_elem:
                input_elem.value = method["methode"]


# Aktualisiert alle Methodeneingaben nach Modelländerungen
def refresh_inputs(umlClass):
    for method in umlClass["methods"]:
        input_elem = document.querySelector(
            f'input[data-method-id="{method["id"]}"]'
            f'[data-field="methode"]'
        )

        if input_elem:
            input_elem.value = method["methode"]


# ==========================================
# UML-Diagramm im Ansichtsmodus
# ==========================================

# Zeigt Klassen, Attribute und Methoden ohne Bearbeitungsmöglichkeiten
def ansichtModus():
    umlDiagram = document.getElementById("umlDiagram")
    umlDiagram.innerHTML = ""

    # Für jede UML-Klasse eine schreibgeschützte Darstellung erstellen
    for umlClass in umlClasses:
        classElement = document.createElement("div")
        classElement.className = "uml-class"

        # Attribute mit ihrem Zugriffstyp anzeigen
        attributes_html = "".join(
            f"""
            <div class="uml-item">
                <input type="text"
                       value="{access_display(attri.get('access'))} {attri['attr']}"
                       data-class-id="{umlClass['id']}"
                       data-attr-id="{attri['id']}"
                       data-field="attr"
                       placeholder="Attributname:Datentyp"
                       readonly>
            </div>
            """
            for attri in umlClass["attributes"]
        )

        # Methoden einschließlich Konstruktor sortiert anzeigen
        methods_html = "".join(
            f"""
            <div class="uml-item">
                <input type="text"
                       value="{access_display(method.get('access'))} {method['methode']}"
                       data-class-id="{umlClass['id']}"
                       data-method-id="{method['id']}"
                       data-field="methode"
                       placeholder="Methodenname(Parameter):Rückgabetyp"
                       readonly>
            </div>
            """
            for method in get_sorted_methods(umlClass)
        )

        # Klassenname, Attributliste und Methodenliste zusammenfügen
        classElement.innerHTML = f"""
            <div class="uml-class-header">
                <input type="text"
                       value="{umlClass['name']}"
                       data-class-id="{umlClass['id']}"
                       data-field="name"
                       placeholder="Klassenname"
                       readonly
                       style="text-align: center; border: none; background-color: white;">
            </div>

            <div class="uml-class-attributes">
                <div class="attributes-list"
                     data-class-id="{umlClass['id']}">
                    {attributes_html}
                </div>
            </div>

            <div class="uml-class-methods">
                <div class="methods-list"
                     data-class-id="{umlClass['id']}">
                    {methods_html}
                </div>
            </div>
        """

        umlDiagram.appendChild(classElement)

    # Event-Registrierung und Darstellung aktualisieren
    addEventListeners()
    resizeUmlClasses()
