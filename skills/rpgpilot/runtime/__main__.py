"""Headless JSON interface for COS and any compatible agent/tool caller.

Examples:
 python -m runtime init games/example scenario.json
 python -m runtime apply games/example action.json
 python -m runtime show games/example status
 python -m runtime checkpoint games/example
 python -m runtime build-prompt --visual
"""
import argparse
import json
import sys
from pathlib import Path

from .session import GameError, GameSession, quality_report


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="op", required=True)
    start = commands.add_parser("init", help="Create session from scenario JSON")
    start.add_argument("directory")
    start.add_argument("scenario")
    submit = commands.add_parser("apply", help="Process one persisted JSON command")
    submit.add_argument("directory")
    submit.add_argument("request")
    show = commands.add_parser("show", help="Read public-facing mechanics")
    show.add_argument("directory")
    show.add_argument("section", choices=["status", "inventory", "inspect", "export"])
    checkpoint = commands.add_parser("checkpoint")
    checkpoint.add_argument("directory")
    recover = commands.add_parser("recover", help="Explicitly restore an authenticated checkpoint")
    recover.add_argument("directory")
    recover.add_argument("checkpoint")
    preflight = commands.add_parser("preflight")
    preflight.add_argument("scenario")
    build = commands.add_parser("build-prompt")
    for feature in ("visual", "adaptive", "persistence", "personalization"):
        build.add_argument("--" + feature, action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.op == "init":
            scenario = load(args.scenario)
            result = GameSession.create(args.directory, **scenario)
            result = {"game_id": result.state["game_id"], "ready": True, "time": 0}
        elif args.op == "apply":
            result = GameSession.open(args.directory).apply(load(args.request))
        elif args.op == "show":
            result = GameSession.open(args.directory).apply({"type": args.section})
        elif args.op == "checkpoint":
            result = {"checkpoint": str(GameSession.open(args.directory).checkpoint())}
        elif args.op == "recover":
            recovered = GameSession.recover(args.directory, args.checkpoint)
            result = {"restored_turn": recovered.state["turn"],
                      "restored_time": recovered.state["time"]}
        elif args.op == "preflight":
            fixture = load(args.scenario)
            result = quality_report(fixture.get("story", fixture),
                                    intellectual_complexity=fixture.get("intellectual_complexity", "balanced"),
                                    narrative_maturity=fixture.get("narrative_maturity", "literary"))
        else:
            import build as builder
            builder.build()
            result = {"prompt": builder.select(visual=args.visual, adaptive=args.adaptive,
                         persistence=args.persistence, personalization=args.personalization)}
        print(json.dumps({"ok": True, "result": result}, ensure_ascii=False))
        return 0
    except (GameError, ValueError, OSError, KeyError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
