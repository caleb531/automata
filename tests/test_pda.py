"""Classes and functions for testing the behavior of PDAs."""

import tempfile
import unittest

from automata.pda.dpda import DPDA
from automata.pda.npda import NPDA
from automata.pda.pda import PDA
from tests.optional import VISUAL_OK, VISUAL_SKIP_REASON


class TestPDA(unittest.TestCase):
    """A test class for testing all pushdown automata."""

    dpda: DPDA
    npda: NPDA

    temp_dir_path = tempfile.gettempdir()

    def setUp(self) -> None:
        """Reset test automata before every test function."""
        # DPDA which which matches zero or more 'a's, followed by the same
        # number of 'b's (accepting by final state)
        self.dpda = DPDA(
            states={"q0", "q1", "q2", "q3"},
            input_symbols={"a", "b"},
            stack_symbols={"0", "1"},
            transitions={
                "q0": {"a": {"0": ("q1", ("1", "0"))}},
                "q1": {"a": {"1": ("q1", ("1", "1"))}, "b": {"1": ("q2", "")}},
                "q2": {"b": {"1": ("q2", "")}, "": {"0": ("q3", ("0",))}},
            },
            initial_state="q0",
            initial_stack_symbol="0",
            final_states={"q3"},
            acceptance_mode="final_state",
        )

        # NPDA which matches palindromes consisting of 'a's and 'b's
        # (accepting by final state)
        # q0 reads the first half of the word, q1 the other half, q2 accepts.
        # But we have to guess when to switch.
        self.npda = NPDA(
            states={"q0", "q1", "q2"},
            input_symbols={"a", "b"},
            stack_symbols={"A", "B", "#"},
            transitions={
                "q0": {
                    "": {
                        "#": {("q2", "#")},
                    },
                    "a": {
                        "#": {("q0", ("A", "#"))},
                        "A": {
                            ("q0", ("A", "A")),
                            ("q1", ""),
                        },
                        "B": {("q0", ("A", "B"))},
                    },
                    "b": {
                        "#": {("q0", ("B", "#"))},
                        "A": {("q0", ("B", "A"))},
                        "B": {
                            ("q0", ("B", "B")),
                            ("q1", ""),
                        },
                    },
                },
                "q1": {
                    "": {"#": {("q2", "#")}},
                    "a": {"A": {("q1", "")}},
                    "b": {"B": {("q1", "")}},
                },
            },
            initial_state="q0",
            initial_stack_symbol="#",
            final_states={"q2"},
            acceptance_mode="final_state",
        )


@unittest.skipIf(not VISUAL_OK, VISUAL_SKIP_REASON)
class TestPDAStackDiagram(unittest.TestCase):
    def test_initial_stack_without_transitions(self) -> None:
        """An immediately accepted word has one stack snapshot and no moves."""
        for cls, move in ((DPDA, ("q1", ("Z",))), (NPDA, {("q1", ("Z",))})):
            with self.subTest(machine=cls.__name__):
                machine = cls(
                    states={"q0", "q1"},
                    input_symbols={"a"},
                    stack_symbols={"Z"},
                    transitions={"q0": {"": {"Z": move}}},
                    initial_state="q0",
                    initial_stack_symbol="Z",
                    final_states={"q0"},
                    acceptance_mode="final_state",
                )
                graph = machine.show_diagram("", with_machine=False)
                self.assertEqual(
                    [node.attr["label"] for node in graph.nodes()], [" | Z"]
                )
                self.assertEqual(len(graph.edges()), 0)


class TestPDAAbstract(unittest.TestCase):
    def test_abstract_methods_not_implemented(self) -> None:
        """Should raise NotImplementedError when calling abstract methods."""
        abstract_methods = {
            "iter_transitions": (PDA,),
            "_get_input_path": (PDA, ""),
        }
        for method_name, method_args in abstract_methods.items():
            with self.assertRaises(NotImplementedError):
                getattr(PDA, method_name)(*method_args)
