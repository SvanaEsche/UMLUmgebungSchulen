
# UML-Klassenmodellierung mit PyScript

Browserbasierte Lernanwendung zur UML-Klassenmodellierung und automatischen Generierung von Python-Code.

Das Projekt unterstützt Schülerinnen und Schüler dabei, Klassen, Attribute, Methoden, Konstruktoren sowie Getter und Setter zu modellieren und den entsprechenden Python-Code nachzuvollziehen.

Die Anwendung wird mit HTML, CSS, JavaScript, Python und PyScript/Pyodide entwickelt.

## 1. Projektziel

Ziel ist eine interaktive Lernumgebung, in der objektorientierte Programmierung anhand von UML-Klassendiagrammen erlernt und praktisch angewendet werden kann.

Die bisherige Anwendung ermöglicht die Bearbeitung von UML-Klassen und erzeugt daraus Python-Code.

Mit der geplanten Version V22 soll die Anwendung um folgende Funktionen erweitert werden:

- Aufgabenstellungen erstellen und bearbeiten
- Mehrere UML-Klassen verwalten
- Attribute und Methoden mit Datentypen definieren
- Getter und Setter automatisch erzeugen
- Python-Methoden mit eigener Implementierung bearbeiten
- Objekte aus UML-Klassen erstellen
- Objektwerte und Referenzen verwalten
- Klassen- und Objektkarten frei verschieben und skalieren
- Verbindungslinien zwischen Klassen und ihren Objekten darstellen
- Python-Code generieren und manuell bearbeiten
- Python-Code tatsächlich im Browser ausführen
- Programmausgaben und Fehlermeldungen in einer Konsole anzeigen
- Aufgaben vollständig als JSON importieren und exportieren

**Wichtig:** Nicht alle genannten Funktionen sind bereits im Python-Projekt implementiert. V22 liegt zunächst als eigenständiger HTML-/JavaScript-Prototyp vor.

---

## 2. Aktueller Entwicklungsstand

### 2.1 Bestehende UML-Anwendung

Die ursprüngliche Anwendung wurde in mehrere Python-Module aufgeteilt.

Bereits vorhanden sind:

- UML-Klassennamen bearbeiten
- Attribute hinzufügen, ändern und löschen
- Methoden hinzufügen, ändern und löschen
- Zugriffsmodifikatoren `+`, `-` und `#`
- Automatische Konstruktorverwaltung
- Getter und Setter
- Generierung von Python-Code
- Bearbeitungsmodus und Ansichtsmodus
- Drag & Drop zum Sortieren von Attributen und Methoden
- Verschieben des gesamten UML-Diagramms
- JSON-Import und -Export für das bisherige UML-Modell

Die Python-Dateien wurden strukturiert und kommentiert.

Eine Syntaxprüfung mit `compileall` wurde erfolgreich durchgeführt.

**Noch offen:** Ein vollständiger Funktionstest aller Module im Browser.

### 2.2 V22-Prototyp

Der V22-Prototyp ist eine eigenständige HTML-Datei mit eingebettetem CSS und JavaScript.

Er zeigt das geplante Design und ermöglicht die Demonstration verschiedener neuer Funktionen.

Der Prototyp enthält unter anderem:

- Aufgabenbereich
- Klassenverwaltung
- UML-Karten
- Objektkarten
- Frei verschiebbare und skalierbare Karten
- Farbige Zugehörigkeitslinien
- Python-Codeeditor mit Zeilennummern
- Konsolenbereich
- Dialoge für Objekte und Methoden
- Umfangreichen JSON-Import und -Export

**Einschränkung:** Die Python-Ausführung wird im V22-Prototyp lediglich simuliert. Eigene Python-Methoden werden dort noch nicht tatsächlich ausgeführt.

Die Integration des Prototyps in das bestehende PyScript-Projekt ist eine offene Entwicklungsaufgabe.

### 2.3 Neue Python-Dateien

