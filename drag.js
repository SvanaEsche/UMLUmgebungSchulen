
class UMLDragger {
    constructor() {
        // HTML-Element des UML-Diagramms und Speicherschlüssel
        this.umlElement = document.getElementById("umlDiagram");
        this.classId = this.umlElement.getAttribute("data-class-id") || "umlDiagram";

        // Zustand des aktuellen Drag-Vorgangs
        this.isDragging = false;

        // Aktuelle und ursprüngliche Maus- bzw. Touchposition
        this.currentX = 0;
        this.currentY = 0;
        this.initialX = 0;
        this.initialY = 0;

        // Verschiebung des UML-Diagramms
        this.xOffset = 0;
        this.yOffset = 0;

        this.init();
    }


    // ==========================================
    // Ereignisse initialisieren
    // ==========================================

    // Registriert Maus- und Touchereignisse und lädt die gespeicherte Position
    init() {
        // Maussteuerung
        this.umlElement.addEventListener("mousedown", (event) => {
            this.dragStart(event);
        });

        document.addEventListener("mousemove", (event) => {
            this.drag(event);
        });

        document.addEventListener("mouseup", () => {
            this.dragEnd();
        });

        // Touchsteuerung für Smartphones und Tablets
        this.umlElement.addEventListener("touchstart", (event) => {
            this.dragStart(event);
        });

        document.addEventListener("touchmove", (event) => {
            this.drag(event);
        }, { passive: false });

        document.addEventListener("touchend", () => {
            this.dragEnd();
        });

        document.addEventListener("touchcancel", () => {
            this.dragEnd();
        });

        // Gespeicherte Diagrammposition beim Start wiederherstellen
        this.loadPosition();
    }


    // ==========================================
    // UML-Diagramm verschieben
    // ==========================================

    // Startet das Ziehen nur auf dem freien Hintergrund des UML-Diagramms
    dragStart(event) {
        if (event.target !== this.umlElement) {
            return;
        }

        const pointer = event.touches
            ? event.touches[0]
            : event;

        this.clearEdgeHover();

        this.initialX = pointer.clientX - this.xOffset;
        this.initialY = pointer.clientY - this.yOffset;
        this.isDragging = true;

        this.umlElement.style.cursor = "grabbing";
        this.umlElement.style.boxShadow = "0 0 0 rgba(0,0,0,0.3)";
        this.umlElement.style.transition = "box-shadow 0.2s ease";
    }


    // Berechnet beim Ziehen die neue Position des Diagramms
    drag(event) {
        if (!this.isDragging) {
            return;
        }

        // Verhindert das Scrollen der Seite während des Ziehens
        if (event.cancelable) {
            event.preventDefault();
        }

        const pointer = event.touches
            ? event.touches[0]
            : event;

        this.currentX = pointer.clientX - this.initialX;
        this.currentY = pointer.clientY - this.initialY;

        this.xOffset = this.currentX;
        this.yOffset = this.currentY;

        this.setTranslate(this.currentX, this.currentY);
    }


    // Beendet den Drag-Vorgang und speichert die neue Position
    dragEnd() {
        if (!this.isDragging) {
            return;
        }

        this.isDragging = false;

        this.umlElement.style.cursor = "grab";
        this.umlElement.style.boxShadow = "";

        this.savePosition();
    }


    // Entfernt die optische Markierung des Diagrammrandes
    clearEdgeHover() {
        this.umlElement.classList.remove("edge-hover");
    }


    // Wendet die Verschiebung über CSS auf das UML-Diagramm an
    setTranslate(xPos, yPos) {
        this.umlElement.style.transform =
            `translate(${xPos}px, ${yPos}px)`;
    }


    // ==========================================
    // Position speichern und laden
    // ==========================================

    // Speichert die aktuelle Diagrammposition im localStorage
    savePosition() {
        let positions = {};

        try {
            const saved = JSON.parse(
                localStorage.getItem("umlPosition") || "{}"
            );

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

        positions[this.classId] = {
            x: this.currentX,
            y: this.currentY
        };

        localStorage.setItem(
            "umlPosition",
            JSON.stringify(positions)
        );
    }


    // Stellt die zuletzt gespeicherte Diagrammposition wieder her
    loadPosition() {
        const saved = localStorage.getItem("umlPosition");

        if (!saved) {
            return;
        }

        try {
            const positions = JSON.parse(saved);

            if (!positions || typeof positions !== "object") {
                return;
            }

            // Auch Positionen aus der bisherigen Speicherstruktur unterstützen
            const position =
                positions[this.classId] ||
                positions["null"] ||
                positions;

            if (
                position &&
                Number.isFinite(position.x) &&
                Number.isFinite(position.y)
            ) {
                this.xOffset = position.x;
                this.yOffset = position.y;

                this.currentX = position.x;
                this.currentY = position.y;

                this.setTranslate(this.xOffset, this.yOffset);
            }
        } catch (error) {
            console.warn(
                "Gespeicherte UML-Position konnte nicht geladen werden:",
                error
            );
        }
    }


    // ==========================================
    // Position zurücksetzen
    // ==========================================

    // Setzt das Diagramm auf seine ursprüngliche Position zurück
    resetPosition() {
        this.isDragging = false;

        this.currentX = 0;
        this.currentY = 0;
        this.initialX = 0;
        this.initialY = 0;
        this.xOffset = 0;
        this.yOffset = 0;

        this.setTranslate(0, 0);

        // Gespeicherte Position dauerhaft entfernen
        localStorage.removeItem("umlPosition");
    }
}


// ==========================================
// Anwendung initialisieren
// ==========================================

// Gemeinsame Instanz für Drag & Drop und den Reset-Button
let umlDragger = null;


// Verbindet den Reset-Button mit der Positionsverwaltung
function addResetButton() {
    const resetBtn = document.getElementById("resetSvg");

    if (!resetBtn) {
        return;
    }

    resetBtn.addEventListener("click", () => {
        if (umlDragger) {
            umlDragger.resetPosition();
        }
    });
}


// Startet die Drag-Funktion, sobald die HTML-Seite geladen ist
document.addEventListener("DOMContentLoaded", () => {
    if (!document.getElementById("umlDiagram")) {
        return;
    }

    umlDragger = new UMLDragger();
    addResetButton();
});

