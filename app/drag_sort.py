
from js import document

from app.state import umlClasses
from app.uml_model import is_constructor_method

from app import history
# ==========================================
# Drag & Drop für Attribute und Methoden
# ==========================================

# Speichert das aktuell gezogene Element und seine Herkunft
current_sort_drag = {
    "kind": None,
    "class_id": None,
    "item_id": None,
}

# Funktion zur Aktualisierung der Webseite nach einer Sortierung
after_sort_callback = None


# ==========================================
# Initialisierung und Hilfsfunktionen
# ==========================================

# Registriert die Funktion zur Aktualisierung des UML-Diagramms
def configure_drag_sort(callback):
    global after_sort_callback
    after_sort_callback = callback


# Wandelt einen Wert in eine Zahl um oder gibt None zurück
def _safe_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


# Entfernt alle visuellen Markierungen für mögliche Ablagepositionen
def clear_sort_drop_markers():
    for item in document.querySelectorAll(
        ".sortable-item.drop-before, .sortable-item.drop-after"
    ):
        item.classList.remove("drop-before")
        item.classList.remove("drop-after")

    for sortable_list in document.querySelectorAll(
        ".sortable-list.drop-at-end"
    ):
        sortable_list.classList.remove("drop-at-end")


# Setzt die Informationen zum aktuellen Drag-Vorgang zurück
def reset_sort_drag_state():
    current_sort_drag["kind"] = None
    current_sort_drag["class_id"] = None
    current_sort_drag["item_id"] = None


# Prüft, ob das gezogene Element zur richtigen Klasse und Liste gehört
def is_matching_sort_drag(kind, class_id):
    return (
        current_sort_drag["kind"] == kind
        and current_sort_drag["class_id"] == class_id
        and current_sort_drag["item_id"] is not None
    )


# Unterscheidet zwischen Attributliste und Methodenliste
def get_sort_kind_from_list_element(sort_list_elem):
    if sort_list_elem.classList.contains("attributes-list"):
        return "attr"

    if sort_list_elem.classList.contains("methods-list"):
        return "method"

    return None


# Sucht das nächste sortierbare HTML-Element
def get_closest_sortable_item(target):
    if target and hasattr(target, "closest"):
        return target.closest(".sortable-item")

    return None


# ==========================================
# Reihenfolge der UML-Elemente ändern
# ==========================================

# Verschiebt ein Attribut oder eine Methode innerhalb ihrer Klasse
def reorder_class_items(
    classId,
    item_kind,
    source_item_id,
    target_item_id=None,
    place_before=True,
):
    for umlClass in umlClasses:
        if umlClass["id"] != classId:
            continue

        items = (
            umlClass["attributes"]
            if item_kind == "attr"
            else umlClass["methods"]
        )

        original_order = [item.get("id") for item in items]

        # Position des gezogenen Elements ermitteln
        source_index = None

        for index, item in enumerate(items):
            if item.get("id") == source_item_id:
                source_index = index
                break

        if source_index is None:
            return False

        if (
            target_item_id is not None
            and source_item_id == target_item_id
        ):
            return False

        source_item = items.pop(source_index)

        # Neue Einfügeposition innerhalb der Liste bestimmen
        if target_item_id is None:
            insert_index = len(items)
        else:
            target_index = None

            for index, item in enumerate(items):
                if item.get("id") == target_item_id:
                    target_index = index
                    break

            if target_index is None:
                items.insert(source_index, source_item)
                return False

            insert_index = (
                target_index
                if place_before
                else target_index + 1
            )

        # Konstruktoren dürfen nicht hinter normalen Methoden stehen
        if item_kind == "method":
            first_non_constructor = 0

            while (
                first_non_constructor < len(items)
                and is_constructor_method(
                    items[first_non_constructor].get("methode")
                )
            ):
                first_non_constructor += 1

            insert_index = max(
                insert_index,
                first_non_constructor
            )

        insert_index = max(0, min(insert_index, len(items)))
        items.insert(insert_index, source_item)

        # Methoden nach der Verschiebung korrekt anordnen
        if item_kind == "method":
            constructors = [
                method for method in items
                if is_constructor_method(method.get("methode"))
            ]

            others = [
                method for method in items
                if not is_constructor_method(method.get("methode"))
            ]

            umlClass["methods"] = constructors + others
            new_order = [
                item.get("id")
                for item in umlClass["methods"]
            ]
        else:
            new_order = [item.get("id") for item in items]

        return original_order != new_order

    return False


