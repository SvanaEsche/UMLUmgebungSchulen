# UML-Klassenmodellierung mit PyScript

**Interaktive, browserbasierte Lernumgebung für UML-Klassendiagramme und objektorientierte Programmierung in Python.**

Die Anwendung unterstützt Schülerinnen und Schüler dabei, Klassen, Attribute, Methoden, Konstruktoren sowie Getter und Setter zu modellieren. Aus dem UML-Modell wird Python-Code erzeugt, damit die Beziehung zwischen Klassendiagramm und Programmcode nachvollziehbar bleibt.

**Technologien:** HTML, CSS, JavaScript, Python, PyScript/Pyodide und JSON.  
**Aktiver Entwicklungsbranch:** `Cod-Vorbereiten`  
**Stand dieser Dokumentation:** 26. November 2026  
**Langfristige Zielversion:** V22, auf Grundlage des separat vorhandenen HTML-/JavaScript-Prototyps.

> **Statushinweis:** Diese README beschreibt die bisherige Anwendung und die zuletzt lokal vorgenommenen Änderungen. Die neuen Änderungen wurden zuletzt für einen Git-Commit vorbereitet; ob sie zwischenzeitlich erfolgreich gepusht wurden, muss mit `git status` und `git log -1 --oneline` geprüft werden. Einzelne Funktionen, insbesondere „Rückgängig“, sind noch durch einen vollständigen Browser-Test zu bestätigen. „Im Code integriert“ bedeutet nicht automatisch „vollständig getestet“.

---

## 1. Projektziel und Abgrenzung

Ziel ist eine verständliche Lernumgebung für objektorientierte Programmierung. Die bestehende **modulare Python-Anwendung** wird gezielt um Funktionen des **V22-Prototyps** erweitert. Sie wird **nicht** durch eine zweite, unabhängig entwickelte Anwendung ersetzt.

Die geplanten Erweiterungen umfassen:

- Aufgabenstellungen schreiben und bearbeiten.
- Mehrere UML-Klassen erstellen und verwalten.
- Attribute, Methoden, Zugriffsmodifikatoren und Datentypen bearbeiten.
- Getter und Setter automatisch erzeugen.
- Methoden mit eigenem Python-Code versehen.
- Objekte aus Klassen erzeugen und deren Werte verwalten.
- Klassen- und Objektkarten einzeln positionieren und gegebenenfalls skalieren.
- Zugehörigkeitslinien zwischen Klassen und Objekten darstellen.
- Generierten Python-Code anzeigen, manuell bearbeiten und tatsächlich ausführen.
- Programmausgaben und Fehler in einer Konsole darstellen.
- Vollständige Aufgaben samt Modell, Objekten und Layout in JSON speichern und laden.

**Nicht verwechseln:** Die V22-Demodatei zeigt Funktionen teilweise mit JavaScript-Simulationen. Die produktive PyScript-Anwendung muss echte Python-Funktionen verwenden. Eine simulierte Methodenausführung ist nicht mit funktionierender Python-Ausführung gleichzusetzen.

---

## 2. Aktueller Entwicklungsstand

### 2.1 Vorhandene UML-Grundfunktionen

Die bisherige Anwendung verfügt über die folgenden Funktionen:

- Klassennamen bearbeiten.
- Attribute hinzufügen, bearbeiten und löschen.
- Methoden hinzufügen, bearbeiten und löschen.
- Zugriffsmodifikatoren `+`, `-` und `#` verwalten.
- Automatischen Konstruktor verwalten.
- Getter und Setter erzeugen.
- Python-Code aus dem aktuellen UML-Modell generieren.
- Bearbeitungs- und Ansichtsmodus nutzen.
- Attribute und Methoden per Drag & Drop sortieren.
- Das gesamte UML-Diagramm mit Maus oder Touch verschieben.
- Die Diagrammposition im Browser speichern und beim Laden wiederherstellen.
- Das **bisherige UML-Modell** als JSON importieren und exportieren.

Diese Funktionen wurden im bestehenden Projekt bereits aufgebaut. Nach der Integration neuer Module ist erneut zu prüfen, ob alle Funktionen gemeinsam im Browser korrekt arbeiten.

### 2.2 Neu hinzugekommene Aufgabenstellung

Für die Aufgabenstellung wurden neue HTML-Elemente und die Dateien `aufgaben.css` sowie `aufgaben.js` ergänzt. Die Aufgabenverwaltung liegt in `app/assignments.py`.

**Aktueller Aufbau:**

- Links oberhalb des UML-Diagramms befindet sich ein Bereich **„Aufgabenstellung“**.
- Dort werden Titel und Beschreibung der aktuellen Aufgabe angezeigt.
- Es gibt **einen** Button **„✎ Aufgabe schreiben“** (`editTaskBtn`).
- Über diesen Button lässt sich der vorhandene Aufgabentext bearbeiten oder vollständig durch einen neuen ersetzen.
- Ein zentriertes Schreibfenster enthält Titel, Beschreibung sowie die Textformatierungen **Fett, Kursiv, Unterstreichen und Textfarbe**.
- Die ursprünglich diskutierten zusätzlichen Schriftgrößenbuttons und der Textmarker werden nicht verwendet.
- Der zusätzliche Button **„+ Aufgabe erstellen“** oben in der Werkzeugleiste und ein Auswahlmenü mit mehreren Aufgabenaktionen sind **nicht** Bestandteil der vereinbarten Oberfläche.

