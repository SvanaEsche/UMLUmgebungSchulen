
/**
 * Verwaltet das Verschieben des UML-Diagramms.
 *
 * Aufgaben:
 * - Diagramm mit Maus oder Touch verschieben.
 * - Position im Browser speichern.
 * - Gespeicherte Position beim Start wiederherstellen.
 *
 * Der Rückgängig-Button wird nicht hier verwaltet.
 * Dafür ist das Python-Modul history.py zuständig.
 */
class UMLDragger {

    constructor() {
        // HTML-Element, das verschoben werden soll.
        this.umlElement = document.getElementById("umlDiagram");

        // Kennung für die gespeicherte Diagrammposition.
        this.classId =
            this.umlElement.getAttribute("data-class-id") ||
            "umlDiagram";

        // Gibt an, ob das Diagramm gerade gezogen wird.
        this.isDragging = false;

        // Aktuelle Maus- oder Touchposition.
        this.currentX = 0;
        this.currentY = 0;

        // Ausgangsposition beim Beginn des Ziehens.
        this.initialX = 0;
        this.initialY = 0;

        // Gespeicherte Verschiebung des Diagramms.
        this.xOffset = 0;
        this.yOffset = 0;

        // Ereignisse und gespeicherte Position laden.
        this.init();
    }


    // ==========================================
    // 1. EREIGNISSE INITIALISIEREN
    // ==========================================

    /**
     * Registriert die Maus- und Touchsteuerung.
     * Lädt außerdem die gespeicherte Diagrammposition.
     */
    init() {

        // Verschieben mit der Maus beginnen.
        this.umlElement.addEventListener("mousedown", (event) => {
            this.dragStart(event);
        });

        // Mausbewegung verfolgen.
        document.addEventListener("mousemove", (event) => {
            this.drag(event);
        });

        // Verschieben mit der Maus beenden.
        document.addEventListener("mouseup", () => {
            this.dragEnd();
        });

        // Verschieben durch Berührung beginnen.
        this.umlElement.addEventListener("touchstart", (event) => {
            this.dragStart(event);
        });

        // Touchbewegung verfolgen.
        document.addEventListener(
            "touchmove",
            (event) => {
                this.drag(event);
            },
            { passive: false }
        );

        // Berührung beenden.
        document.addEventListener("touchend", () => {
            this.dragEnd();
        });

        // Abgebrochene Berührung behandeln.
        document.addEventListener("touchcancel", () => {
            this.dragEnd();
        });

        // Zuletzt gespeicherte Position wiederherstellen.
        this.loadPosition();
    }


    // ==========================================
    // 2. VERSCHIEBEN STARTEN
    // ==========================================

    /**
     * Startet das Verschieben des UML-Diagramms.
     *
     * Parameter:
     * event: Maus- oder Touchereignis.
     *
     * Das Ziehen beginnt nur auf dem freien
     * Hintergrund des UML-Diagramms.
     */
    dragStart(event) {

        // Eingabefelder und andere Kind-Elemente
        // sollen nicht das Verschieben auslösen.
        if (event.target !== this.umlElement) {
            return;
        }

        // Position aus Maus- oder Touchereignis lesen.
        const pointer = event.touches
            ? event.touches[0]
            : event;

        // Vorhandene Randmarkierung entfernen.
        this.clearEdgeHover();

        // Ausgangsposition unter Berücksichtigung
        // der bisherigen Verschiebung berechnen.
        this.initialX = pointer.clientX - this.xOffset;
        this.initialY = pointer.clientY - this.yOffset;

        // Verschieben aktivieren.
        this.isDragging = true;

        // Mauszeiger während des Ziehens ändern.
        this.umlElement.style.cursor = "grabbing";
        this.umlElement.style.boxShadow =
            "0 0 0 rgba(0,0,0,0.3)";
        this.umlElement.style.transition =
            "box-shadow 0.2s ease";
    }


    // ==========================================
    // 3. UML-DIAGRAMM VERSCHIEBEN
    // ==========================================

    /**
     * Berechnet und aktualisiert die Diagrammposition.
     *
     * Parameter:
     * event: Aktuelles Maus- oder Touchereignis.
     */
    drag(event) {

        // Ohne aktiven Ziehvorgang nichts ändern.
        if (!this.isDragging) {
            return;
        }

        // Scrollen während des Ziehens verhindern.
        if (event.cancelable) {
            event.preventDefault();
        }

        // Aktuelle Zeigerposition ermitteln.
        const pointer = event.touches
            ? event.touches[0]
            : event;

        // Neue Verschiebung berechnen.
        this.currentX = pointer.clientX - this.initialX;
        this.currentY = pointer.clientY - this.initialY;

        // Neue Position merken.
        this.xOffset = this.currentX;
        this.yOffset = this.currentY;

        // Verschiebung auf das HTML-Element anwenden.
        this.setTranslate(this.currentX, this.currentY);
    }