Für die V22-Entwicklung wurden bereits fünf zusätzliche Python-Dateien im Ordner `app/` angelegt:

- `assignments.py`
- `objects.py`
- `method_execution.py`
- `code_editor.py`
- `code_runner.py`

Diese Dateien sind zunächst als Platzhalter vorgesehen.

Ihre Funktionen müssen im Rahmen der V22-Entwicklung implementiert und anschließend mit der bestehenden Anwendung verbunden werden.

---

## 3. Projektstruktur

```text
UMLUmgebungSchulen/
│
├── index.html
├── styles.css
├── drag.js
├── main.py
├── pyscript.json
├── README.md
├── .gitignore
│
├── button/
│   └── SVG-Symbole der Benutzeroberfläche
│
└── app/
    ├── __init__.py
    ├── state.py
    ├── getter_setter.py
    ├── uml_model.py
    ├── uml_view.py
    ├── code_generator.py
    ├── json_io.py
    ├── drag_sort.py
    ├── ui_events.py
    │
    ├── assignments.py
    ├── objects.py
    ├── method_execution.py
    ├── code_editor.py
    └── code_runner.py
```

Die fünf zuletzt aufgeführten Dateien wurden für V22 neu erstellt.

Der eigenständige V22-HTML-Prototyp kann optional als `v22_preview.html` im Projektordner abgelegt werden. Er ist nicht Bestandteil der bisherigen `index.html`.

---

## 4. Beschreibung der bestehenden Projektdateien

### 4.1 index.html

Enthält die HTML-Struktur der bisherigen Anwendung.

Aufgaben:

- Kopfbereich und Steuerungsbuttons darstellen
- UML-Diagrammbereich bereitstellen
- Python-Codebereich bereitstellen
- JSON-Dialog und Dateiauswahl bereitstellen
- CSS, JavaScript und PyScript einbinden

Die eigentlichen UML-Klassen werden dynamisch durch Python erzeugt.

### 4.2 styles.css

Enthält das Design der bisherigen Anwendung.

Aufgaben:

- Farben, Schriftarten und Abstände definieren
- UML-Klassen gestalten
- Eingabefelder und Buttons darstellen
- Drag-&-Drop-Markierungen gestalten
- Python-Code mit Syntaxfarben darstellen
- JSON-Dialog gestalten
- Responsive Darstellung unterstützen

Für V22 muss das Design an die neue Oberfläche angepasst werden.

### 4.3 drag.js

Verwaltet das Verschieben des gesamten UML-Diagramms.

Aufgaben:

- Maus- und Touchereignisse verarbeiten
- Position des Diagramms verändern
- Position im Browser speichern
- Gespeicherte Position wiederherstellen
- Position über den Reset-Button zurücksetzen

In V22 sollen Klassen und Objekte dagegen einzeln auf einer gemeinsamen Zeichenfläche verschoben werden.

### 4.4 main.py

Ist der Einstiegspunkt der Python-Anwendung.

Aufgaben:

- Python-Module miteinander verbinden
- Benutzeraktionen registrieren
- Modelländerungen an die Darstellung weitergeben
- Codegenerierung auslösen
- JSON- und Drag-&-Drop-Callbacks konfigurieren
- Anwendung beim Laden der Webseite initialisieren

Neue V22-Module werden später hier eingebunden.

### 4.5 pyscript.json

Konfiguriert die Python-Dateien, die PyScript im Browser laden soll.

Bei der Integration neuer Module muss geprüft werden, welche Dateien zusätzlich eingetragen werden müssen.

---

## 5. Beschreibung der Python-Module

### 5.1 app/__init__.py

Kennzeichnet den Ordner `app` als Python-Paket.

Die Datei benötigt aktuell keinen eigenen Programmcode.

### 5.2 app/state.py

Verwaltet gemeinsam genutzte Zustandsdaten der Anwendung.

Aktuelle Aufgaben:

- UML-Klassen speichern
- Attribut- und Methoden-IDs verwalten

