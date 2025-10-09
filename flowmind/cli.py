"""`flowmind` command-line entry."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .flow import load_flow
from .runtime import Runtime
from .state import State


def main() -> None:
    ap = argparse.ArgumentParser(prog="flowmind")
    sub = ap.add_subparsers(dest="cmd")

    run = sub.add_parser("run", help="run a flow")
    run.add_argument("flow", help="path to flow.yaml")
    run.add_argument("--initial", default=None,
                     help="json dict to seed state with")
    run.add_argument("--checkpoint-dir", default=None)
    run.add_argument("--max-steps", type=int, default=100)

    vz = sub.add_parser("mermaid", help="emit mermaid graph for a flow")
    vz.add_argument("flow")

    res = sub.add_parser("resume", help="resume a flow from checkpoint")
    res.add_argument("flow")
    res.add_argument("--state", required=True, help="path to state.json")
    res.add_argument("--checkpoint-dir", default=None)

    args = ap.parse_args()
    if not args.cmd:
        # back-compat: "flowmind path.yaml" = "flowmind run path.yaml"
        ap.print_help()
        sys.exit(2)

    flow = load_flow(args.flow)

    if args.cmd == "mermaid":
        from .viz import to_mermaid
        print(to_mermaid(flow))
        return

    if args.cmd == "run":
        initial = json.loads(args.initial) if args.initial else None
        state = State(initial)
        rt = Runtime(flow, state=state, checkpoint_dir=args.checkpoint_dir)
        out = rt.run(max_steps=args.max_steps)
    elif args.cmd == "resume":
        state = State.load(args.state)
        rt = Runtime(flow, state=state, checkpoint_dir=args.checkpoint_dir)
        out = rt.resume(from_node=state.get("_last_node"))

    print(json.dumps(out.as_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
