
from app import state
from app.state import umlClasses

from app.getter_setter import (
    extract_attr_name_from_method,
    build_getter_signature,
    build_setter_signature,
)


# ==========================================
# Konstruktoren erkennen und verwalten
# ==========================================

# Erkennt einen Konstruktor anhand der UML-Schreibweise
def is_constructor_method(value):
    return str(value).lstrip().startswith("c __init__")


# Prüft, ob ein Konstruktor ausdrücklich ohne Parameter definiert wurde
def is_explicit_empty_constructor(value):
    method_text = str(value).strip()

    if not method_text.lstrip().startswith("c __init__"):
        return False

    if "(" not in method_text or ")" not in method_text:
        return False

    inside = method_text.split("(", 1)[1].split(")", 1)[0].strip()
    return inside == ""


# Erstellt die Signatur eines automatischen Konstruktors aus den Attributen
def build_constructor_signature(umlClass):
    params = [attr["attr"] for attr in umlClass["attributes"]]
    params = [param for param in params if str(param).strip()]

    params_text = ", ".join(params)
    return f"c __init__({params_text})"


# Gibt die vorhandenen Attribute als bereinigte Parameterliste zurück
def get_attribute_param_list(umlClass):
    params = [attr["attr"] for attr in umlClass["attributes"]]

    return [
        param.strip()
        for param in params
        if str(param).strip()
    ]


# Aktualisiert automatisch erzeugte Konstruktoren nach Attributänderungen
def sync_constructor_method(umlClass):
    signature = build_constructor_signature(umlClass)

    for method in umlClass["methods"]:
        if (
            is_constructor_method(method.get("methode"))
            and method.get("auto", True)
        ):
            method["methode"] = signature
            method["access"] = ""


# Liest die Parameter eines automatischen oder manuellen Konstruktors
def get_constructor_params(umlClass, method_value, is_auto):
    if is_auto:
        params = [attr["attr"] for attr in umlClass["attributes"]]
        return [param for param in params if str(param).strip()]

    method_text = str(method_value)

    if "(" not in method_text or ")" not in method_text:
        return []

    parameters_part = (
        method_text.split("(", 1)[1]
        .split(")", 1)[0]
        .strip()
    )

    if not parameters_part:
        return []

    return [
        param.strip()
        for param in parameters_part.split(",")
    ]


# Gibt Methoden in einer Reihenfolge mit Konstruktoren am Anfang zurück
def get_sorted_methods(umlClass):
    methods = list(umlClass["methods"])

    constructors = [
        method
        for method in methods
        if is_constructor_method(method.get("methode"))
    ]

    others = [
        method
        for method in methods
        if not is_constructor_method(method.get("methode"))
    ]

    return constructors + others


# ==========================================
# UML-Klassen bearbeiten
# ==========================================

# Aktualisiert den Namen einer vorhandenen UML-Klasse
def updateClassName(classId, newName):
    for umlClass in umlClasses:
        if umlClass["id"] == classId:
            umlClass["name"] = newName
            return True

    return False


# Ändert die Sichtbarkeit eines Attributs oder einer Methode
def setAccessModifier(classId, attrId, methodId, accessType):
    for umlClass in umlClasses:
        if umlClass["id"] == classId:

            # Zugriffstyp des ausgewählten Attributs ändern
            if attrId is not None:
                for attribute in umlClass["attributes"]:
                    if attribute["id"] == attrId:
                        attribute["access"] = accessType

            # Zugriffstyp der ausgewählten Methode ändern
            if methodId is not None:
                for method in umlClass["methods"]:
                    if method["id"] == methodId:
                        method["access"] = accessType

            return


# ==========================================
# Attribute und Methoden hinzufügen
# ==========================================

# Fügt der ausgewählten Klasse ein neues, leeres Attribut hinzu
def addAttribute(classId):
    for umlClass in umlClasses:
        if umlClass["id"] == classId:
            umlClass["attributes"].append({
                "id": state.nextAttributeId,
                "attr": "",
                "access": "",
                "has_getter": False,
                "has_setter": False,
            })

            # ID erhöhen und automatischen Konstruktor aktualisieren
            state.nextAttributeId += 1
            sync_constructor_method(umlClass)

            return True

    return False


# Fügt der ausgewählten Klasse eine neue, leere Methode hinzu
def addMethod(classId):
    for umlClass in umlClasses:
        if umlClass["id"] == classId:
            umlClass["methods"].append({
                "id": state.nextMethodId,
                "methode": "",
                "access": "",
                "auto_generated": False,
            })

            state.nextMethodId += 1
            return True

    return False


# ==========================================
# Attribute und Methoden entfernen
# ==========================================

# Entfernt ein Attribut einschließlich seiner Getter- und Setter-Methoden
def removeAttribute(classId, attrId):
    for umlClass in umlClasses:
        if umlClass["id"] == classId:

            # Attributnamen für die zugehörigen Methoden ermitteln
            for attr in umlClass["attributes"]:
                if attr["id"] == attrId:
                    attr_name = attr["attr"].split(":")[0].strip()

                    umlClass["methods"] = [
                        method
                        for method in umlClass["methods"]
                        if method.get("methode", "")
                        .split("(")[0]
                        .strip()
                        not in [
                            f"get_{attr_name}",
                            f"set_{attr_name}",
                        ]
                    ]
                    break

            # Attribut aus der Klasse entfernen
            umlClass["attributes"] = [
                attr
                for attr in umlClass["attributes"]
                if attr["id"] != attrId
            ]

            sync_constructor_method(umlClass)
            return True

    return False