Geplante V22-Erweiterungen:

- Aufgabenstellung speichern
- Objekte verwalten
- Methodenaufrufe dokumentieren
- Positionen und Größen der Karten speichern
- Weitere eindeutige IDs bereitstellen

### 5.3 app/uml_model.py

Enthält die Logik zur Bearbeitung des UML-Datenmodells.

Aufgaben:

- Klassennamen aktualisieren
- Attribute und Methoden hinzufügen
- Attribute und Methoden entfernen
- Attribute und Methoden bearbeiten
- Zugriffsmodifikatoren ändern
- Automatische Konstruktoren verwalten
- Getter- und Setter-Signaturen synchronisieren

Für V22 muss die Datenstruktur mit den neuen Anforderungen abgestimmt werden.

### 5.4 app/getter_setter.py

Verwaltet die Getter- und Setter-Logik.

Aufgaben:

- Getter- und Setternamen erzeugen
- Methodensignaturen erstellen
- Vorhandene Getter und Setter erkennen
- Datentypen überprüfen
- Getter und Setter automatisch hinzufügen

### 5.5 app/uml_view.py

Erstellt und aktualisiert die UML-Darstellung im Browser.

Aufgaben:

- UML-Klassen als HTML darstellen
- Attribute und Methoden anzeigen
- Getter-/Setter-Buttons aktualisieren
- Klassenbreiten berechnen
- Eingabefelder aktualisieren
- Bearbeitungs- und Ansichtsmodus darstellen

Für V22 soll dieses Modul an das neue Kartenlayout angepasst werden.

### 5.6 app/ui_events.py

Verwaltet die Ereignisse der Benutzeroberfläche.

Aufgaben:

- Event-Listener registrieren
- Benutzeraktionen an Python-Funktionen weiterleiten
- Buttons mit Funktionen verbinden
- Zugriffstypen ändern
- Getter-/Setter-Klicks verarbeiten
- Ansichtsmodus und Bearbeitungsmodus steuern

Für V22 kommen weitere Ereignisse für Aufgaben, Objekte, Methoden und Dialoge hinzu.

### 5.7 app/code_generator.py

Erzeugt Python-Code aus dem UML-Modell.

Aufgaben:

- Python-Klassen generieren
- Konstruktoren erzeugen
- Attribute berücksichtigen
- Methoden generieren
- Getter und Setter berücksichtigen
- Code im Browser darstellen

Für V22 soll zusätzlich vollständiger ausführbarer Python-Quelltext mit eigenen Methodenimplementierungen und Objekterzeugungen erzeugt werden.

### 5.8 app/json_io.py

Verwaltet das Laden und Speichern von JSON-Daten.

Aktuelle Aufgaben:

- UML-Klassen exportieren
- JSON-Daten importieren
- Importierte Daten normalisieren
- IDs aktualisieren
- Import- und Exportdialoge steuern

Für V22 wird ein erweitertes Aufgabenformat benötigt, das zusätzlich Aufgabenstellungen, Objekte, Layoutdaten und Python-Code umfasst.

### 5.9 app/drag_sort.py

Verwaltet die Reihenfolge von Attributen und Methoden.

Aufgaben:

- Drag-&-Drop-Ereignisse verarbeiten
- Attribute innerhalb ihrer Liste sortieren
- Methoden innerhalb ihrer Liste sortieren
- Ungültige Verschiebungen verhindern
- Darstellung nach einer Sortierung aktualisieren

Das Verschieben vollständiger Klassen- und Objektkarten ist eine separate V22-Funktion.

---

## 6. Geplante neue Python-Module für V22

Die folgenden Dateien wurden angelegt, ihre Implementierung ist jedoch noch offen.

### 6.1 app/assignments.py

**Verantwortung: Aufgabenstellungen**

Geplante Funktionen:

