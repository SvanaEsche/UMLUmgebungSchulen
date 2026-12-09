"""
Tests for the Python code block.

Part 1 (A1): code generator – which code is produced from the UML model.
Part 2 (A6): editable code block – typing, reset button, UML changes,
             undo, lock, keyboard handling and scrolling.

Run from the project folder:
    .venv/Scripts/python -m pytest tests -v
"""

import types

import pytest

from app import code_editor, history, state
from app.code_generator import build_python_source, generateCode, getValueForType


# ==========================================
# Helpers
# ==========================================

def lines():
    """Generated code as a list of lines without indentation."""
    return [line.strip() for line in build_python_source().split("\n")]


def method(method_id, text, access=""):
    return {"id": method_id, "methode": text, "access": access}


def constructor(text="c __init__()", auto=True):
    return {"id": 1, "methode": text, "access": "", "auto": auto}


def type_text(editor, text):
    """Simulates typing: the browser changes the value, then fires 'input'."""
    editor.value = text
    editor.listeners["input"]()


def press(editor, key, shift=False, ctrl=False):
    """Simulates a keydown event; returns True if the default was prevented."""
    prevented = []
    event = types.SimpleNamespace(
        key=key,
        shiftKey=shift,
        ctrlKey=ctrl,
        metaKey=False,
        altKey=False,
        preventDefault=lambda: prevented.append(True),
    )
    editor.listeners["keydown"](event)
    return bool(prevented)


def change_uml_class_name(new_name):
    """Changes the UML model the same way main.py does: save undo step, then regenerate."""
    before = history.zustand_merken()
    state.umlClasses[0]["name"] = new_name
    history.aenderung_speichern(before, "klassenname:1")
    generateCode()


# ==========================================
# Part 1 (A1) – Code generator
# ==========================================

class TestCodeGenerator:

    @pytest.mark.parametrize("attributes, methods", [
        ([], [constructor()]),
        ([], [constructor(auto=False)]),
        ([], []),
        ([("farbe:str", "-"), ("km", "+")], [constructor("c __init__(farbe:str, km)")]),
        ([("x", "+")], [constructor(auto=False)]),
        ([("farbe:str", "-")], [constructor(), method(2, "get_farbe():str"), method(3, "set_farbe(farbe:str)")]),
        ([("km:int", "")], [constructor(), method(2, "set_km()")]),
        ([], [constructor(), method(2, "set_gibtsnicht()")]),
        ([], [constructor(), method(2, "fahren(kmh : int):bool", "-"), method(3, "hupen()", "#")]),
    ])
    def test_u_gen_01_valid_python(self, make_model, attributes, methods):
        make_model(attributes, methods, name="Auto")
        compile(build_python_source(), "<test>", "exec")

    def test_u_gen_02_empty_class_name_is_placeholder(self, make_model):
        # Intended: learners see the structure even before naming the class.
        make_model(name="")
        assert build_python_source().startswith("class :")

    @pytest.mark.parametrize("access, expected", [
        ("-", "self.__farbe: str = farbe"),
        ("#", "self._farbe: str = farbe"),
        ("+", "self.farbe: str = farbe"),
        ("", "self.farbe: str = farbe"),
    ])
    def test_u_gen_03_to_05_attribute_access(self, make_model, access, expected):
        make_model([("farbe:str", access)])
        assert expected in lines()

    def test_u_gen_06_prefix_not_carried_over(self, make_model):
        make_model([("a:int", "-"), ("b:int", "+")])
        assert "self.b: int = b" in lines()

    def test_u_gen_07_attribute_without_type(self, make_model):
        make_model([("km", "")])
        assert "self.km = km" in lines()

    def test_u_gen_08_auto_constructor(self, make_model):
        make_model([("farbe:str", ""), ("km:int", "")],
                   [constructor("c __init__(farbe:str, km:int)")])
        assert "def __init__(self, farbe:str, km:int):" in lines()

    def test_u_gen_09_empty_manual_constructor_uses_defaults(self, make_model):
        make_model([("farbe:str", ""), ("km:int", "")], [constructor(auto=False)])
        code = lines()
        assert 'self.farbe: str = ""' in code
        assert "self.km: int = 0" in code

    def test_u_gen_10_constructor_without_body(self, make_model):
        make_model([], [constructor(auto=False)])
        assert lines()[1:3] == ["def __init__(self):", "pass"]

    def test_u_gen_11_empty_class(self, make_model):
        make_model([], [])
        assert lines()[:2] == ["class ClassName:", "pass"]

    def test_u_gen_12_getter(self, make_model):
        make_model([("farbe:str", "-")], [constructor(), method(2, "get_farbe():str")])
        code = lines()
        start = code.index("def get_farbe(self) -> str:")
        assert code[start + 1] == "return self.__farbe"

    def test_u_gen_13_setter_with_parameter(self, make_model):
        make_model([("farbe:str", "-")], [constructor(), method(2, "set_farbe(farbe:str)")])
        assert "self.__farbe = farbe" in lines()

    def test_u_gen_14_setter_without_parameter(self, make_model):
        make_model([("km:int", "")], [constructor(), method(2, "set_km()")])
        assert "self.km = 0" in lines()

    def test_u_gen_15_setter_without_attribute(self, make_model):
        make_model([], [constructor(), method(2, "set_gibtsnicht()")])
        code = lines()
        start = code.index("# !! keine Attribute / Parameter")
        assert code[start + 1] == "pass"

    def test_u_gen_16_return_type(self, make_model):
        make_model([], [constructor(), method(2, "fahren(kmh:int):bool")])
        code = lines()
        start = code.index("def fahren(self, kmh:int) -> bool:")
        assert code[start + 1] == "return True"

    def test_u_gen_17_parameters_normalized(self, make_model):
        make_model([], [constructor(), method(2, "fahren(kmh : int)")])
        assert "def fahren(self, kmh:int):" in lines()

    def test_u_gen_18_method_without_return_type(self, make_model):
        make_model([], [constructor(), method(2, "hupen()")])
        code = lines()
        assert code[code.index("def hupen(self):") + 1] == "pass"

    @pytest.mark.parametrize("access, expected", [
        ("-", "def __hupen(self):"),
        ("#", "def _hupen(self):"),
    ])
    def test_u_gen_19_method_access(self, make_model, access, expected):
        make_model([], [constructor(), method(2, "hupen()", access)])
        assert expected in lines()

    def test_u_gen_20_empty_method_skipped(self, make_model):
        make_model([], [constructor(), method(2, "")])
        assert sum(line.startswith("def ") for line in lines()) == 1

    def test_u_gen_21_constructor_first(self, make_model):
        make_model([], [method(2, "hupen()"), {**constructor(), "id": 3}])
        defs = [line for line in lines() if line.startswith("def ")]
        assert defs[0] == "def __init__(self):"

    @pytest.mark.parametrize("type_name, expected", [
        ("str", '""'), ("String", '""'), ("int", "0"), ("Integer", "0"),
        ("float", "0.0"), ("bool", "True"), ("list", "[]"),
        ("dict", "{}"), ("tuple", "()"), ("Unbekannt", "None"),
    ])
    def test_u_gen_22_default_values(self, type_name, expected):
        assert getValueForType(type_name) == expected


