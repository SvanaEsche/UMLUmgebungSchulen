
from js import document

from app.state import umlClasses
from app.uml_model import (
    get_constructor_params,
    get_sorted_methods,
    is_constructor_method,
)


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
# Python-Code aus UML-Modellen erzeugen
# ==========================================

# Erstellt die HTML-Darstellung des generierten Python-Codes
def generateCode():
    codeContainer = document.getElementById("codeContainer")
    code = ""

    # Alle UML-Klassen durchlaufen und ihre Python-Klassen erzeugen
    for umlClass in umlClasses:
        code += (
            f'<div class="code-line">'
            f'<span class="code-keyword">class</span> '
            f'<span class="code-class">{umlClass["name"]}</span>:'
            '</div>'
        )

        # Konstruktor in der Methodenliste suchen
        constructor_method = None

        for method in umlClass["methods"]:
            if is_constructor_method(method.get("methode")):
                constructor_method = method
                break

        # Konstruktor einschließlich Parameter und Attributzuweisungen erzeugen
        if constructor_method:
            code += (
                '<div class="code-line">'
                '&nbsp;&nbsp;&nbsp;&nbsp;'
                '<span class="code-keyword">def</span> '
                '<span class="code-function">__init__</span>('
                '<span class="code-keyword">self</span>'
            )

            params_text = ""

            if (
                "(" in constructor_method["methode"]
                and ")" in constructor_method["methode"]
            ):
                params_text = (
                    constructor_method["methode"]
                    .split("(", 1)[1]
                    .split(")", 1)[0]
                    .strip()
                )

            if params_text:
                parameters = params_text.split(",")

                for param in parameters:
                    code += f", {param.strip()}"

            code += "):</div>"

            # Automatische oder manuell definierte Konstruktorparameter lesen
            param_list = get_constructor_params(
                umlClass,
                constructor_method["methode"],
                constructor_method.get("auto", True),
            )

            # Konstruktorparameter den passenden Klassenattributen zuordnen
            for param in param_list:
                paramName = param.split(":")[0].strip()
                paramAccess = ""

                for attr in umlClass["attributes"]:
                    parts = [
                        part.strip()
                        for part in attr["attr"].split(":")
                    ]

                    current_attr_name = parts[0] if parts else ""
                    current_attr_type = parts[1] if len(parts) > 1 else ""

                    if current_attr_name == paramName:
                        access = attr.get("access", "")

                        # UML-Zugriffstypen in Python-Präfixe übersetzen
                        if access == "-":
                            paramAccess = "__"
                        elif access == "#":
                            paramAccess = "_"

                        break

                code += (
                    '<div class="code-line">'
                    '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;'
                    '<span class="code-keyword">self</span>.'
                    f'<span class="code-attribute">'
                    f'{paramAccess}{paramName}: '
                    f'{current_attr_type} = {paramName}'
                    '</span></div>'
                )

            # Falls keine Parameter existieren, Standardwerte verwenden
            if not param_list:
                for attr in umlClass["attributes"]:
                    parts = [
                        part.strip()
                        for part in attr["attr"].split(":")
                    ]

                    current_attr_name = parts[0] if parts else ""
                    current_attr_type = parts[1] if len(parts) > 1 else ""

                    access = attr.get("access", "")

                    if access == "-":
                        paramAccess = "__"
                    elif access == "#":
                        paramAccess = "_"

                    code += (
                        '<div class="code-line">'
                        '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;'
                        '<span class="code-keyword">self</span>.'
                        f'<span class="code-attribute">'
                        f'{paramAccess}{current_attr_name}: '
                        f'{current_attr_type} = '
                        f'{getValueForType(current_attr_type)}'
                        '</span></div>'
                    )

            code += '<div class="code-line"></div>'

        # Übrige Methoden erzeugen; Konstruktoren werden übersprungen
        for method in get_sorted_methods(umlClass):
            if not str(method["methode"]).strip():
                continue

            if is_constructor_method(method.get("methode")):
                continue

            methodename = method["methode"].split("(")[0].strip()
            methodAccess = method.get("access", "")

            # Zugriffsschutz für den Methodennamen berücksichtigen
            if methodAccess == "-":
                vorParam = "__"
            elif methodAccess == "#":
                vorParam = "_"
            else:
                vorParam = ""

            code += (
                '<div class="code-line">'
                '&nbsp;&nbsp;&nbsp;&nbsp;'
                '<span class="code-keyword">def</span> '
                f'<span class="code-function">'
                f'{vorParam}{methodename}</span>('
                '<span class="code-keyword">self</span>'
            )

            # Methodenparameter mit optionalen Datentypen übernehmen
            if "(" in method["methode"] and ")" in method["methode"]:
                params_text = (
                    method["methode"]
                    .split("(", 1)[1]
                    .split(")", 1)[0]
                    .strip()
                )

                if params_text:
                    code += ", "
                    parameters = params_text.split(",")

                    for i, param in enumerate(parameters):
                        param = param.strip()

                        if ":" in param:
                            try:
                                vorParam = ""
                                paramName, paramTyp = [
                                    p.strip()
                                    for p in param.split(":", 1)
                                ]

                                if i > 0:
                                    code += ", "

                                code += f"{paramName}:{paramTyp}"

                            except Exception:
                                if i > 0:
                                    code += ", "

                                code += param
                        else:
                            if i > 0:
                                code += ", "

                            code += param

            code += ")"
            methodeInhalt = False

            # Optionalen Rückgabetyp der Methode berücksichtigen
            for methode in umlClass["methods"]:
                if methode["id"] == method["id"]:
                    if (
                        "):" in methode["methode"]
                        and methode["methode"].split("):")[-1].strip()
                    ):
                        return_type = (
                            methode["methode"].split("):")[-1].strip()
                        )

                        code += (
                            '&nbsp; -> '
                            f'<span class="code-type">'
                            f'{return_type}:</span></div>'
                        )

                        methodeInhalt = True

                    break

            if not methodeInhalt:
                code += ":"

            # Parameter für mögliche Setter-Zuweisungen vorbereiten
            parametersPart = []

            if "(" in method["methode"] and ")" in method["methode"]:
                params_text = (
                    method["methode"]
                    .split("(", 1)[1]
                    .split(")", 1)[0]
                    .strip()
                )

                if params_text:
                    parametersPart = [
                        p.strip()
                        for p in params_text.split(",")
                    ]

            # Getter gibt den Wert des zugehörigen Attributs zurück
            if methodename.startswith("get_"):
                attr_name = methodename[4:]

                for attr in umlClass["attributes"]:
                    parts = [
                        part.strip()
                        for part in attr["attr"].split(":")
                    ]

                    current_attr_name = parts[0] if parts else ""

                    if current_attr_name == attr_name:
                        paramAccess = attr.get("access", "")
                        break

                if paramAccess == "-":
                    vorParam = "__"
                elif paramAccess == "#":
                    vorParam = "_"
                else:
                    vorParam = ""

                code += (
                    '<div class="code-line">'
                    '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;'
                    '<span class="code-keyword">return</span> '
                    '<span class="code-keyword">self</span>.'
                    f'<span class="code-attribute">'
                    f'{vorParam}{attr_name}</span></div>'
                )

            # Setter weist dem zugehörigen Attribut einen neuen Wert zu
            elif methodename.startswith("set_"):
                attr_name = methodename[4:]

                if parametersPart:
                    param_name = parametersPart[0].split(":")[0].strip()

                else:
                    # Fehlt ein Parameter, wird der Standardwert des Attributtyps verwendet
                    for attr in umlClass["attributes"]:
                        parts = [
                            part.strip()
                            for part in attr["attr"].split(":")
                        ]

                        current_attr_name = parts[0] if parts else ""

                        if current_attr_name == attr_name:
                            attrType = parts[1] if len(parts) > 1 else ""
                            param_name = getValueForType(attrType)
                            break

                    if "param_name" not in locals():
                        code += (
                            '<div class="code-line">'
                            '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;'
                            '<span class="code-warning">'
                            '!! keine Attribute / Parameter'
                            '</span></div>'
                        )

                        code += '<div class="code-line"></div>'
                        continue

                for attr in umlClass["attributes"]:
                    parts = [
                        part.strip()
                        for part in attr["attr"].split(":")
                    ]

                    current_attr_name = parts[0] if parts else ""

                    if current_attr_name == attr_name:
                        paramAccess = attr.get("access", "")
                        break

                if paramAccess == "-":
                    vorParam = "__"
                elif paramAccess == "#":
                    vorParam = "_"
                else:
                    vorParam = ""

                code += (
                    '<div class="code-line">'
                    '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;'
                    '<span class="code-keyword">self</span>.'
                    f'<span class="code-attribute">'
                    f'{vorParam}{attr_name} = {param_name}'
                    '</span></div>'
                )

            # Normale Methoden erhalten einen Standard-Rückgabewert oder pass
            else:
                methodeType = ""

                if (
                    "):" in method["methode"]
                    and method["methode"].split("):")[-1].strip()
                ):
                    methodeType = (
                        method["methode"].split("):")[-1].strip()
                    )

                if methodeType:
                    code += (
                        '<div class="code-line">'
                        '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;'
                        '<span class="code-keyword">return</span> '
                        f'<span> {getValueForType(methodeType)} </span>'
                        '</div>'
                    )
                else:
                    code += (
                        '<div class="code-line">'
                        '&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;'
                        '<span class="code-keyword">pass</span></div>'
                    )

            code += '<div class="code-line"></div>'

    # Fertige Codeansicht im HTML-Element anzeigen
    codeContainer.innerHTML = code
