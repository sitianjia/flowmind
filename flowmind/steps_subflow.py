"""A step that runs another Flow inline.

Useful for reusable mini-flows; the sub-flow gets its own State derived
from the parent.
"""
from __future__ import annotations

from typing import Any

from .flow import load_flow
from .registry import Step, register
from .runtime import Runtime
from .state import State


@register("subflow")
class SubflowStep(Step):
    """args:
        path:      path to yaml flow
        inherit:   list of keys to copy from parent state (default all)
        store_as:  key in parent state to put the sub-flow's final state under
    """

    def run(self, state: State) -> dict[str, Any]:
        sub_flow = load_flow(self.kwargs["path"])
        inherit = self.kwargs.get("inherit")
        seed = {k: state[k] for k in inherit} if inherit else state.as_dict()
        sub_state = State(seed)
        Runtime(sub_flow, state=sub_state).run()
        return {self.kwargs.get("store_as", "subflow_state"): sub_state.as_dict()}