- Aufgabenstellung erstellen
- Titel und Beschreibung bearbeiten
- Neue leere Aufgabe beginnen
- Ausgangszustand einer Aufgabe speichern
- Aktuelle Aufgabe zurücksetzen

Die Aufgabenverwaltung soll mit `state.py` und `json_io.py` zusammenarbeiten.

### 6.2 app/objects.py

**Verantwortung: Objektverwaltung**

Geplante Funktionen:

- Objekte aus UML-Klassen erstellen
- Eindeutige Objektnamen prüfen
- Objektattribute initialisieren
- Anfangswerte und aktuelle Werte verwalten
- Objekte umbenennen und löschen
- Referenzen auf andere Objekte verwalten
- Referenzen beim Löschen aktualisieren

Die Objekte sollen unabhängig von ihrer Position auf der Zeichenfläche gespeichert werden.

### 6.3 app/method_execution.py

**Verantwortung: Methodenaufrufe**

Geplante Funktionen:

- Aufrufbare Methoden eines Objekts ermitteln
- Methodenparameter auswerten
- Parameterwerte und Datentypen prüfen
- Python-Methodenaufrufe vorbereiten
- Aufrufe an die Python-Laufzeit weitergeben
- Rückgabewerte verarbeiten
- Methodenaufrufe dokumentieren

Die eigentliche Python-Ausführung übernimmt `code_runner.py`.

### 6.4 app/code_editor.py

**Verantwortung: Python-Codeeditor**

Geplante Funktionen:

- Python-Code im Editor anzeigen
- Zeilennummern aktualisieren
- Manuell bearbeiteten Code erkennen
- Automatisches Überschreiben verhindern
- Änderungen im Editor verwalten
- Generierten und manuell bearbeiteten Code unterscheiden

### 6.5 app/code_runner.py

**Verantwortung: Python-Ausführung und Konsole**

Geplante Funktionen:

- Python-Quelltext mit Pyodide ausführen
- Programmausgaben erfassen
- Python-Fehlermeldungen anzeigen
- Rückgabewerte bereitstellen
- Ausführungskontext verwalten
- Konsoleneingaben unterstützen

Die Unterstützung von `input()` und die Synchronisierung echter Python-Objekte werden gesondert implementiert und getestet.

---

## 7. V22 – Geplante Benutzeroberfläche

Die Oberfläche orientiert sich am vorhandenen V22-HTML-Prototyp.

### Kopfbereich

- Anwendungstitel
- Zurücksetzen
- JSON importieren
- JSON exportieren
- Bearbeitungsmodus aktivieren oder sperren
- Python-Code und Konsole ein- oder ausblenden
- Neue Aufgabe erstellen

### Linke Spalte

**Aufgabenstellung**

- Aufgabentitel
- Aufgabenbeschreibung
- Bearbeitungsdialog

**Modellierung**

- Klassenverwaltung
- UML-Klassenkarten
- Objektkarten
- Freie Zeichenfläche
- Verschiebe- und Größenänderungsgriffe
- Farbige Linien zwischen Klassen und ihren Objekten

### Rechte Spalte

**Python-Code**

- Automatisch generierter Code
- Manuell bearbeitbarer Code
- Zeilennummern
- Ausführen-Button

**Konsole**

- Programmausgaben
- Fehlermeldungen
- Konsoleneingaben
- Konsole leeren

Die Linien zwischen Klassen und Objekten stellen die Zugehörigkeit eines Objekts zu seiner Klasse dar. Sie sind keine UML-Assoziationen und keine Vererbungsbeziehungen.

---

## 8. Datenformate und Kompatibilität

### 8.1 Bisheriges UML-Datenformat

Die ursprüngliche Anwendung verwendet beispielsweise:

```json
{
  "umlClasses": [
    {
      "id": 1,
      "name": "Auto",
      "attributes": [
        {
          "id": 1,
          "attr": "farbe:str",
          "access": "+"
        }
      ],
      "methods": [
        {
          "id": 1,
          "methode": "c __init__(farbe:str)",
          "access": ""
        }
      ]
    }
  ]
}
```

