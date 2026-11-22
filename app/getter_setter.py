
from app import state
from app.state import umlClasses


# ==========================================
# Getter und Setter: Namen und Signaturen
# ==========================================

# Erstellt den Namen einer Getter-Methode
def generate_getter_name(attr_name):
    return f"get_{attr_name}"


# Erstellt den Namen einer Setter-Methode
def generate_setter_name(attr_name):
    return f"set_{attr_name}"


# Liest den Attributnamen aus einem Getter- oder Setter-Namen
def extract_attr_name_from_method(method_name):
    if method_name.startswith("get_"):
        return method_name[4:]

    elif method_name.startswith("set_"):
        return method_name[4:]

    return None


# Liest den Datentyp aus einer Attributangabe, z. B. "farbe:str"
def get_attr_type(attr_value):
    if ":" in attr_value:
        return attr_value.split(":")[1].strip()

    return ""


# Erstellt die Methodensignatur eines Getters
def build_getter_signature(attr_name, attr_type):
    return_type = f"{attr_type}" if attr_type else ""
    return f"{generate_getter_name(attr_name)}():{return_type}"


# Erstellt die Methodensignatur eines Setters
def build_setter_signature(attr_name, attr_type):
    param_type = f":{attr_type}" if attr_type else ""
    return f"{generate_setter_name(attr_name)}({attr_name}{param_type})"


# ==========================================
# Vorhandene Getter und Setter überprüfen
# ==========================================

# Prüft, ob für ein Attribut bereits Getter und Setter existieren
def get_existing_getter_setter(umlClass, attr_name):
    getter_name = generate_getter_name(attr_name)
    setter_name = generate_setter_name(attr_name)

    has_getter = False
    has_setter = False

    for method in umlClass["methods"]:
        method_name = method["methode"].split("(")[0].strip()

        if method_name == getter_name:
            has_getter = True

        elif method_name == setter_name:
            has_setter = True

    return {
        "has_getter": has_getter,
        "has_setter": has_setter,
        "is_getter_manual": has_getter,
        "is_setter_manual": has_setter,
    }


# Prüft, ob der Getter-Button deaktiviert sein soll
def is_getter_button_disabled(umlClass, attribute):
    attr_str = attribute.get("attr", "")

    if not attr_str or attr_str.strip() == "":
        return False

    attr_name = attr_str.split(":")[0].strip()

    if not attr_name:
        return False

    existing = get_existing_getter_setter(umlClass, attr_name)
    return existing["has_getter"]


# Prüft, ob der Setter-Button deaktiviert sein soll
def is_setter_button_disabled(umlClass, attribute):
    attr_str = attribute.get("attr", "")

    if not attr_str or attr_str.strip() == "":
        return False

    attr_name = attr_str.split(":")[0].strip()

    if not attr_name:
        return False

    existing = get_existing_getter_setter(umlClass, attr_name)
    return existing["has_setter"]


# ==========================================
# Datentypen und Methodensignaturen prüfen
# ==========================================

# Prüft, ob ein vorhandener Setter einen Rückgabetyp besitzt
def checkObRückgabeTypHandelt(classId, attr_name):
    for umlClass in umlClasses:
        if umlClass["id"] == classId:
            for method in umlClass["methods"]:
                method_text = method.get("methode", "")

                if method_text.startswith(f"set_{attr_name}("):
                    if "(" in method_text and ")" in method_text:
                        return method_text.split(")", 1)[1].strip()

    return None


# Vergleicht den Rückgabetyp des Getters mit dem Attributtyp
def checkObGetterTypeRichtigIst(classId, attr_name, attr_type):
    for umlClass in umlClasses:
        if umlClass["id"] == classId:
            for method in umlClass["methods"]:
                method_text = method.get("methode", "")

                if method_text.startswith(f"get_{attr_name}("):
                    if ":" in method_text:
                        return_type = method_text.split(":")[-1].strip()
                        return return_type == attr_type

    return False


# Überprüft Namen und Datentyp des Setter-Parameters
def checkObSetterParamGeändert(classId, attr_name, attr_type):
    for umlClass in umlClasses:
        if umlClass["id"] == classId:
            for method in umlClass["methods"]:
                method_text = method.get("methode", "")

                if method_text.startswith(f"set_{attr_name}("):
                    if "(" in method_text and ")" in method_text:
                        params_part = (
                            method_text.split("(", 1)[1]
                            .split(")", 1)[0]
                            .strip()
                        )

                        # Parameter mit oder ohne Datentyp prüfen
                        if ":" in params_part:
                            param_name = params_part.split(":")[0].strip()
                            param_type = params_part.split(":")[-1].strip()

                            return (
                                param_type == attr_type
                                and param_name == attr_name
                            )

                        return params_part.strip() == attr_name

    return False


# ==========================================
# Getter- und Setter-Methoden hinzufügen
# ==========================================

# Fügt einen Getter hinzu und verhindert doppelte Methoden
def add_getter_method(umlClass, attr_name, attr_type):
    getter_signature = build_getter_signature(attr_name, attr_type)

    # Prüfen, ob der Getter bereits in der Klasse vorhanden ist
    for method in umlClass["methods"]:
        if method["methode"].startswith(
            f"{generate_getter_name(attr_name)}("
        ):
            return

    umlClass["methods"].append({
        "id": state.nextMethodId,
        "methode": getter_signature,
        "access": "",
        "auto_generated": True,
    })

    # ID-Zähler für die nächste Methode erhöhen
    state.nextMethodId += 1


# Fügt einen Setter hinzu und verhindert doppelte Methoden
def add_setter_method(umlClass, attr_name, attr_type):
    setter_signature = build_setter_signature(attr_name, attr_type)

    # Prüfen, ob der Setter bereits in der Klasse vorhanden ist
    for method in umlClass["methods"]:
        if method["methode"].startswith(
            f"{generate_setter_name(attr_name)}("
        ):
            return

    umlClass["methods"].append({
        "id": state.nextMethodId,
        "methode": setter_signature,
        "access": "",
        "auto_generated": True,
    })

    # ID-Zähler für die nächste Methode erhöhen
    state.nextMethodId += 1