# ==========================================
# Drag & Drop: Benutzeraktionen
# ==========================================

# Beginnt den Drag-Vorgang und speichert das gezogene Element
def handle_sort_drag_start(event):
    target = (
        event.currentTarget
        if event.currentTarget
        else event.target
    )

    if not target:
        return

    kind = target.getAttribute("data-sort-kind")
    class_id = _safe_int(target.getAttribute("data-class-id"))
    item_id = _safe_int(target.getAttribute("data-item-id"))

    if (
        kind not in ["attr", "method"]
        or class_id is None
        or item_id is None
    ):
        return

    current_sort_drag["kind"] = kind
    current_sort_drag["class_id"] = class_id
    current_sort_drag["item_id"] = item_id

    target.classList.add("sorting-drag")

    if event.dataTransfer:
        event.dataTransfer.effectAllowed = "move"
        event.dataTransfer.setData(
            "text/plain",
            f"{kind}:{class_id}:{item_id}"
        )


# Beendet den Drag-Vorgang und entfernt alle Markierungen
def handle_sort_drag_end(event):
    target = (
        event.currentTarget
        if event.currentTarget
        else event.target
    )

    if target and target.classList:
        target.classList.remove("sorting-drag")

    clear_sort_drop_markers()
    reset_sort_drag_state()


# Markiert beim Ziehen die mögliche neue Position eines Elements
def handle_sort_list_dragover(event):
    sort_list_elem = event.currentTarget

    if not sort_list_elem:
        return

    kind = get_sort_kind_from_list_element(sort_list_elem)
    class_id = _safe_int(
        sort_list_elem.getAttribute("data-class-id")
    )

    if (
        not kind
        or class_id is None
        or not is_matching_sort_drag(kind, class_id)
    ):
        return

    event.preventDefault()

    if event.dataTransfer:
        event.dataTransfer.dropEffect = "move"

    clear_sort_drop_markers()
    target_item = get_closest_sortable_item(event.target)

    if (
        target_item
        and target_item.getAttribute("data-sort-kind") == kind
        and _safe_int(
            target_item.getAttribute("data-class-id")
        ) == class_id
    ):
        rect = target_item.getBoundingClientRect()
        place_before = (
            event.clientY < rect.top + rect.height / 2
        )

        target_item.classList.add(
            "drop-before" if place_before else "drop-after"
        )
    else:
        sort_list_elem.classList.add("drop-at-end")


# Übernimmt die neue Reihenfolge beim Loslassen der Maustaste
def handle_sort_list_drop(event):
    sort_list_elem = event.currentTarget

    if not sort_list_elem:
        return

    kind = get_sort_kind_from_list_element(sort_list_elem)
    class_id = _safe_int(
        sort_list_elem.getAttribute("data-class-id")
    )

    if (
        not kind
        or class_id is None
        or not is_matching_sort_drag(kind, class_id)
    ):
        return

    event.preventDefault()

    source_item_id = current_sort_drag["item_id"]
    vorher = history.zustand_merken()
    target_item = get_closest_sortable_item(event.target)
    moved = False

    # Prüfen, ob das Element vor oder hinter einem anderen liegt
    if (
        target_item
        and target_item.getAttribute("data-sort-kind") == kind
        and _safe_int(
            target_item.getAttribute("data-class-id")
        ) == class_id
    ):
        target_item_id = _safe_int(
            target_item.getAttribute("data-item-id")
        )

        rect = target_item.getBoundingClientRect()
        place_before = (
            event.clientY < rect.top + rect.height / 2
        )

        moved = reorder_class_items(
            class_id,
            kind,
            source_item_id,
            target_item_id,
            place_before
        )
    else:
        # Wird kein Zielelement getroffen, ans Listenende verschieben
        moved = reorder_class_items(
            class_id,
            kind,
            source_item_id,
            None,
            False
        )

    clear_sort_drop_markers()
    reset_sort_drag_state()
    # Neue Reihenfolge merken und Anzeige aktualisieren.
    if moved:
        history.aenderung_speichern(vorher)

        if after_sort_callback is not None:
            after_sort_callback()