**Technische Trennung:**

| Datei | Aufgabe |
|---|---|
| `index.html` | Aufgabenbereich, Schreibfenster und HTML-IDs bereitstellen |
| `aufgaben.css` | Aufgabenbereich, Schreibfenster und Textwerkzeuge gestalten |
| `aufgaben.js` | Textauswahl, Formatierung, HTML-Bereinigung und Editor-Schnittstelle bedienen |
| `app/assignments.py` | Titel und Beschreibung der aktuellen Aufgabe in Python verwalten; Speichern und Bearbeiten anstoßen |
| `main.py` | Aufgabenverwaltung beim Start initialisieren |

**Wichtig:** Die Aufgabenstellung liegt bisher nur im Arbeitsspeicher. Beim Neuladen der Seite ist sie ohne zusätzliche Persistenz nicht dauerhaft gespeichert. Der vorhandene JSON-Export umfasst noch **nicht** die vollständige V22-Aufgabe.

### 2.3 Gemeinsamer Bearbeiten-/Sperren-Button

Die ursprünglich getrennten Schaltflächen für Bearbeitungs- und Ansichtsmodus wurden durch **einen Stift-Button** (`editModeBtn`) ersetzt.

- Im Bearbeitungsmodus können die vorgesehenen UML-Felder geändert werden.
- Im gesperrten Ansichtsmodus sollen Änderungen verhindert werden.
- Das Symbol und der Hinweistext des Buttons spiegeln den Modus wider.
- Die vorhandenen Python-Funktionen für beide Ansichten werden weiterverwendet.
- Auch der Button **„Aufgabe schreiben“** soll bei gesperrter Bearbeitung deaktiviert sein.

Die Modussteuerung liegt in `app/ui_events.py`; der gemeinsam genutzte Bearbeitungszustand liegt in `app/state.py`.

### 2.4 Neue Funktion „Rückgängig“

Der bisherige Button zum **Zurücksetzen der Diagrammposition** wird zu **„↶ Rückgängig“** (`undoBtn`) umgebaut.

Die dazu vorgesehene Implementierung verwendet das neue Modul `app/history.py`. Dort werden frühere Zustände des UML-Modells und der Aufgabenstellung vor Änderungen als Kopien gespeichert.

**Geplantes beziehungsweise bereits im Code angebundenes Verhalten:**

- Letzte gespeicherte Bearbeitung rückgängig machen.
- Änderungen an Klassennamen, Attributen und Methoden erfassen.
- Hinzufügen und Löschen von Attributen und Methoden erfassen.
- Getter-/Setter-Erzeugung und Änderungen der Zugriffsmodifikatoren erfassen.
- Sortierungen von Attributen und Methoden erfassen.
- Gespeicherte Änderungen der Aufgabenstellung erfassen.
- Einen JSON-Import als wiederherstellbaren Änderungsschritt behandeln.
- Den Button deaktivieren, wenn kein früherer Zustand vorhanden ist.

**Aktuelle Einschränkungen:**

- Der Verlauf umfasst höchstens **40 Schritte**.
- Nahe beieinanderliegende Texteingaben derselben Gruppe können zusammengefasst werden.
- Der Verlauf liegt **nur im Arbeitsspeicher** und geht beim Neuladen der Seite verloren.
- Es gibt derzeit **kein „Wiederholen“ (Redo)**.
- Das freie Verschieben des UML-Gesamtdiagramms ist nicht Teil dieses Bearbeitungsverlaufs.
- Der alte Positions-Reset ist bewusst nicht mehr mit dem bisherigen Button verbunden.
- Die vollständige Funktionsfähigkeit aller Rückgängig-Aktionen muss noch im Browser getestet werden.

**Abgrenzung von `drag.js`:** Die Datei ist weiterhin für Maus-/Touch-Verschiebung und Positionsspeicherung zuständig, jedoch **nicht** für die fachliche Rückgängig-Funktion.

### 2.5 Was noch nicht als fertig gelten darf

Die folgenden V22-Funktionen sind **nicht** Teil der bislang abgeschlossenen Integration:

- Mehrere Klassen vollständig verwalten.
- Objekte erzeugen und mit Werten oder Referenzen verwalten.
- Klassen- und Objektkarten unabhängig voneinander verschieben und skalieren.
- Zugehörigkeitslinien dynamisch zeichnen.
- Eigene Methodenimplementierungen im Python-Codeeditor verwalten.
- Generierten Python-Code gegen versehentliches Überschreiben schützen.
- Python-Programme und Objektmethoden tatsächlich im Browser ausführen.
- Vollwertige Konsole mit Fehlerbehandlung und gegebenenfalls Eingaben bereitstellen.
- Vollständigen V22-Aufgabenzustand in JSON importieren und exportieren.