# Entfernt eine Methode und berücksichtigt zugehörige Getter-/Setter-Daten
def removeMethod(classId, methodId):
    for umlClass in umlClasses:
        if umlClass["id"] == classId:
            method_to_delete = None

            # Zu löschende Methode anhand ihrer ID suchen
            for method in umlClass["methods"]:
                if method["id"] == methodId:
                    method_to_delete = method
                    break

            if method_to_delete:
                method_name = (
                    method_to_delete["methode"]
                    .split("(")[0]
                    .strip()
                )

                attr_name = extract_attr_name_from_method(method_name)

                # Zugehörige Attributinformationen berücksichtigen
                if (
                    attr_name
                    and not method_to_delete.get("auto_generated", False)
                ):
                    for attr in umlClass["attributes"]:
                        attr_str = attr.get("attr", "")
                        current_attr_name = attr_str.split(":")[0].strip()

                        if current_attr_name == attr_name:
                            if method_name.startswith("get_"):
                                attr["has_getter"] = True

                            elif method_name.startswith("set_"):
                                attr["has_setter"] = True

            umlClass["methods"] = [
                method
                for method in umlClass["methods"]
                if method["id"] != methodId
            ]

            return True

    return False


# ==========================================
# Attribute aktualisieren
# ==========================================

# Aktualisiert ein Attribut und synchronisiert abhängige Methoden
def updateAttribute(classId, attrId, field, value):
    for umlClass in umlClasses:
        if umlClass["id"] != classId:
            continue

        for attribute in umlClass["attributes"]:
            if attribute["id"] != attrId:
                continue

            old_full = attribute.get("attr", "")
            old_attr_name = old_full.split(":")[0].strip()

            # Neue Attributdaten übernehmen
            attribute[field] = value

            new_full = attribute.get("attr", "")
            new_attr_name = new_full.split(":")[0].strip()

            # Getter und Setter an den geänderten Attributnamen anpassen
            if old_attr_name or new_attr_name:
                update_getter_setter_names(
                    umlClass,
                    old_attr_name,
                    new_attr_name,
                )

            sync_constructor_method(umlClass)
            return umlClass

    return None


# Passt Getter und Setter an einen geänderten Attributnamen oder Typ an
def update_getter_setter_names(umlClass, old_attr_name, new_attr_name):
    new_attr_type = ""

    # Datentyp des aktualisierten Attributs ermitteln
    for attr in umlClass["attributes"]:
        full = attr.get("attr", "")

        if ":" in full:
            name, typ = [
                part.strip()
                for part in full.split(":", 1)
            ]
        else:
            name = full.strip()
            typ = ""

        if name == new_attr_name:
            new_attr_type = typ
            break

    # Methodensignaturen vorhandener Getter und Setter aktualisieren
    for method in umlClass["methods"]:
        text = method.get("methode", "")

        if not text:
            continue

        method_name = text.split("(")[0].strip()

        if method_name.startswith("get_"):
            attr_name = method_name[4:]

            if attr_name == old_attr_name or attr_name == new_attr_name:
                method["methode"] = build_getter_signature(
                    new_attr_name,
                    new_attr_type,
                )

        elif method_name.startswith("set_"):
            attr_name = method_name[4:]

            if attr_name == old_attr_name or attr_name == new_attr_name:
                method["methode"] = build_setter_signature(
                    new_attr_name,
                    new_attr_type,
                )


# ==========================================
# Methoden aktualisieren
# ==========================================

# Aktualisiert eine Methode und verwaltet automatische Konstruktoren
def updateMethod(classId, methodId, field, value):
    for umlClass in umlClasses:
        if umlClass["id"] != classId:
            continue

        for method in umlClass["methods"]:
            if method["id"] != methodId:
                continue

            # Prüfen, ob die Methode zuvor ein Konstruktor war
            was_constructor = is_constructor_method(
                method.get("methode")
            )

            method[field] = value
            rerender = False

            if field == "methode":
                is_constructor = is_constructor_method(value)

                if is_constructor:
                    method["access"] = ""

                    # Ein ausdrücklich leerer Konstruktor bleibt manuell
                    if is_explicit_empty_constructor(value):
                        method["auto"] = False

                    else:
                        signature = build_constructor_signature(umlClass)

                        typed_params = get_constructor_params(
                            umlClass,
                            value,
                            False,
                        )

                        attr_params = get_attribute_param_list(umlClass)

                        # Automatik aktivieren, wenn Parameter zu Attributen passen
                        if (
                            value.strip() in ["c __init__", signature]
                            or typed_params == attr_params
                        ):
                            method["auto"] = True
                            sync_constructor_method(umlClass)
                        else:
                            method["auto"] = False

                    rerender = True

                # Beim Umbenennen eines Konstruktors Automatik deaktivieren
                elif was_constructor:
                    method["auto"] = False
                    rerender = True

            return {
                "method_changed": field == "methode",
                "rerender": rerender,
            }

    return None