    // ==========================================
    // 4. VERSCHIEBEN BEENDEN
    // ==========================================

    /**
     * Beendet den Ziehvorgang und speichert
     * die zuletzt erreichte Position.
     */
    dragEnd() {

        // Prüfen, ob überhaupt gezogen wurde.
        if (!this.isDragging) {
            return;
        }

        // Ziehvorgang beenden.
        this.isDragging = false;

        // Normale Darstellung wiederherstellen.
        this.umlElement.style.cursor = "grab";
        this.umlElement.style.boxShadow = "";

        // Position dauerhaft im Browser merken.
        this.savePosition();
    }


    // ==========================================
    // 5. DARSTELLUNG AKTUALISIEREN
    // ==========================================

    /**
     * Entfernt die optische Randmarkierung.
     */
    clearEdgeHover() {
        this.umlElement.classList.remove("edge-hover");
    }

    /**
     * Verschiebt das Diagramm über CSS.
     *
     * Parameter:
     * xPos (number): Horizontale Verschiebung in Pixeln.
     * yPos (number): Vertikale Verschiebung in Pixeln.
     */
    setTranslate(xPos, yPos) {
        this.umlElement.style.transform =
            `translate(${xPos}px, ${yPos}px)`;
    }


    // ==========================================
    // 6. POSITION SPEICHERN
    // ==========================================

    /**
     * Speichert die aktuelle Diagrammposition
     * im localStorage des Browsers.
     */
    savePosition() {

        // Sammlung gespeicherter Positionen.
        let positions = {};

        try {
            // Bereits gespeicherte Positionen lesen.
            const saved = JSON.parse(
                localStorage.getItem("umlPosition") || "{}"
            );

            // Nur gültige Objektdaten übernehmen.
            if (
                saved !== null &&
                typeof saved === "object" &&
                !Array.isArray(saved)
            ) {
                positions = saved;
            }

        } catch (error) {
            console.warn(
                "Gespeicherte UML-Position konnte nicht gelesen werden:",
                error
            );
        }

        // Position für dieses Diagramm speichern.
        positions[this.classId] = {
            x: this.currentX,
            y: this.currentY
        };

        // Positionen im Browser ablegen.
        localStorage.setItem(
            "umlPosition",
            JSON.stringify(positions)
        );
    }


    // ==========================================
    // 7. POSITION LADEN
    // ==========================================

    /**
     * Stellt die zuletzt gespeicherte Position
     * des UML-Diagramms wieder her.
     */
    loadPosition() {

        // Positionsdaten aus dem Browser lesen.
        const saved = localStorage.getItem("umlPosition");

        // Ohne gespeicherte Daten nichts ändern.
        if (!saved) {
            return;
        }

        try {
            const positions = JSON.parse(saved);

            // Ungültige Daten nicht verwenden.
            if (
                !positions ||
                typeof positions !== "object"
            ) {
                return;
            }

            // Aktuelle und ältere Speicherformate unterstützen.
            const position =
                positions[this.classId] ||
                positions["null"] ||
                positions;

            // Prüfen, ob die Koordinaten gültig sind.
            if (
                position &&
                Number.isFinite(position.x) &&
                Number.isFinite(position.y)
            ) {
                // Gespeicherte Werte übernehmen.
                this.xOffset = position.x;
                this.yOffset = position.y;

                this.currentX = position.x;
                this.currentY = position.y;

                // Diagramm an die gespeicherte Position setzen.
                this.setTranslate(
                    this.xOffset,
                    this.yOffset
                );
            }

        } catch (error) {
            console.warn(
                "Gespeicherte UML-Position konnte nicht geladen werden:",
                error
            );
        }
    }
}


// ==========================================
// 8. ANWENDUNG INITIALISIEREN
// ==========================================

// Gemeinsame Instanz der Verschiebesteuerung.
let umlDragger = null;

/**
 * Aktiviert die Verschiebefunktion.
 *
 * Die Rückgängig-Funktion wird unabhängig
 * davon durch Python aktiviert.
 */
function startDrag() {

    // UML-Diagramm im HTML suchen.
    const umlDiagramm = document.getElementById("umlDiagram");

    // Ohne Diagramm kann nichts verschoben werden.
    if (!umlDiagramm) {
        console.error("UML-Diagramm wurde nicht gefunden.");
        return;
    }

    // Verschiebesteuerung nur einmal erstellen.
    if (umlDragger) {
        return;
    }

    // Neue Instanz der vorhandenen Klasse erstellen.
    umlDragger = new UMLDragger();
}


// ==========================================
// 9. START NACH DEM LADEN DER HTML-SEITE
// ==========================================

// Prüfen, ob das HTML bereits geladen wurde.
if (document.readyState === "loading") {

    // Nach dem Laden die Verschiebefunktion starten.
    document.addEventListener(
        "DOMContentLoaded",
        startDrag
    );

} else {

    // HTML ist bereits geladen: direkt starten.
    startDrag();
}