Die Dateien `app/objects.py`, `app/method_execution.py`, `app/code_editor.py` und `app/code_runner.py` sind für spätere Aufgaben vorgesehen. Eine vorhandene Datei bedeutet nicht, dass ihre Funktion bereits implementiert oder angeschlossen ist.

---

## 3. Projektstruktur

```text
UMLUmgebungSchulen/
├── index.html                  # Grundstruktur der Benutzeroberfläche
├── styles.css                  # Bestehendes Design der UML-Anwendung
├── aufgaben.css                # Darstellung der Aufgabenstellung
├── aufgaben.js                 # Browserbasierter Aufgaben-Texteditor
├── drag.js                     # Verschieben des gesamten UML-Diagramms
├── main.py                     # Start, Initialisierung und Modulverbindung
├── pyscript.json               # Registrierung der Python-Module für PyScript
├── README.md                   # Projektdokumentation und Entwicklungsplan
├── .gitignore
├── button/                     # SVG-Symbole der Oberfläche
└── app/
    ├── __init__.py
    ├── state.py                 # Gemeinsame UML-Daten und Bearbeitungszustand
    ├── uml_model.py             # Änderungen am UML-Datenmodell
    ├── uml_view.py              # Darstellung der UML-Klassen
    ├── ui_events.py             # Benutzerereignisse und Modussteuerung
    ├── getter_setter.py         # Getter-/Setter-Logik
    ├── code_generator.py        # Generierung des Python-Codes
    ├── json_io.py               # Bisheriger UML-JSON-Import/-Export
    ├── drag_sort.py             # Sortierung von Attributen und Methoden
    ├── assignments.py           # Aufgabenstellung in Python verwalten
    ├── history.py               # Verlauf und Rückgängig-Funktion
    ├── objects.py               # V22: Objektverwaltung (offen)
    ├── method_execution.py      # V22: Methodenaufrufe (offen)
    ├── code_editor.py           # V22: Python-Codeeditor (offen)
    └── code_runner.py           # V22: Python-Ausführung (offen)
```

**Hinweis:** Diese Struktur berücksichtigt die zuletzt bearbeiteten lokalen Dateien. Vor einem Commit prüfen, ob sie im richtigen Git-Projektordner liegen und `pyscript.json` die benötigten Python-Module registriert.

---

## 4. Architektur und Dateiverantwortlichkeiten

### `index.html`

Enthält die Oberfläche mit Werkzeugleiste, Aufgabenbereich, UML-Diagramm, Codebereich sowie Dialogen. Neue Funktionen sollen nicht durch große Inline-Skripte in HTML umgesetzt werden.

Wichtige HTML-IDs:

| ID | Bedeutung |
|---|---|
| `umlDiagram` | Darstellung des UML-Diagramms |
| `undoBtn` | Rückgängig-Button |
| `editModeBtn` | Gemeinsamer Bearbeiten-/Sperren-Button |
| `editTaskBtn` | Aufgabenstellung schreiben/bearbeiten |
| `taskTitle` | Angezeigter Aufgabentitel |
| `taskDescription` | Angezeigte Aufgabenbeschreibung |
| `taskDialog` | Schreibfenster für die Aufgabe |
| `taskForm` | Formular zum Speichern der Aufgabe |
| `taskTitleInput` | Eingabe des Aufgabentitels |
| `taskDescriptionEditor` | Formatierbarer Beschreibungstext |
| `taskTextColor` | Farbwähler für den markierten Text |

Weitere vorhandene Buttons und IDs für JSON, Codeanzeige und UML-Bedienung bleiben erhalten.

### `styles.css` und `aufgaben.css`

- `styles.css` enthält die bisherigen Farben, Abstände, Buttons, UML-Klassen und allgemeinen Layoutregeln.
- `aufgaben.css` enthält nur zusätzliche Regeln für Aufgabenbereich und Texteditor.
- Doppelte oder sich widersprechende CSS-Regeln nach Möglichkeit vermeiden.
- Das bestehende Farbschema bleibt erhalten, sofern keine bewusste Designentscheidung getroffen wird.

### `aufgaben.js`

Verantwortlich für browsernahe Texteditor-Funktionen: Auswahl merken, Fett/Kursiv/Unterstreichen, Textfarbe, Text einfügen und HTML auf erlaubte Formatierung reduzieren. Die Schnittstelle `window.taskEditorUI` ermöglicht Python das Öffnen, Auslesen und Schließen des Dialogs sowie das Aktualisieren der Aufgabenanzeige.

Es soll **keinen zweiten, unabhängig verwalteten Aufgabenstand** in JavaScript geben. Die derzeit verwendete Browserfunktion `document.execCommand()` ist veraltet und sollte später überprüft oder ersetzt werden, ohne den Editor unnötig neu zu schreiben.

### `app/assignments.py`

Verantwortlich für die aktuelle Aufgabe mit Titel und formatierter Beschreibung. Die Datei registriert das Bearbeiten-/Speichern-/Schließen-Verhalten und verwendet die Editor-Schnittstelle aus `aufgaben.js`. Aufgabenänderungen werden für „Rückgängig“ an `app/history.py` gemeldet.

### `app/history.py`

