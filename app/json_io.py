
import json
import math

from js import document, window, navigator, localStorage
from pyodide.ffi import create_proxy

from app import state, history
from app.uml_model import sync_constructor_method


# ==========================================
# JSON-Fenster und gemeinsame Variablen
# ==========================================

# HTML-Elemente für Import und Export
jsonModalOverlay = document.getElementById("jsonModalOverlay")
jsonModalTitle = document.getElementById("jsonModalTitle")
jsonModalTextarea = document.getElementById("jsonModalTextarea")
jsonModalPrimary = document.getElementById("jsonModalPrimary")
jsonModalTertiary = document.getElementById("jsonModalTertiary")
jsonModalSecondary = document.getElementById("jsonModalSecondary")
jsonModalClose = document.getElementById("jsonModalClose")
jsonFileInput = document.getElementById("jsonFileInput")

# Hält JavaScript-Proxies und die Aktualisierungsfunktion verfügbar
json_event_proxies = []
after_import_callback = None


# ==========================================
# JSON-Daten normalisieren
# ==========================================

# Prüft importierte UML-Klassen und ergänzt fehlende Standardwerte
def normalizeImportedClasses(data):
    # Unterstützt sowohl eine Klassenliste als auch {"umlClasses": [...]}
    incoming = (
        data if isinstance(data, list)
        else data.get("umlClasses")
    )

    if not isinstance(incoming, list):
        raise ValueError(
            'Ungültiges JSON: erwartet ein Array oder '
            '{ "umlClasses": [...] }.'
        )

    normalized = []

    for index, umlClass in enumerate(incoming):
        class_id = umlClass.get("id")

        # Falls die Klassen-ID ungültig ist, eine Ersatz-ID vergeben
        if not (
            isinstance(class_id, (int, float))
            and math.isfinite(class_id)
        ):
            class_id = index + 1

        normalized.append({
            "id": class_id,
            "name": (
                umlClass.get("name")
                if isinstance(umlClass.get("name"), str)
                else ""
            ),

            # Attribute mit gültigen IDs und Standardwerten übernehmen
            "attributes": [
                {
                    "id": (
                        attr.get("id")
                        if (
                            isinstance(attr.get("id"), (int, float))
                            and math.isfinite(attr.get("id"))
                        )
                        else idx + 1
                    ),
                    "attr": (
                        attr.get("attr")
                        if isinstance(attr.get("attr"), str)
                        else ""
                    ),
                    "access": (
                        attr.get("access")
                        if isinstance(attr.get("access"), str)
                        else ""
                    ),
                    "has_getter": bool(
                        attr.get("has_getter", False)
                    ),
                    "has_setter": bool(
                        attr.get("has_setter", False)
                    ),
                }
                for idx, attr in enumerate(
                    umlClass.get("attributes") or []
                )
            ],

            # Methoden in die erwartete Datenstruktur übertragen
            "methods": [
                {
                    "id": (
                        method.get("id")
                        if (
                            isinstance(method.get("id"), (int, float))
                            and math.isfinite(method.get("id"))
                        )
                        else idx + 1
                    ),
                    "methode": (
                        method.get("methode")
                        if isinstance(method.get("methode"), str)
                        else ""
                    ),
                    "access": (
                        method.get("access")
                        if isinstance(method.get("access"), str)
                        else ""
                    ),
                    "auto_generated": bool(
                        method.get("auto_generated", False)
                    ),
                }
                for idx, method in enumerate(
                    umlClass.get("methods") or []
                )
            ],
        })

    return normalized


# Berechnet die nächsten freien Attribut- und Methoden-IDs
def updateNextIdsFromState():
    maxAttrId = 0
    maxMethodId = 0

    # Höchste vorhandene IDs im importierten Modell ermitteln
    for umlClass in state.umlClasses:
        for attr in umlClass["attributes"]:
            attr_id = attr.get("id")

            if (
                isinstance(attr_id, (int, float))
                and math.isfinite(attr_id)
            ):
                maxAttrId = max(maxAttrId, attr_id)

        for method in umlClass["methods"]:
            method_id = method.get("id")

            if (
                isinstance(method_id, (int, float))
                and math.isfinite(method_id)
            ):
                maxMethodId = max(maxMethodId, method_id)

    # Neue Elemente erhalten IDs oberhalb der bisherigen Werte
    state.nextAttributeId = maxAttrId + 1
    state.nextMethodId = maxMethodId + 1


# ==========================================
# Initialisierung und Event-Handling
# ==========================================

# Verknüpft den JSON-Import mit der Aktualisierung der UML-Oberfläche
def configure_json_io(callback):
    global after_import_callback
    after_import_callback = callback


# Registriert Klickfunktionen und speichert ihre JavaScript-Proxies
def set_json_onclick(element, handler):
    if not element:
        return

    proxy = create_proxy(handler)
    element.onclick = proxy
    json_event_proxies.append(proxy)


# ==========================================
# JSON-Dialoge öffnen und schließen
# ==========================================

# Öffnet den Exportdialog mit den aktuellen UML-Klassendaten
def openExportModal(event=None):
    jsonModalTitle.textContent = "JSON exportieren"

    jsonModalTextarea.value = json.dumps(
        {"umlClasses": state.umlClasses},
        indent=2,
    )

    jsonModalTextarea.readOnly = True
    jsonModalPrimary.textContent = "Kopieren"
    jsonModalTertiary.textContent = "Als JSON herunterladen"
    jsonModalSecondary.textContent = "Schließen"

    # Aktionen für die Exportbuttons festlegen
    set_json_onclick(jsonModalPrimary, copyJsonToClipboard)
    set_json_onclick(jsonModalTertiary, downloadJsonFromTextarea)
    set_json_onclick(jsonModalSecondary, closeJsonModal)
    set_json_onclick(jsonModalClose, closeJsonModal)

    jsonModalOverlay.classList.add("active")
    jsonModalOverlay.setAttribute("aria-hidden", "false")

    jsonModalTextarea.focus()
    jsonModalTextarea.select()


