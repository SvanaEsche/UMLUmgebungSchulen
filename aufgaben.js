/*
 * Texteditor für die Aufgabenstellung.
 *
 * JavaScript:
 * - Fett, Kursiv, Unterstreichen
 * - Textfarbe
 * - Schreibfenster anzeigen
 *
 * Python verwaltet Titel und Beschreibung.
 */

(() => {
    "use strict";

    /** Verbindet die statischen Editorfelder und veröffentlicht die Schnittstelle für Python. */
    function init() {

        const el = (id) => document.getElementById(id);

        const dialog = el("taskDialog");
        const editor = el("taskDescriptionEditor");
        const titleInput = el("taskTitleInput");
        const titleView = el("taskTitle");
        const descriptionView = el("taskDescription");
        const dialogTitle = el("taskDialogTitle");
        const textColor = el("taskTextColor");

        if ([
            dialog,
            editor,
            titleInput,
            titleView,
            descriptionView,
            dialogTitle,
            textColor
        ].some((element) => !element)) {
            console.error(
                "Aufgaben-Editor: HTML-Element fehlt. Bitte IDs prüfen."
            );
            return;
        }

        // ==========================================
        // TEXTAUSWAHL MERKEN
        // ==========================================

        // Letzte Auswahl (Range oder null). Formatierbuttons nutzen sie nach einem Fokuswechsel.
        let selectedRange = null;

        document.addEventListener("selectionchange", () => {
            const selection = window.getSelection();

            if (!selection || !selection.rangeCount) {
                return;
            }

            const range = selection.getRangeAt(0);

            if (
                editor.contains(range.commonAncestorContainer)
            ) {
                selectedRange = range.cloneRange();
            }
        });

        // ==========================================
        // TEXT FORMATIEREN
        // ==========================================

        /** Wendet den Browserbefehl command mit optionalem Farbwert value auf die gemerkte Auswahl an. */
        function format(command, value = null) {
            editor.focus();

            if (
                selectedRange &&
                editor.contains(
                    selectedRange.commonAncestorContainer
                )
            ) {
                const selection = window.getSelection();

                selection.removeAllRanges();
                selection.addRange(selectedRange);
            }

            document.execCommand(
                command,
                false,
                value
            );
        }

        // B = Fett
        // I = Kursiv
        // U = Unterstreichen

        dialog.querySelectorAll(
            ".task-format-btn[data-command]"
        ).forEach((button) => {

            button.addEventListener(
                "mousedown",
                (event) => event.preventDefault()
            );

            button.addEventListener("click", () => {
                format(button.dataset.command);
            });
        });

        // ==========================================
        // TEXTFARBE
        // ==========================================

        textColor.addEventListener("input", () => {
            format("foreColor", textColor.value);
        });

        // ==========================================
        // TEXT EINFÜGEN
        // ==========================================

        editor.addEventListener("paste", (event) => {
            event.preventDefault();

            const text = event.clipboardData.getData(
                "text/plain"
            );

            document.execCommand(
                "insertText",
                false,
                text
            );
        });

        // ==========================================
        // ERLAUBTE TEXTFORMATIERUNGEN
        // ==========================================

        /** Erzeugt aus dem HTML-Text eine bereinigte Zeichenkette für Anzeige und Speicherung. */
        function clean(html) {

            const template = document.createElement(
                "template"
            );

            template.innerHTML = html;

            const allowed = new Set([
                "B", "STRONG",
                "I", "EM",
                "U", "BR",
                "P", "DIV",
                "SPAN", "FONT",
                "UL", "OL", "LI"
            ]);

            const blocked = new Set([
                "SCRIPT", "STYLE",
                "IFRAME", "OBJECT",
                "SVG", "MATH",
                "FORM", "INPUT",
                "BUTTON", "LINK", "META"
            ]);

            /** Kopiert den DOM-Knoten node mit erlaubten Stilen in einen neuen Knoten oder ein Fragment. */
            function copy(node) {

                if (node.nodeType === Node.TEXT_NODE) {
                    return document.createTextNode(
                        node.textContent
                    );
                }

                if (
                    node.nodeType !== Node.ELEMENT_NODE ||
                    blocked.has(node.tagName)
                ) {
                    return document.createDocumentFragment();
                }

                const result = allowed.has(node.tagName)
                    ? document.createElement(
                        node.tagName.toLowerCase()
                    )
                    : document.createDocumentFragment();

                if (
                    result.nodeType === Node.ELEMENT_NODE
                ) {

                    // Farbe aus FONT-Elementen übernehmen.
                    if (node.tagName === "FONT") {
                        const color =
                            node.getAttribute("color") || "";

                        if (CSS.supports("color", color)) {
                            result.setAttribute(
                                "color",
                                color
                            );
                        }
                    }

                    // Nur erlaubte Textstile übernehmen.
                    for (const property of [
                        "color",
                        "fontWeight",
                        "fontStyle",
                        "textDecoration"
                    ]) {
                        const value = node.style[property];

                        const cssName = property.replace(
                            /[A-Z]/g,
                            (letter) =>
                                "-" + letter.toLowerCase()
                        );

                        if (
                            value &&
                            CSS.supports(cssName, value)
                        ) {
                            result.style[property] = value;
                        }
                    }
                }

                node.childNodes.forEach((child) => {
                    result.appendChild(copy(child));
                });

                return result;
            }

            const output = document.createElement("div");

            template.content.childNodes.forEach((node) => {
                output.appendChild(copy(node));
            });

            return output.innerHTML;
        }

        // ==========================================
        // VERBINDUNG ZUR PYTHON-AUFGABENVERWALTUNG
        // ==========================================

        window.taskEditorUI = {
            // Python öffnet das Aufgabenfenster.
            open(title, html) {
                selectedRange = null;

                dialogTitle.textContent =
                    "Aufgabe schreiben";

                titleInput.value = title;
                editor.innerHTML = clean(html);

                textColor.value = "#000000";

                dialog.showModal();
                titleInput.focus();
            },

            // Python liest den Titel.
            getTitle() {
                return titleInput.value.trim();
            },

            // Python liest die formatierte Beschreibung.
            getDescription() {
                return clean(editor.innerHTML);
            },

            // Python prüft, ob Text eingegeben wurde.
            getPlainText() {
                return editor.textContent.trim();
            },

            // Python aktualisiert die Aufgabenanzeige.
            render(title, html) {
                titleView.textContent = title;

                descriptionView.innerHTML = clean(html);
            },

            // Python schließt das Fenster.
            close() {
                dialog.close();
            }
        };
    }

    // ==========================================
    // START
    // ==========================================

    if (document.readyState === "loading") {
        document.addEventListener(
            "DOMContentLoaded",
            init
        );
    } else {
        init();
    }

})();