Zentrale Verwaltung des Rückgängig-Verlaufs. Speichert Kopien des vorherigen Anwendungszustands und stellt diese bei Bedarf wieder her. Andere Module **melden Änderungen**, implementieren aber keinen eigenen zweiten Verlauf.

**Entwicklungsrisiko:** Beim Wiederherstellen müssen die richtige UML-Ansicht, der Codegenerator, Getter-/Setter-Steuerelemente und die Aufgabenanzeige konsistent aktualisiert werden. Dies ist gezielt zu testen.

### `app/state.py`

Gemeinsamer Zustand des bisherigen UML-Modells und der ID-Zähler sowie Bearbeitungsfreigabe. Künftige neue Datenstrukturen für Klassen, Objekte und Layout müssen teamweit abgestimmt werden, bevor mehrere Module sie verändern.

### `app/uml_model.py`

Fachlogik für Klassen, Attribute und Methoden einschließlich Umbenennen, Hinzufügen, Entfernen sowie Aktualisierung automatisch erzeugter Konstruktor- und Getter-/Setter-Einträge.

### `app/uml_view.py`

Erzeugt die UML-Anzeige und schaltet zwischen bearbeitbarer und schreibgeschützter Darstellung um. Fachliche Modelländerungen sollen in `uml_model.py` bleiben.

### `app/ui_events.py`

Verbindet Browseraktionen mit Python-Funktionen, steuert den gemeinsamen Bearbeitungsmodus und behandelt unter anderem Zugriffsmodifikatoren sowie Getter-/Setter-Klicks. Die Browser-Ereignisbehandlung darf nicht mehrfach registriert werden.

### `app/getter_setter.py`

Erkennt, erstellt und aktualisiert Getter und Setter. Vorhandene Mechanismen sollen bei V22 wiederverwendet werden.

### `app/code_generator.py`

Generiert Python-Code aus den aktuellen UML-Daten. Die spätere Unterstützung kompletter Methodenimplementierungen und Objekte ist eine eigene Ausbaustufe.

### `app/json_io.py`

Verantwortlich für den bisherigen UML-JSON-Import und -Export. Bereits eingebundene Rückgängig-Mechanismen sollen den Zustand vor einem Import erfassen. Die Speicherung kompletter V22-Aufgaben ist noch zu implementieren.

### `app/drag_sort.py` und `drag.js`

- `app/drag_sort.py`: Reihenfolge von Attributen und Methoden innerhalb einer UML-Klasse ändern.
- `drag.js`: Gesamtes UML-Diagramm mit Maus oder Touch verschieben und seine Position im Browser speichern.

Diese Aufgaben sind von der **späteren freien Positionierung einzelner Klassen- und Objektkarten** zu unterscheiden.

### `main.py` und `pyscript.json`

- `main.py`: Anwendung initialisieren, Module verbinden und vorhandene Callbacks registrieren.
- `pyscript.json`: Alle benötigten Python-Dateien für die Browserlaufzeit bereitstellen, darunter `app/assignments.py` und `app/history.py`.

### Für V22 vorgesehene Module

| Modul | Geplante Verantwortung | Status |
|---|---|---|
| `app/objects.py` | Objekte, Attributwerte und Objektreferenzen | Noch umzusetzen |
| `app/method_execution.py` | Aufrufparameter, Methodenaufrufe und Rückgabewerte | Noch umzusetzen |
| `app/code_editor.py` | Bearbeitbarer Python-Code und Schutz vor Überschreiben | Noch umzusetzen |
| `app/code_runner.py` | Echte Python-Ausführung, Ausgaben und Fehler | Noch umzusetzen |

---

## 5. Datenmodell und JSON-Kompatibilität

### 5.1 Bisheriges UML-Format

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

Das Attribut `farbe:str` enthält Namen und Typ gemeinsam im Feld `attr`.

### 5.2 Geplantes V22-Format

Der Prototyp verwendet beispielsweise getrennte Felder:

```json
{
  "name": "farbe",
  "type": "str",
  "access": "-"
}
```

Die geplante übergeordnete Struktur einer V22-Aufgabe:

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

Dieses Beispiel ist **eine Planung**, keine bereits unterstützte Import-/Export-Spezifikation der produktiven Anwendung.

### 5.3 Vor der JSON-Umstellung festlegen

- Einheitliche Datenstruktur und eindeutige IDs für Klassen, Attribute, Methoden und Objekte.
- Zuordnung von Objekten zu ihren Klassen.
- Gemeinsame Stelle für die Aufgabenstellung und andere Zustandsdaten.
- Regeln für Anfangswerte, aktuelle Objektwerte und Referenzen.
- Datenformat für Kartenpositionen und -größen.
- Schutz und Speicherung manuell bearbeiteten Python-Codes.
- Konvertierung vorhandener UML-JSON-Dateien in das neue Aufgabenformat.
- Validierung und Fehlerbehandlung für unvollständige oder fremde JSON-Daten.

**Ziel:** Alte UML-Aufgaben sollen nach Möglichkeit importierbar bleiben. Änderungen am Datenformat erst nach verbindlicher Teamabstimmung durchführen.

---

## 6. V22-Zieloberfläche