Attributname und Datentyp befinden sich bisher gemeinsam im Feld `attr`.

### 8.2 Geplantes V22-Datenformat

Der V22-Prototyp verwendet getrennte Felder für Attributnamen und Datentypen.

Beispiel:

```json
{
  "name": "farbe",
  "type": "str",
  "access": "-"
}
```

Die V22-Aufgaben-JSON besitzt folgende übergeordnete Struktur:

```json
{
  "format": "uml-lernaufgabe",
  "schemaVersion": 1,
  "prototypeVersion": 22,
  "task": {},
  "modeling": {
    "classes": [],
    "objects": [],
    "callHistory": [],
    "layout": {
      "classes": {},
      "objects": {}
    }
  },
  "python": {
    "code": "",
    "manuallyEdited": false
  }
}
```

Dieses Beispiel zeigt nur die übergeordnete Struktur, keine vollständige Aufgabe.

### 8.3 Wichtige Entscheidung vor der Implementierung

Vor Beginn der parallelen Entwicklung muss das Team vereinbaren:

- Welche Datenstruktur verwendet die produktive Anwendung?
- Wie werden bestehende UML-Klassen übernommen?
- Wie werden bisherige JSON-Dateien importiert?
- Wie erhalten Klassen, Methoden, Attribute und Objekte eindeutige IDs?
- Welche Module dürfen gemeinsame Daten verändern?

**Das neue V22-Format ist noch nicht mit dem bisherigen Projektformat kompatibel. Eine Konvertierung muss geplant und implementiert werden.**

---

## 9. Aufgabenverteilung für V22

Die folgende Einteilung ist ein Vorschlag für drei Teammitglieder. Die endgültige Zuordnung wird vor der Implementierung vereinbart.

### Bereich A – Datenmodell und Objekte

**Dateien:**

- `app/state.py`
- `app/uml_model.py`
- `app/getter_setter.py`
- `app/assignments.py`
- `app/objects.py`

**Aufgaben:**

- Gemeinsame V22-Datenstruktur festlegen
- Mehrere Klassen unterstützen
- Attribute und Methoden verwalten
- Aufgabenstellungen verwalten
- Objekte erstellen, bearbeiten und löschen
- Objektwerte und Referenzen verwalten
- Getter und Setter anpassen

**Erwartetes Ergebnis:**

Das UML-Modell und die Objekte lassen sich zuverlässig verwalten. Die Daten können von anderen Modulen verwendet werden.

### Bereich B – Benutzeroberfläche und Interaktion

**Dateien:**

- `index.html`
- `styles.css`
- `drag.js`
- `app/uml_view.py`
- `app/ui_events.py`

Bei Bedarf kann für die freie Zeichenfläche ein zusätzliches JavaScript-Modul erstellt werden.

**Aufgaben:**

- V22-Design in die Anwendung integrieren
- Aufgabenbereich darstellen
- Klassen- und Objektkarten anzeigen
- Dialoge gestalten
- Karten einzeln verschieben
- Karten skalieren
- Verbindungslinien darstellen
- Bearbeitungsmodus und Ansichtsmodus anpassen
- Buttons und Benutzereingaben anbinden

**Erwartetes Ergebnis:**

Die V22-Oberfläche wird im Browser korrekt angezeigt und kann mit den Python-Modulen kommunizieren.

### Bereich C – Python-Code, Ausführung und JSON

**Dateien:**

- `app/code_generator.py`
- `app/code_editor.py`
- `app/code_runner.py`
- `app/method_execution.py`
- `app/json_io.py`

**Aufgaben:**

- Python-Codegenerierung erweitern
- Vollständige Methodenimplementierungen unterstützen
- Python-Codeeditor einbinden
- Manuelle Änderungen erhalten
- Echte Python-Ausführung mit Pyodide umsetzen
- Konsolenausgaben und Fehlermeldungen verarbeiten
- Methodenaufrufe ausführen
- V22-Aufgaben vollständig importieren und exportieren

