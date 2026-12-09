"""
Erzeugt Python-Quelltext aus dem UML-Modell.

build_python_source() liefert reinen Text (ohne HTML) und benötigt keinen
Browser. generateCode() gibt diesen Text an den Codeeditor weiter, der ihn
anzeigt – außer der Code wurde von Hand geändert (siehe app/code_editor.py).
"""

from app.state import umlClasses
from app.uml_model import (
    get_constructor_params,
    get_sorted_methods,
    is_constructor_method,
)


# Einrückung für Methoden und Methodeninhalte
EINRUECKUNG_METHODE = " " * 4
EINRUECKUNG_INHALT = " " * 8

# Kennzeichnet Warnzeilen; der Editor hebt sie rot hervor.
WARNUNG_PREFIX = "# !!"


# ==========================================
# Standardwerte für Python-Datentypen
# ==========================================

# Liefert einen passenden Standardwert für einen Datentyp
def getValueForType(type_value):
    typeMapping = {
        "String": '""',
        "str": '""',
        "Integer": "0",
        "int": "0",
        "Float": "0.0",
        "float": "0.0",
        "Boolean": "True",
        "bool": "True",
        "List": "[]",
        "list": "[]",
        "Dict": "{}",
        "dict": "{}",
        "Tuple": "()",
        "tuple": "()",
    }

    return typeMapping.get(type_value, "None")


# ==========================================
# Hilfsfunktionen
# ==========================================

# Übersetzt einen UML-Zugriffstyp in das Python-Präfix
def access_prefix(access):
    if access == "-":
        return "__"
    if access == "#":
        return "_"
    return ""


# Zerlegt "name:typ" in Name und Typ
def split_attr(attr_text):
    parts = [part.strip() for part in str(attr_text).split(":")]
    name = parts[0] if parts else ""
    attr_type = parts[1] if len(parts) > 1 else ""
    return name, attr_type


# Sucht ein Attribut der Klasse anhand seines Namens
def find_attribute(umlClass, attr_name):
    for attr in umlClass["attributes"]:
        name, _ = split_attr(attr["attr"])
        if name == attr_name:
            return attr
    return None


# Liest den Text zwischen den Klammern einer Methodensignatur
def params_text_of(method_text):
    if "(" in method_text and ")" in method_text:
        return method_text.split("(", 1)[1].split(")", 1)[0].strip()
    return ""


# Liest den optionalen Rückgabetyp hinter "):"
def return_type_of(method_text):
    if "):" in method_text:
        return method_text.split("):")[-1].strip()
    return ""


# Erzeugt die Zuweisungszeile "self.name: typ = wert"
def attribute_line(prefix, name, attr_type, value):
    if attr_type:
        return f"{EINRUECKUNG_INHALT}self.{prefix}{name}: {attr_type} = {value}"
    return f"{EINRUECKUNG_INHALT}self.{prefix}{name} = {value}"


# ==========================================
# Konstruktor und Methoden erzeugen
# ==========================================

# Erzeugt die Zeilen des Konstruktors einer Klasse
def constructor_lines(umlClass, constructor_method):
    method_text = constructor_method["methode"]
    params_text = params_text_of(method_text)

    header = f"{EINRUECKUNG_METHODE}def __init__(self"
    if params_text:
        for param in params_text.split(","):
            header += f", {param.strip()}"
    header += "):"

    lines = [header]

    param_list = get_constructor_params(
        umlClass,
        method_text,
        constructor_method.get("auto", True),
    )

    # Konstruktorparameter den passenden Klassenattributen zuordnen
    for param in param_list:
        param_name = param.split(":")[0].strip()
        attr = find_attribute(umlClass, param_name)

        if attr is not None:
            _, attr_type = split_attr(attr["attr"])
            prefix = access_prefix(attr.get("access", ""))
        else:
            attr_type = ""
            prefix = ""

        lines.append(attribute_line(prefix, param_name, attr_type, param_name))

    # Ohne Parameter erhalten alle Attribute ihren Standardwert
    if not param_list:
        for attr in umlClass["attributes"]:
            name, attr_type = split_attr(attr["attr"])
            if not name:
                continue
            prefix = access_prefix(attr.get("access", ""))
            lines.append(
                attribute_line(prefix, name, attr_type, getValueForType(attr_type))
            )

    # Ein Konstruktor ohne Inhalt wäre kein gültiges Python
    if len(lines) == 1:
        lines.append(f"{EINRUECKUNG_INHALT}pass")

    lines.append("")
    return lines