### Werkzeugleiste

- Anwendungstitel.
- **↶ Rückgängig** statt des früheren Positions-Reset-Buttons.
- JSON importieren/exportieren.
- Gemeinsamer Stift-Button für Bearbeiten/Sperren.
- Python-Codebereich ein- und ausblenden.

### Linke Seite

- **Aufgabenstellung** mit Titel, Beschreibung und einem Button „✎ Aufgabe schreiben“.
- UML-Modellierung mit Klassenkarten.
- Später zusätzlich Objektkarten, eigene Positionierung, Skalierung und Zugehörigkeitslinien.

### Rechte Seite

- Bestehende Python-Codeanzeige.
- Später Codeeditor mit manuell bearbeitbarem Code und Zeilennummern.
- Später Ausführen-Button und echte Python-Konsole mit Ausgaben und Fehlermeldungen.

**Bedeutung der Linien:** Die geplanten Linien verbinden Objekte mit ihrer zugehörigen Klasse. Sie zeigen keine Vererbung und keine allgemeinen UML-Assoziationen an.

---

## 7. Verbleibender Entwicklungsplan für V22

Die Reihenfolge berücksichtigt Abhängigkeiten zwischen Modulen. Jede Phase soll abgeschlossen, dokumentiert und getestet werden, bevor die nächste größere Phase beginnt.

| Phase | Aufgabe | Wichtigste Dateien | Abnahmebedingung |
|---|---|---|---|
| **0 – Stabilisierung** | Aktuelle Aufgaben-, Sperr- und Rückgängig-Funktionen prüfen; Fehler beheben | `main.py`, `app/history.py`, `app/assignments.py`, `app/ui_events.py`, `index.html` | Bearbeiten, Speichern, Sperren und Rückgängig funktionieren nachvollziehbar im Browser |
| **1 – Datenmodell** | Einheitliche Struktur für mehrere Klassen, Objekte und IDs vereinbaren | `app/state.py`, `app/uml_model.py`, `app/objects.py` | Datenmodell und Schnittstellen dokumentiert; bisherige Funktionen bleiben erhalten |
| **2 – Mehrere Klassen** | Klassen erstellen, umbenennen, bearbeiten und löschen | `app/uml_model.py`, `app/uml_view.py`, `app/ui_events.py` | Zwei oder mehr Klassen unabhängig modellierbar |
| **3 – Objekte** | Objekte, Werte und Referenzen implementieren | `app/objects.py`, `app/state.py` | Objekte lassen sich erstellen, verändern und einer Klasse zuordnen |
| **4 – V22-Zeichenfläche** | Einzelne Karten verschieben/skalieren und Zugehörigkeitslinien zeichnen | `index.html`, CSS, `app/uml_view.py`, geeignete JS-Interaktion | Kartenbewegungen und Linien bleiben konsistent |
| **5 – Codegenerator und Editor** | Vollständige Python-Methoden, Objekte und manuelle Codeänderungen | `app/code_generator.py`, `app/code_editor.py` | Erzeugter Code ist nachvollziehbar; manuelle Eingaben werden nicht ungefragt gelöscht |
| **6 – Ausführung und Konsole** | Tatsächliche Python-Ausführung, Methodenaufrufe und Fehlermeldungen | `app/code_runner.py`, `app/method_execution.py` | Echte Ausgabe einer Beispielklasse samt Fehlerfall im Browser sichtbar |
| **7 – Vollständiges JSON** | Aufgaben, Klassen, Objekte, Layout, Code und Aufrufdaten speichern/laden | `app/json_io.py`, Datenmodule | Export und anschließender Import stellen die Aufgabe korrekt wieder her |
| **8 – Qualität und Abschluss** | Integrationstests, Performance, Dokumentation, Benutzerfreundlichkeit | Gesamtes Projekt | Keine bekannten kritischen Fehler; Tests und README aktuell |

### Nächster konkreter Meilenstein: Phase 0

1. Sicherstellen, dass sich das Git-Terminal im Ordner mit `.git` befindet und der Branch `Cod-Vorbereiten` aktiv ist.
2. Python-Syntax prüfen und JavaScript-Dateien im Browser auf Konsolenfehler testen.
3. Funktion „✎ Aufgabe schreiben“ testen: Dialog öffnen, Text formatieren, speichern und erneut öffnen.
4. Bearbeitung mit dem Stift-Button sperren und wieder freigeben.
5. Rückgängig testen: Klassenname, Attribut, Methode, Getter/Setter, Sortierung, Aufgabe und JSON-Import.
6. Prüfen, dass der Rückgängig-Button erst nach einer tatsächlichen Änderung aktiv wird.
7. Sicherstellen, dass Positionsverschiebung weiterhin funktioniert, ohne mit der Rückgängig-Funktion verwechselt zu werden.
8. Gefundene Fehler beheben und Testresultate dokumentieren.
9. Erst danach die weiteren V22-Funktionen beginnen.

---

## 8. Vorgeschlagene Team-Aufgabenverteilung

Die Zuordnung ist ein **Vorschlag für drei Arbeitsbereiche**, keine bereits bestätigte persönliche Zuordnung.

