"""
Shared pytest setup for the code block tests.

The app runs in the browser (PyScript), so `js` and `pyodide.ffi` do not
exist in normal Python. They are replaced by small stubs here, before any
app module is imported.
"""

import sys
import types
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


# ==========================================
# Browser stubs
# ==========================================

class Element:
    """Minimal HTML element / textarea with the properties the app uses."""

    def __init__(self, element_id):
        self.id = element_id
        self.value = ""
        self.innerHTML = ""
        self.hidden = False
        self.disabled = False
        self.readOnly = False
        self.selectionStart = 0
        self.selectionEnd = 0
        self.scrollTop = 0
        self.clientHeight = 0
        self.listeners = {}

    def addEventListener(self, name, handler):
        self.listeners[name] = handler

    # Textarea API used by the Tab/Enter handling
    def setSelectionRange(self, start, end):
        self.selectionStart = start
        self.selectionEnd = end

    def setRangeText(self, text, start, end, mode="preserve"):
        self.value = self.value[:start] + text + self.value[end:]
        self.selectionStart = self.selectionEnd = start + len(text)

    def place_cursor(self, position):
        """Test helper: put the cursor at a position (end if negative)."""
        if position < 0:
            position = len(self.value)
        self.setSelectionRange(position, position)


class Document:
    readyState = "complete"

    def __init__(self):
        self.elements = {}
        self.scroll_area = None

    def getElementById(self, element_id):
        return self.elements.setdefault(element_id, Element(element_id))

    def execCommand(self, *args):
        # Not available outside the browser: the app falls back to setRangeText
        return False

    def querySelector(self, selector):
        return self.scroll_area

    def __getattr__(self, name):
        return lambda *args, **kwargs: None


class Anything:
    """Placeholder for browser objects that are only imported."""

    def __getattr__(self, name):
        return Anything()

    def __call__(self, *args, **kwargs):
        return Anything()


def _confirm(text):
    raise AssertionError("No confirmation dialog expected")


document = Document()
js = types.ModuleType("js")
js.document = document
js.window = types.SimpleNamespace(
    confirm=_confirm,
    alert=lambda text: None,
    taskEditorUI=types.SimpleNamespace(render=lambda *args: None),
    getComputedStyle=lambda element: types.SimpleNamespace(
        lineHeight="18px", paddingTop="15px"
    ),
)
for _name in ["localStorage", "navigator", "FileReader", "Blob", "URL", "Object"]:
    setattr(js, _name, Anything())
sys.modules["js"] = js

ffi = types.ModuleType("pyodide.ffi")
ffi.create_proxy = lambda handler: handler
ffi.to_js = lambda value, **kwargs: value
sys.modules["pyodide"] = types.ModuleType("pyodide")
sys.modules["pyodide.ffi"] = ffi


# ==========================================
# App modules (after the stubs)
# ==========================================

from app import code_editor, history, state, uml_view  # noqa: E402

# Redrawing the UML diagram needs a real browser.
uml_view.renderUmlDiagram = lambda *args: None
uml_view.ansichtModus = lambda *args: None
uml_view.updateGetterSetterButtons = lambda *args: None


# ==========================================
# Fixtures
# ==========================================

@pytest.fixture(autouse=True)
def fresh_state():
    """Resets model, code block state, undo history and DOM before each test."""
    state.umlClasses[:] = [{
        "id": 1,
        "name": "",
        "attributes": [],
        "methods": [
            {"id": 1, "methode": "c __init__()", "access": "", "auto": True}
        ],
    }]
    state.nextAttributeId = 1
    state.nextMethodId = 2
    state.bearbeitungAktiv = True
    state.pythonCode = ""
    state.codeManuellBearbeitet = False

    history._verlauf.clear()
    history._letzte_gruppe = None
    history._letzte_zeit = 0.0

    code_editor._letzter_text = ""

    document.elements.clear()
    document.scroll_area = None
    yield


@pytest.fixture
def make_model():
    """Returns a function that sets state to one class."""

    def _make(attributes=(), methods=None, name="ClassName"):
        state.umlClasses[:] = [{
            "id": 1,
            "name": name,
            "attributes": [
                {"id": i + 1, "attr": text, "access": access}
                for i, (text, access) in enumerate(attributes)
            ],
            "methods": methods if methods is not None else [
                {"id": 1, "methode": "c __init__()", "access": "", "auto": True}
            ],
        }]
        return state.umlClasses[0]

    return _make


@pytest.fixture
def code_block():
    """Connects the code block and returns its DOM elements."""
    code_editor.configure_code_editor()
    return types.SimpleNamespace(
        editor=document.getElementById("codeEditor"),
        display=document.getElementById("codeContainer"),
        reset_button=document.getElementById("regenerateCodeBtn"),
    )