# Öffnet den Importdialog zur Eingabe oder Auswahl einer JSON-Datei
def openImportModal(event=None):
    jsonModalTitle.textContent = "JSON importieren"

    jsonModalTextarea.value = ""
    jsonModalTextarea.readOnly = False

    jsonModalPrimary.textContent = "Importieren"
    jsonModalTertiary.textContent = "Als JSON hochladen"
    jsonModalSecondary.textContent = "Schließen"

    # Aktionen für die Importbuttons festlegen
    set_json_onclick(jsonModalPrimary, importJsonState)
    set_json_onclick(jsonModalTertiary, triggerJsonFilePicker)
    set_json_onclick(jsonModalSecondary, closeJsonModal)
    set_json_onclick(jsonModalClose, closeJsonModal)

    jsonModalOverlay.classList.add("active")
    jsonModalOverlay.setAttribute("aria-hidden", "false")

    jsonModalTextarea.focus()


# Schließt den geöffneten JSON-Dialog
def closeJsonModal(event=None):
    jsonModalOverlay.classList.remove("active")
    jsonModalOverlay.setAttribute("aria-hidden", "true")


# ==========================================
# JSON kopieren und herunterladen
# ==========================================

# Kopiert die JSON-Daten in die Zwischenablage
def copyJsonToClipboard(event=None):
    text = jsonModalTextarea.value

    if not text:
        return

    # Moderne Clipboard-API verwenden, falls verfügbar
    if navigator.clipboard and navigator.clipboard.writeText:
        promise = navigator.clipboard.writeText(text)

        def on_copy_success(e=None):
            closeJsonModal()

        # Bei einem Fehler die ältere Kopiermethode verwenden
        def on_copy_error(e=None):
            jsonModalTextarea.select()
            document.execCommand("copy")
            closeJsonModal()

        success_proxy = create_proxy(on_copy_success)
        error_proxy = create_proxy(on_copy_error)

        json_event_proxies.append(success_proxy)
        json_event_proxies.append(error_proxy)

        promise.then(success_proxy).catch(error_proxy)

    else:
        jsonModalTextarea.select()
        document.execCommand("copy")
        closeJsonModal()


# Übergibt den Text aus dem Exportdialog an den Dateidownload
def downloadJsonFromTextarea(event=None):
    text = jsonModalTextarea.value.strip()

    if not text:
        return

    downloadJsonFile(text)


# Erstellt eine JSON-Datei und startet den Download im Browser
def downloadJsonFile(text):
    filename = "uml-classes.json"

    blob = window.Blob.new(
        [text],
        {"type": "application/json"},
    )

    url = window.URL.createObjectURL(blob)

    # Temporären Downloadlink erzeugen und automatisch anklicken
    link = document.createElement("a")
    link.href = url
    link.download = filename

    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)

    # Temporäre Browserressource wieder freigeben
    window.URL.revokeObjectURL(url)


# ==========================================
# JSON-Dateien auswählen und importieren
# ==========================================

# Öffnet die Dateiauswahl für eine lokale JSON-Datei
def triggerJsonFilePicker(event=None):
    if jsonFileInput:
        jsonFileInput.value = ""
        jsonFileInput.click()


# Liest die ausgewählte JSON-Datei mit dem Browser-FileReader
def handleJsonFileInput(event=None):
    files = jsonFileInput.files

    if not files or files.length == 0:
        return

    file = files.item(0)
    reader = window.FileReader.new()

    # Nach erfolgreichem Lesen den JSON-Import starten
    def on_load(e=None):
        jsonModalTextarea.value = reader.result
        jsonModalTextarea.focus()
        importJsonState()

    def on_error(e=None):
        window.alert("Datei konnte nicht gelesen werden.")

    load_proxy = create_proxy(on_load)
    error_proxy = create_proxy(on_error)

    json_event_proxies.append(load_proxy)
    json_event_proxies.append(error_proxy)

    reader.addEventListener("load", load_proxy)
    reader.addEventListener("error", error_proxy)
    reader.readAsText(file)


# Übernimmt importierte JSON-Daten in das gemeinsame UML-Modell
def importJsonState(event=None):
    raw = jsonModalTextarea.value.strip()

    if not raw:
        window.alert("Bitte JSON-Daten einfügen.")
        return

    try:
        data = json.loads(raw)

        # Bestehende Liste aktualisieren, damit alle Module dieselben Daten nutzen
       



               # Importdaten zuerst überprüfen und vorbereiten.
        importierte_klassen = normalizeImportedClasses(data)

        # Vorhandenes Modell vor dem Import sichern.
        vorher = history.zustand_merken()

        # Neues Modell übernehmen.
        state.umlClasses[:] = importierte_klassen

        # Konstruktoren synchronisieren und ID-Zähler aktualisieren
        for umlClass in state.umlClasses:
            sync_constructor_method(umlClass)

        updateNextIdsFromState()

        # Den Import als rückgängig machbare Änderung speichern.
        history.aenderung_speichern(vorher)

        # UML-Diagramm und Python-Code über den Callback aktualisieren
        if after_import_callback is not None:
            after_import_callback()

        localStorage.removeItem("umlPosition")
        closeJsonModal()

    except Exception:
        window.alert("Ungültiges JSON-Format.")