### Bereich A – Datenmodell, Aufgaben und Objekte

**Dateien:** `app/state.py`, `app/uml_model.py`, `app/getter_setter.py`, `app/assignments.py`, `app/objects.py` und die Abstimmung mit `app/history.py`.

**Zuständigkeiten:** Mehrere Klassen, gemeinsame Modellstruktur, ID-Verwaltung, Aufgabenverwaltung, Objekte, Werte und Referenzen. Schnittstellen so gestalten, dass die Oberfläche keine eigene Fachlogik benötigt.

### Bereich B – Benutzeroberfläche und Interaktion

**Dateien:** `index.html`, `styles.css`, `aufgaben.css`, `aufgaben.js`, `drag.js`, `app/uml_view.py`, `app/ui_events.py`, `app/drag_sort.py`.

**Zuständigkeiten:** Klassen- und Objektkarten darstellen, Dialoge bedienen, Texte formatieren, Modi und Buttons verbinden, Positionen und Größen ändern sowie Zugehörigkeitslinien zeichnen. Das bisherige Design erhalten.

### Bereich C – Python-Code, Ausführung und JSON

**Dateien:** `app/code_generator.py`, `app/code_editor.py`, `app/code_runner.py`, `app/method_execution.py`, `app/json_io.py`.

**Zuständigkeiten:** Python-Code generieren, bearbeitbaren Code verwalten, echte Ausführung und Fehlerausgabe ermöglichen, Methodenaufrufe unterstützen, vollständiges V22-JSON implementieren und ältere Dateien möglichst kompatibel halten.

### Gemeinsame Regeln

- Das Datenmodell, IDs und Schnittstellen **vor paralleler Implementierung** abstimmen.
- `main.py` nur als zentralen Initialisierungs- und Verknüpfungspunkt nutzen.
- Keine Aufgabenverwaltung gleichzeitig in `aufgaben.js` und `assignments.py` duplizieren.
- Keine zweite Ereignisbehandlung für denselben Button registrieren.
- `app/history.py` ist die **eine** zentrale Stelle für den Rückgängig-Verlauf.
- Änderungen zuerst auf eigenen Branches testen und danach abgestimmt integrieren.
- Konflikte im gemeinsamen Zustand nicht durch neue globale Parallelvariablen umgehen.

---

## 9. Entwicklungsregeln und Dokumentation

1. **Vorhandenen Code zuerst lesen.** Funktionen und Ereignisbehandlungen wiederverwenden, statt sie zu duplizieren.
2. **Verantwortlichkeiten trennen.** Python verwaltet UML- und Aufgabendaten; JavaScript bearbeitet browsernahe Interaktionen; CSS gestaltet die Oberfläche.
3. **Kleine Änderungen bevorzugen.** Nur betroffene Blöcke anpassen; nicht ohne Grund ganze Dateien austauschen.
4. **Bestehende Funktionalität schützen.** UML-Bearbeitung, Getter/Setter, Codegenerierung und JSON müssen weiterhin funktionieren.
5. **Code verständlich halten.** Unbenutzte Variablen, überflüssige Imports, unnötige Zustände und doppelte CSS-Regeln entfernen, aber nicht auf Kosten der Lesbarkeit.
6. **Performance berücksichtigen.** DOM nicht unnötig vollständig neu aufbauen, Event-Listener nicht doppelt registrieren und Pyodide-/JavaScript-Proxies kontrolliert verwalten.
7. **Alles auf Deutsch dokumentieren.** Docstrings, Kommentare und Architekturhinweise erläutern Zweck, Parameter, Rückgabewerte, Datenänderungen und Abhängigkeiten. Bereits bestehende Schnittstellennamen nur mit gutem Grund ändern.
8. **Tests vor Commit und Push.** Syntaxprüfungen ersetzen keinen Browsertest.
9. **README fortschreiben.** Neue Funktionen, geänderte Dateizuständigkeiten und verbleibende Aufgaben zeitnah dokumentieren.

### Beispiel für Python-Dokumentation

```python
def aufgabe_aktualisieren(titel: str, beschreibung: str) -> bool:
    """Aktualisiert eine Aufgabenstellung nach erfolgreicher Prüfung.

    Parameter:
        titel (str): Neuer Aufgabentitel.
        beschreibung (str): Neue Aufgabenbeschreibung.

    Rückgabe:
        bool: True bei erfolgreicher Aktualisierung, sonst False.

    Auswirkungen:
        Ändert die aktuelle Aufgabe im Arbeitsspeicher.
    """
    # Beispiel einer dokumentierten Signatur; keine fertige Projektfunktion.
    raise NotImplementedError
```

---

## 10. Projekt lokal starten

### Voraussetzungen

- Python 3
- Git
- Aktueller Browser
- Internetverbindung zum Laden der PyScript-/Pyodide-Ressourcen
- Optional: Visual Studio Code

Für die bestehende Anwendung sind keine zusätzlichen `npm`- oder `pip`-Pakete erforderlich.

### Repository für den Entwicklungsbranch klonen

```powershell
git clone --branch Cod-Vorbereiten https://github.com/SvanaEsche/UMLUmgebungSchulen.git
cd UMLUmgebungSchulen
```

