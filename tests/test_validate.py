import pytest

from flowmind.flow import Flow, Node, Branch
from flowmind.validate import validate, validate_strict, FlowValidationError


def test_unknown_entry():
    flow = Flow(name="x", entry="missing", nodes={})
    issues = validate(flow)
    assert any("entry" in i for i in issues)


def test_dangling_ref():
    flow = Flow(name="x", entry="a", nodes={
        "a": Node("a", "noop", next="b")
    })
    assert any("unknown id 'b'" in i for i in validate(flow))


def test_unreachable():
    flow = Flow(name="x", entry="a", nodes={
        "a": Node("a", "noop"),
        "b": Node("b", "noop"),
    })
    assert any("unreachable" in i for i in validate(flow))


def test_strict_raises():
    flow = Flow(name="x", entry="missing", nodes={})
    with pytest.raises(FlowValidationError):
        validate_strict(flow)