# Erzeugt die Zeilen einer normalen Methode, eines Getters oder Setters
def method_lines(umlClass, method):
    method_text = method["methode"]
    method_name = method_text.split("(")[0].strip()
    prefix = access_prefix(method.get("access", ""))

    params_text = params_text_of(method_text)
    parameters = [p.strip() for p in params_text.split(",")] if params_text else []

    # Parameter "name : typ" einheitlich als "name:typ" schreiben
    formatted = []
    for param in parameters:
        if ":" in param:
            name, typ = [p.strip() for p in param.split(":", 1)]
            formatted.append(f"{name}:{typ}")
        else:
            formatted.append(param)

    header = f"{EINRUECKUNG_METHODE}def {prefix}{method_name}(self"
    if formatted:
        header += ", " + ", ".join(formatted)
    header += ")"

    return_type = return_type_of(method_text)
    header += f" -> {return_type}:" if return_type else ":"

    lines = [header]

    # Getter gibt den Wert des zugehörigen Attributs zurück
    if method_name.startswith("get_"):
        attr_name = method_name[4:]
        attr = find_attribute(umlClass, attr_name)
        attr_prefix = access_prefix(attr.get("access", "")) if attr else ""
        lines.append(f"{EINRUECKUNG_INHALT}return self.{attr_prefix}{attr_name}")

    # Setter weist dem zugehörigen Attribut einen neuen Wert zu
    elif method_name.startswith("set_"):
        attr_name = method_name[4:]
        attr = find_attribute(umlClass, attr_name)

        if formatted:
            value = formatted[0].split(":")[0].strip()
        elif attr is not None:
            _, attr_type = split_attr(attr["attr"])
            value = getValueForType(attr_type)
        else:
            value = None

        if value is None:
            lines.append(f"{EINRUECKUNG_INHALT}{WARNUNG_PREFIX} keine Attribute / Parameter")
            lines.append(f"{EINRUECKUNG_INHALT}pass")
        else:
            attr_prefix = access_prefix(attr.get("access", "")) if attr else ""
            lines.append(f"{EINRUECKUNG_INHALT}self.{attr_prefix}{attr_name} = {value}")

    # Normale Methoden erhalten einen Standard-Rückgabewert oder pass
    elif return_type:
        lines.append(f"{EINRUECKUNG_INHALT}return {getValueForType(return_type)}")
    else:
        lines.append(f"{EINRUECKUNG_INHALT}pass")

    lines.append("")
    return lines


# ==========================================
# Python-Code aus UML-Modellen erzeugen
# ==========================================

# Erzeugt den vollständigen Python-Quelltext als reinen Text
def build_python_source(classes=None):
    if classes is None:
        classes = umlClasses

    lines = []

    for umlClass in classes:
        lines.append(f"class {umlClass['name']}:")
        body_start = len(lines)

        # Konstruktor zuerst, danach alle übrigen Methoden
        for method in umlClass["methods"]:
            if is_constructor_method(method.get("methode")):
                lines.extend(constructor_lines(umlClass, method))
                break

        for method in get_sorted_methods(umlClass):
            if not str(method["methode"]).strip():
                continue
            if is_constructor_method(method.get("methode")):
                continue
            lines.extend(method_lines(umlClass, method))

        # Eine leere Klasse braucht mindestens "pass"
        if len(lines) == body_start:
            lines.append(f"{EINRUECKUNG_METHODE}pass")
            lines.append("")

    return "\n".join(lines)


# Aktualisiert den Codebereich nach einer Änderung im UML-Diagramm
def generateCode():
    # Später Import, damit dieses Modul ohne Browser testbar bleibt.
    from app.code_editor import zeige_generierten_code

    zeige_generierten_code(build_python_source())