Falls bereits ein Projekt mit lokalen Änderungen vorhanden ist, nicht ungeprüft neu klonen oder Dateien überschreiben.

### Webserver starten

Im Ordner mit `index.html`:

```powershell
python -m http.server 8000
```

Alternativ unter Windows:

```powershell
py -m http.server 8000
```

Danach im Browser öffnen:

```text
http://localhost:8000/index.html
```

Den Webserver während der Benutzung geöffnet lassen.

### V22-Demoprototyp

Falls die separate Prototypdatei als `v22_preview.html` bereitgestellt wird, kann sie unter `http://localhost:8000/v22_preview.html` geöffnet werden. Diese Vorschau ist **nicht** die produktive Python-Anwendung.

---

## 11. Testplan

### 11.1 Grundlegende Syntax- und Dateiprüfung

Im Git-Projektordner:

```powershell
python -m compileall -q main.py app
```

Der Befehl prüft die Python-Syntax. Er führt die PyScript-Anwendung nicht aus und belegt daher keine korrekte Browserfunktion.

```powershell
git status
git branch --show-current
```

Damit werden Arbeitsverzeichnis und aktiver Branch überprüft.

### 11.2 Manuelle Browser-Tests

| Test | Erwartetes Ergebnis | Status |
|---|---|---|
| UML-Diagramm öffnen | Mindestens eine UML-Klasse wird angezeigt | Erneut prüfen |
| Klassennamen ändern | Name und Python-Code werden aktualisiert | Erneut prüfen |
| Attribut/Methode hinzufügen und löschen | UML-Darstellung bleibt korrekt | Erneut prüfen |
| Getter/Setter erstellen | Passende Methoden werden erzeugt | Erneut prüfen |
| Zugriffsmodifikatoren ändern | Anzeige und Modell stimmen überein | Erneut prüfen |
| Attribute/Methoden sortieren | Neue Reihenfolge wird übernommen | Erneut prüfen |
| Gesamtes Diagramm verschieben | Position ändert sich und bleibt nach Neuladen erhalten | Erneut prüfen |
| Stift-Button umschalten | Bearbeiten wird freigegeben bzw. gesperrt | Erneut prüfen |
| Aufgabenfenster öffnen | Vorhandener Titel und Text erscheinen | Erneut prüfen |
| Fett/Kursiv/Unterstreichen/Farbe | Formatierung wird angezeigt und übernommen | Erneut prüfen |
| Aufgabe speichern | Neue Angaben werden im Aufgabenbereich angezeigt | Erneut prüfen |
| Rückgängig: Klassenname | Vorheriger Name erscheint wieder | Erneut prüfen |
| Rückgängig: Attribut/Methode | Letzte Modelländerung wird zurückgenommen | Erneut prüfen |
| Rückgängig: Aufgabe | Vorheriger gespeicherter Aufgabentext erscheint | Erneut prüfen |
| Rückgängig: Sortierung/Getter/Setter | Vorheriger Zustand wird wiederhergestellt | Erneut prüfen |
| UML-JSON importieren/exportieren | Bestehendes Format bleibt nutzbar | Erneut prüfen |
| Rückgängig nach JSON-Import | Vorheriges Modell wird wiederhergestellt | Erneut prüfen |
| Browser-Konsole | Keine ungeklärten JavaScript-/PyScript-Fehler | Erneut prüfen |

**Statuslegende:** „Erneut prüfen“ bedeutet, dass nach den letzten lokalen Änderungen kein aktuelles, hier dokumentiertes positives Browsertestergebnis vorliegt.

### 11.3 Hinweise zu PyScript und VS Code

Die Importe

```python
from js import document, window
from pyodide.ffi import create_proxy
```

werden in der Python-Laufzeit des Browsers bereitgestellt. Lokale VS-Code-Analyseprogramme können deshalb Warnungen zeigen, obwohl die Importe bei Ausführung im Browser grundsätzlich verfügbar sind.

---

## 12. Versionsverwaltung und Änderungen hochladen

**GitHub:** <https://github.com/SvanaEsche/UMLUmgebungSchulen>  
**Arbeitsbranch:** `Cod-Vorbereiten`

Die Befehle müssen im Verzeichnis mit dem `.git`-Ordner ausgeführt werden. Wenn VS Code den übergeordneten Ordner `UMLUmgebungSchulen-v0` geöffnet hat, zuerst in den Unterordner `UMLUmgebungSchulen` wechseln.

```powershell
# Git-Ordner und Branch kontrollieren.
git status
git branch --show-current

# Gewünschte Dateien für den Commit vormerken.
# Nur verwenden, wenn keine unerwünschten Änderungen enthalten sind.
git add .

# Inhalt des geplanten Commits prüfen.
git diff --cached --stat

# Änderungen lokal speichern.
git commit -m "Aufgabenverwaltung und Rueckgaengig aktualisiert"

# Auf den Entwicklungsbranch hochladen.
git push origin Cod-Vorbereiten
```