**Erwartetes Ergebnis:**

Python-Code kann erzeugt und tatsächlich ausgeführt werden. Aufgaben lassen sich vollständig speichern und wiederherstellen.

### Gemeinsame Aufgaben

Alle Bereiche müssen zusammenarbeiten bei:

- Festlegung der Datenstruktur
- Schnittstellen zwischen den Modulen
- Integration über `main.py`
- Aktualisierung von `pyscript.json`
- Funktionstests
- Fehlerbehebung
- Git-Zusammenführung
- Pflege der README

---

## 10. Empfohlene Entwicklungsreihenfolge

1. Bestehende Anwendung sichern und testen
2. V22-Prototyp als getrennte Vorschau bereitstellen
3. Gemeinsame Datenstruktur und Modulschnittstellen festlegen
4. Aufgaben an Teammitglieder verteilen
5. Datenmodell und Objektverwaltung implementieren
6. V22-Oberfläche integrieren
7. Python-Codegenerator und Editor erweitern
8. Echte Python-Ausführung und Konsole implementieren
9. JSON-Import und -Export integrieren
10. Gesamte Anwendung testen und Fehler beheben

Während der Entwicklung sollte die bisherige Anwendung möglichst funktionsfähig bleiben.

---

## 11. Lokaler Projektstart

### Voraussetzungen

- Python 3
- Git
- Aktueller Webbrowser
- Internetverbindung zum Laden von PyScript/Pyodide
- Optional: Visual Studio Code

Für die bisherige Anwendung sind keine zusätzlichen `pip`- oder `npm`-Pakete erforderlich.

### Repository klonen

Repository:

```text
https://github.com/SvanaEsche/UMLUmgebungSchulen.git
```

Beispiel für den bestehenden Entwicklungsbranch `UML_V2`:

```bash
git clone --branch UML_V2 https://github.com/SvanaEsche/UMLUmgebungSchulen.git
cd UMLUmgebungSchulen
```

Wenn bereits ein lokaler Entwicklungsbranch mit Änderungen existiert, sollte nicht einfach der Branch gewechselt werden.

Vor dem Wechsel müssen Änderungen gesichert und die Zusammenarbeit im Team abgestimmt werden.

### Webserver starten

Im Projektordner `UMLUmgebungSchulen` ein Terminal öffnen.

Windows:

```powershell
python -m http.server 8000
```

Alternativ:

```powershell
py -m http.server 8000
```

macOS / Linux:

```bash
python3 -m http.server 8000
```

### Anwendung öffnen

Im Browser:

```text
http://localhost:8000/index.html
```

Der Webserver muss während der Nutzung geöffnet bleiben.

### V22-Prototyp öffnen

Wenn die eigenständige V22-Datei im Projektordner als `v22_preview.html` gespeichert wurde:

```text
http://localhost:8000/v22_preview.html
```

Diese Vorschau verwendet die JavaScript-Demologik des Prototyps, nicht die Python-Module der produktiven Anwendung.

---

## 12. Tests

### Python-Syntax prüfen

Im Projektordner:

```powershell
python -m compileall -q main.py app
```

Eine erfolgreiche Syntaxprüfung erzeugt normalerweise keine Ausgabe.

Sie bestätigt nur, dass die Python-Dateien syntaktisch gültig sind.

### Browser-Funktionstests

Für die bisherige Anwendung prüfen:

- UML-Diagramm wird angezeigt
- Klassennamen lassen sich bearbeiten
- Attribute und Methoden lassen sich hinzufügen
- Getter und Setter funktionieren
- Konstruktor wird aktualisiert
- Zugriffstypen funktionieren
- Drag & Drop funktioniert
- Ansichtsmodus funktioniert
- Python-Code wird generiert
- JSON-Import und -Export funktionieren

Für V22 später zusätzlich prüfen:

