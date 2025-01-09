"""Tests for runtime + built-in steps."""
from pathlib import Path

import pytest

from flowmind import load_flow, Runtime, State


HERE = Path(__file__).parent.parent / "examples"


def test_hello_flow_runs():
    flow = load_flow(HERE / "hello.yaml")
    rt = Runtime(flow)
    state = rt.run()
    assert state["greeting"] == "hello"
    assert state["who"] == "world"
    assert state["total_chars"] == len("hello") + len("world")


def test_branching_picks_mid(capsys):
    flow = load_flow(HERE / "branching.yaml")
    rt = Runtime(flow)
    rt.run()
    captured = capsys.readouterr()
    assert "mid" in captured.out


def test_checkpoint_resume(tmp_path):
    flow = load_flow(HERE / "hello.yaml")
    cp = tmp_path / "cp"
    rt = Runtime(flow, checkpoint_dir=cp)
    rt.run()
    saved = cp / "hello.state.json"
    assert saved.exists()

    s = State.load(saved)
    assert s["_last_node"] == "done"


def test_on_error_routes():
    from flowmind import Flow
    from flowmind.flow import Node
    from flowmind.registry import register, Step

    @register("explode_once_only_for_test")
    class _Boom(Step):
        def run(self, state):
            raise RuntimeError("bang")

    flow = Flow(
        name="t", entry="a",
        nodes={
            "a": Node(id="a", step="explode_once_only_for_test", on_error="b"),
            "b": Node(id="b", step="set", args={"recovered": True}),
        },
    )
    state = Runtime(flow).run()
    assert state["recovered"] is True