**Achtung:** Die letzte gezeigte Terminalausgabe belegte ein erfolgreiches `git add .` und eine Liste von 12 vorgemerkten Dateien, jedoch noch keinen erfolgreichen Commit oder Push. Diese README muss vor dem nächsten Commit ebenfalls vorgemerkt werden (`git add README.md`). Keine unerwünschten KI-Dateien oder Sicherungsordner mit hochladen.

---

## 13. Verwendete Technologien

| Technologie | Verwendung |
|---|---|
| HTML | Oberfläche und Eingabefelder |
| CSS | Gestaltung und responsive Darstellung |
| JavaScript | Textformatierung, Maus-/Touchinteraktion und browsernahe Funktionen |
| Python | UML-Modell, Aufgabenverwaltung, Verlauf, Codegenerator und Anwendungslogik |
| PyScript | Einbindung von Python in die Webseite |
| Pyodide | Python-Laufzeit im Browser und Verbindung zu JavaScript |
| JSON | Austausch bisheriger UML-Daten; später vollständiger V22-Aufgaben |
| Git/GitHub | Versionsverwaltung und Zusammenarbeit |

Die vorhandene Anwendung verwendet laut bisheriger Projektdokumentation PyScript `2024.2.1`. Vor technischen Versionsänderungen die tatsächliche Einbindung in `index.html` kontrollieren.

Die SVG-Symbole unter `button/` stammen aus externen Quellen. Quellen und Lizenzen müssen vor einer Veröffentlichung geprüft und dokumentiert werden.

---

## 14. Bekannte Einschränkungen und Risiken

- Der **vollständige Browser-Funktionstest** nach den zuletzt vorgenommenen Änderungen ist noch offen.
- `app/history.py` hat einen begrenzten, nicht dauerhaften Verlauf; **Redo** ist nicht enthalten.
- Die Diagrammposition im `localStorage` gehört nicht zum Modell-Bearbeitungsverlauf.
- Aufgabenstellungen sind noch nicht im vollständigen V22-JSON integriert.
- Nach einem Neuladen der Seite werden ungespeicherte Aufgabendaten und der Rückgängig-Verlauf nicht wiederhergestellt.
- Der Browser-Texteditor verwendet derzeit `document.execCommand()`; diese veraltete API sollte später auf Kompatibilität überprüft werden.
- Ein separates V22-Datenformat ist noch nicht vollständig mit dem bisherigen UML-Format kompatibel.
- Objektverwaltung, Einzelkarten, Verbindungslinien und echte Python-Ausführung sind noch offen.
- Die Synchronisierung echter Python-Objekte, allgemeine Konsoleneingaben (`input()`) und Fehlerbehandlung benötigen einen gesonderten Entwurf und Tests.
- Vererbung ist nicht Bestandteil der bislang vereinbarten V22-Kernintegration; spätere Erweiterungen sind möglich.
- Die endgültige persönliche Team-Aufgabenverteilung ist noch festzulegen.

---

## 15. Änderungsprotokoll

### 26.11.2026 – Aufgabenverwaltung und Rückgängig (lokaler Entwicklungsstand)

- Aufgabenstellungsbereich links oberhalb des UML-Diagramms ergänzt.
- Schreibfenster für Titel und formatierte Beschreibung ergänzt.
- `aufgaben.css` und `aufgaben.js` hinzugefügt; Verantwortung zwischen CSS, browsernahem Texteditor und Python aufgeteilt.
- `app/assignments.py` für die Aufgabenverwaltung vorgesehen beziehungsweise mit der Oberfläche verbunden.
- Separate Aufgabenbuttons zu **einem** Button **„✎ Aufgabe schreiben“** vereinfacht.
- Bearbeiten und Sperren über einen gemeinsamen Stift-Button vereinheitlicht.
- Bisherigen Positions-Reset-Button in **„↶ Rückgängig“** umbenannt.
- Neues Modul `app/history.py` für frühere Bearbeitungszustände eingeführt.
- Anpassungen an `main.py`, `app/ui_events.py`, `app/drag_sort.py`, `app/json_io.py`, `app/state.py`, `index.html`, `drag.js` und `pyscript.json` vorgenommen beziehungsweise vorbereitet.
- Die noch offenen V22-Funktionen und die Reihenfolge ihrer Umsetzung dokumentiert.

**Hinweis:** Dieses Änderungsprotokoll beschreibt die zuletzt besprochenen lokalen Änderungen. Es ersetzt weder einen Git-Commit-Nachweis noch ein protokolliertes Testergebnis.

---

## 16. Nächster Meilenstein

**Zuerst den aktuellen Stand stabilisieren:** Aufgabenstellung, Bearbeitungsmodus und Rückgängig-Funktion vollständig im Browser testen und Fehler beheben. Anschließend **gemeinsames V22-Datenmodell und Modulschnittstellen** verbindlich festlegen, die Teamaufgaben zuordnen und mit der Mehrklassen-/Objektverwaltung beginnen.

**Projektprinzip:** Bestehende Funktionen weiterverwenden, Verantwortlichkeiten eindeutig auf Module verteilen, Doppelungen vermeiden und sämtliche wesentlichen Variablen, Funktionen und Architekturentscheidungen verständlich **auf Deutsch dokumentieren**.