- Aufgaben erstellen und bearbeiten
- Mehrere Klassen erstellen
- Objekte erzeugen und verändern
- Objektwerte korrekt speichern
- Referenzen zwischen Objekten verarbeiten
- Karten einzeln verschieben und skalieren
- Verbindungslinien automatisch aktualisieren
- Eigene Methoden implementieren
- Python-Code tatsächlich ausführen
- Konsole und Fehlermeldungen prüfen
- Gesamte Aufgabe als JSON exportieren und importieren
- Aufgabenbezogenes Zurücksetzen testen

### Hinweis zu VS Code

Die Importe

```python
from js import document, window
from pyodide.ffi import create_proxy
```

werden erst in der Pyodide-Laufzeit des Browsers bereitgestellt.

Pylance kann deshalb lokal Warnungen über fehlende Module anzeigen, obwohl die Importe im Browser korrekt funktionieren.

---

## 13. Verwendete Technologien

| Technologie | Verwendung |
|---|---|
| HTML | Struktur der Benutzeroberfläche |
| CSS | Gestaltung und responsive Darstellung |
| JavaScript | Browserereignisse, Drag & Drop und interaktive Darstellung |
| Python | UML-Modell, Codegenerierung und Anwendungslogik |
| PyScript | Einbindung von Python in die Webseite |
| Pyodide | Python-Laufzeit im Browser und Verbindung zu JavaScript |
| JSON | Austausch und Speicherung von Modelldaten |
| Git / GitHub | Versionsverwaltung und Teamarbeit |

Die bisherige Anwendung bindet PyScript in Version `2024.2.1` über `index.html` ein.

Die SVG-Symbole im Ordner `button/` stammen aus externen Quellen. Ihre jeweiligen Quellen und Lizenzen müssen vor einer Veröffentlichung vollständig dokumentiert werden.

---

## 14. Bekannte Einschränkungen und offene Punkte

- Die bisherige UML-Anwendung wurde noch nicht vollständig im Browser getestet.
- Die fünf neuen V22-Python-Dateien sind noch nicht funktional integriert.
- V22 verwendet ein anderes Datenformat als die bisherige Anwendung.
- Die neue Zeichenfläche mit Einzelkarten ist noch nicht in das Python-Projekt übernommen.
- Die Python-Ausführung im eigenständigen V22-Prototyp wird nur simuliert.
- Echte Python-Objektinstanzen und die Synchronisierung ihrer Werte müssen umgesetzt werden.
- Allgemeine Konsoleneingaben mit `input()` sind noch offen.
- Vererbung ist im V22-Prototyp lediglich für eine spätere Version vorgesehen.
- UML-Assoziationen zwischen Klassen sind nicht Bestandteil der V22-Zugehörigkeitslinien.
- Die endgültige Aufgabenverteilung ist noch festzulegen.

---

## 15. Dokumentation und Zusammenarbeit

Die README beschreibt den gemeinsamen Projektstand und die geplanten Aufgaben.

Für die Implementierung gelten folgende Grundsätze:

- Jede Datei soll eine klar definierte Verantwortung besitzen.
- Python-Funktionen sollen sinnvoll gegliedert und auf Deutsch kommentiert werden.
- Die gemeinsame Datenstruktur muss abgestimmt werden.
- Vorhandene Funktionen dürfen nicht ohne Abstimmung entfernt werden.
- Änderungen sollen zunächst lokal getestet werden.
- Neue Funktionen werden über Git-Branches entwickelt.
- Die Zusammenführung erfolgt nach Prüfung der Schnittstellen und Tests.
- Die README wird bei wichtigen Änderungen aktualisiert.

**Projektstatus:** Vorbereitung der Integration des V22-Prototyps in die bestehende modulare PyScript-Anwendung.

**Nächster Meilenstein:** Datenstruktur und Schnittstellen vereinbaren, anschließend die V22-Aufgaben verbindlich im Team verteilen.
