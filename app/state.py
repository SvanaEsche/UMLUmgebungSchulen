
# ==========================================
# Gemeinsamer Zustand der UML-Anwendung
# ==========================================

# Enthält alle UML-Klassen mit ihren Attributen und Methoden.
# Beim Start wird eine leere Klasse mit automatischem Konstruktor angelegt.
umlClasses = [
    {
        "id": 1,
        "name": "",
        "attributes": [],
        "methods": [
            {
                "id": 1,
                "methode": "c __init__()",
                "access": "",
                "auto": True,
            }
        ],
    }
]


# ==========================================
# ID-Verwaltung
# ==========================================

# Nächste freie IDs für neue Attribute und Methoden.
# Nach einem JSON-Import werden die Zähler neu berechnet.
nextAttributeId = 1
nextMethodId = 2


# Gemeinsamer Bearbeitungszustand: True = UML und Aufgabe bearbeitbar.
bearbeitungAktiv = True


# ==========================================
# Python-Codefeld
# ==========================================

# Aktueller Text im Python-Codefeld.
pythonCode = ""

# True, sobald der Code von Hand geändert wurde.
# Dann überschreiben UML-Änderungen den Code nicht mehr.
codeManuellBearbeitet = False