# ==========================================
# Part 2 (A6) – Editable code block
# ==========================================

class TestHighlighting:

    def test_u_ed_01_html_is_escaped(self):
        html = code_editor.highlight_line('x = "<b>"  # <script>')
        assert "<b>" not in html and "<script>" not in html
        assert "&lt;b&gt;" in html

    def test_u_ed_02_highlight_classes(self):
        html = code_editor.highlight_line("    def f(self): return self.__x  # comment")
        for css_class in ["code-keyword", "code-function", "code-attribute", "code-comment"]:
            assert css_class in html

    def test_u_ed_03_class_name_and_warning(self):
        assert "code-class" in code_editor.highlight_line("class Auto:")
        assert "code-warning" in code_editor.highlight_line("# !! hint")

    def test_u_ed_04_one_div_per_line(self):
        html = code_editor.highlight_python("a\nb\nc\n")
        assert html.count('<div class="code-line">') == 4


class TestTypingAndReset:

    def test_u_ed_05_initial_state(self, code_block):
        generateCode()
        assert code_block.editor.value == build_python_source()
        assert "code-keyword" in code_block.display.innerHTML
        assert code_block.reset_button.hidden
        assert not state.codeManuellBearbeitet

    def test_u_ed_06_typing_marks_code_as_edited(self, code_block):
        generateCode()
        type_text(code_block.editor, code_block.editor.value + "print('hi')")

        assert state.codeManuellBearbeitet
        assert state.pythonCode.endswith("print('hi')")
        assert "print" in code_block.display.innerHTML
        assert not code_block.reset_button.hidden

    def test_typing_same_text_creates_no_undo_step(self, code_block):
        generateCode()
        type_text(code_block.editor, code_block.editor.value)
        assert history._verlauf == []

    def test_u_ed_07_uml_change_resets_typed_code(self, code_block):
        generateCode()
        type_text(code_block.editor, code_block.editor.value + "print('hi')")

        change_uml_class_name("Bus")

        assert "print('hi')" not in code_block.editor.value
        assert code_block.editor.value.startswith("class Bus:")
        assert not state.codeManuellBearbeitet
        assert code_block.reset_button.hidden

    def test_u_ed_08_undo_restores_typed_code(self, code_block):
        generateCode()
        typed = code_block.editor.value + "print('hi')"
        type_text(code_block.editor, typed)
        change_uml_class_name("Bus")

        history.rueckgaengig()

        assert code_block.editor.value == typed
        assert state.codeManuellBearbeitet
        assert not code_block.reset_button.hidden

    def test_undo_typing_restores_generated_code(self, code_block):
        generateCode()
        generated = code_block.editor.value
        type_text(code_block.editor, generated + "print('hi')")

        history.rueckgaengig()

        assert code_block.editor.value == generated
        assert not state.codeManuellBearbeitet
        assert code_block.reset_button.hidden

    def test_fast_typing_is_one_undo_step(self, code_block, monkeypatch):
        generateCode()
        clock = iter([10.0, 10.5, 11.0])
        monkeypatch.setattr(history, "monotonic", lambda: next(clock))

        for text in ["a", "ab", "abc"]:
            type_text(code_block.editor, text)

        assert len(history._verlauf) == 1

    def test_u_ed_09_reset_button_restores_generated_code(self, code_block):
        # conftest: window.confirm raises, so this also checks "no dialog".
        generateCode()
        generated = code_block.editor.value
        type_text(code_block.editor, "x = 1")

        code_block.reset_button.listeners["click"]()

        assert code_block.editor.value == generated
        assert not state.codeManuellBearbeitet
        assert code_block.reset_button.hidden

    def test_reset_can_be_undone(self, code_block):
        generateCode()
        type_text(code_block.editor, "x = 1")
        code_block.reset_button.listeners["click"]()

        history.rueckgaengig()

        assert code_block.editor.value == "x = 1"
        assert state.codeManuellBearbeitet


class TestLock:

    def test_u_ed_10_lock_makes_code_read_only(self, code_block):
        code_editor.bearbeitung_setzen(False)
        assert code_block.editor.readOnly
        assert code_block.reset_button.disabled

        code_editor.bearbeitung_setzen(True)
        assert not code_block.editor.readOnly
        assert not code_block.reset_button.disabled

    def test_u_ed_11_reset_ignored_when_locked(self, code_block):
        generateCode()
        type_text(code_block.editor, "x = 1")
        state.bearbeitungAktiv = False

        code_block.reset_button.listeners["click"]()

        assert code_block.editor.value == "x = 1"
        assert state.codeManuellBearbeitet


class TestKeyboard:

    def test_tab_inserts_four_spaces(self, code_block):
        code_block.editor.place_cursor(0)
        assert press(code_block.editor, "Tab")
        assert code_block.editor.value == "    "
        assert state.codeManuellBearbeitet

    def test_shift_tab_removes_four_spaces(self, code_block):
        code_block.editor.value = "        pass"
        code_block.editor.place_cursor(-1)

        assert press(code_block.editor, "Tab", shift=True)

        assert code_block.editor.value == "    pass"
        assert code_block.editor.selectionStart == len("    pass")

    def test_enter_after_colon_indents_further(self, code_block):
        code_block.editor.value = "    def f(self):"
        code_block.editor.place_cursor(-1)

        assert press(code_block.editor, "Enter")

        assert code_block.editor.value == "    def f(self):\n        "

    def test_enter_keeps_indentation(self, code_block):
        code_block.editor.value = "        x = 1"
        code_block.editor.place_cursor(-1)

        press(code_block.editor, "Enter")

        assert code_block.editor.value == "        x = 1\n        "

    def test_keys_ignored_when_locked(self, code_block):
        code_editor.bearbeitung_setzen(False)
        code_block.editor.place_cursor(0)

        assert not press(code_block.editor, "Tab")
        assert code_block.editor.value == ""

    def test_shortcuts_with_ctrl_are_not_handled(self, code_block):
        code_block.editor.place_cursor(0)
        assert not press(code_block.editor, "Enter", ctrl=True)
        assert code_block.editor.value == ""


class TestScrolling:

    @pytest.fixture
    def scroll_area(self):
        from conftest import Element, document
        area = Element("scrollArea")
        area.clientHeight = 200
        document.scroll_area = area
        return area

    def test_scrolls_down_to_cursor(self, code_block, scroll_area):
        # 30 line breaks: cursor in line 31 -> top 15 + 30 * 18 = 555, bottom 573
        type_text(code_block.editor, "\n" * 30)
        code_block.editor.place_cursor(-1)

        code_editor._cursor_sichtbar_halten()

        assert scroll_area.scrollTop == 573 + 15 - 200

    def test_scrolls_up_to_cursor(self, code_block, scroll_area):
        scroll_area.scrollTop = 1000
        type_text(code_block.editor, "x\n" * 60)
        code_block.editor.place_cursor(0)

        code_editor._cursor_sichtbar_halten()

        assert scroll_area.scrollTop == 15

    def test_no_scroll_when_cursor_visible(self, code_block, scroll_area):
        type_text(code_block.editor, "x\ny")
        code_block.editor.place_cursor(0)

        code_editor._cursor_sichtbar_halten()

        assert scroll_area.scrollTop == 0
