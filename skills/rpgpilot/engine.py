"""Optional local helpers. No external dependencies or network access."""
import argparse
import hashlib
import json
import secrets
from pathlib import Path

AXES = {
    "conflict": ["scarcity", "rivalry", "disappearance", "migration", "broken treaty", "ecological change"],
    "scale": ["household", "neighborhood", "city", "region", "world"],
    "threat": ["deadline", "resource loss", "social fracture", "natural hazard", "institutional pressure"],
    "role": ["witness", "mediator", "explorer", "craftsperson", "investigator", "guardian"],
    "source": ["accident", "tradition", "competing needs", "discovery", "misunderstanding", "deliberate act"],
    "gameplay": ["investigation", "negotiation", "exploration", "survival", "management", "infiltration"],
    "theme": ["belonging", "responsibility", "freedom", "trust", "change", "justice"],
    "mystery": ["missing object", "contradictory testimony", "unexplained signal", "unknown route", "broken custom"],
    "feature": ["unusual calendar", "mobile settlements", "living architecture", "scarce language", "shared ritual"],
    "opposition": ["rival", "institution", "environment", "competing faction", "conflicting obligations"],
}
NAMES = "Ada Amina Anik Arlen Basma Cato Dalia Daren Edda Elin Farah Fenn Gita Hana Ilya Iona Jaro Kavi Leif Liora Luma Marek Nadi Nera Oren Pema Rafi Runa Sada Soren Tavi Tessa Uma Veda Wren Yara Zain Zora".split()
FATE_BUDGETS = {"mini": 1, "short": 2, "medium": 3, "long": 4, "campaign": 2, "open": 2}
DIFFICULTIES = {
    "easy": (-2, 125, 125),
    "standard": (0, 100, 100),
    "hard": (2, 80, 75),
    "hardcore": (4, 65, 50),
    "adaptive": (0, 100, 100),
}

def difficulty_profile(mode):
    offset, supplies, recovery = DIFFICULTIES[mode]
    return dict(offset=offset, supplies_percent=supplies, recovery_percent=recovery)

def effective_dc(base_dc, offset):
    return max(1, base_dc + offset)

ADAPTIVE_WINDOWS = {"mini": 4, "short": 4, "medium": 6, "long": 8, "campaign": 8, "open": 8}

def adaptive_step(offset, successes, critical_low=False, path_available=True, window=6):
    """Resolve one completed 4/6/8-check window; caller persists check IDs."""
    if type(offset) is not int or not -2 <= offset <= 4:
        raise ValueError("invalid adaptive offset")
    if type(window) is not int or window not in (4, 6, 8):
        raise ValueError("window must be 4, 6 or 8")
    if type(successes) is not int or not 0 <= successes <= window:
        raise ValueError("successes must be an integer within the window")
    if critical_low or 3 * successes <= window:
        return max(-2, offset - (2 if successes == 0 else 1))
    if 4 * successes >= 3 * window and path_available:
        return min(4, offset + (2 if successes == window else 1))
    return offset

SAVE_FIELDS = {
    "CANON": {"seal": None, "facts": dict, "provenance": dict},
    "CHARACTER": dict.fromkeys(("skills", "progress", "resources", "inventory", "effects", "fate"), dict),
    "WORLD": dict.fromkeys(("locations", "factions", "clocks", "pending"), dict),
    "NPC": {}, "QUESTS": {},
    "RULES": {"age_band": None, "difficulty": dict, "adaptive": dict, "odds_mode": None, "menu": dict},
    "EVENTS": {"checks": dict, "spends": dict, "triggers": dict, "history": list},
    "STYLE": {"mode": None, "tools": dict, "art_direction": dict, "profiles": dict, "references": dict, "schedule": dict},
    "RESONANCE": {"consent": bool, "motifs": list, "events": dict},
}

def validate_save(data):
    """Check schema and types, not completeness, secrecy or semantic consistency."""
    if not isinstance(data, dict) or data.get("format") != "RPGPilot-save":
        raise ValueError("not an RPGPilot save")
    if type(data.get("schema")) is not int or data["schema"] != 1:
        raise ValueError("unsupported save schema")
    if data.get("kind") not in ("full", "public"):
        raise ValueError("invalid save kind")
    for field in ("rules_version", "game_id", "chapter"):
        if not isinstance(data.get(field), str) or not data[field]:
            raise ValueError(f"missing or invalid {field}")
    if type(data.get("turn")) is not int or data["turn"] < 0 or "time" not in data:
        raise ValueError("invalid turn or missing time")
    for block, fields in SAVE_FIELDS.items():
        value = data.get(block)
        if not isinstance(value, dict):
            raise ValueError(f"missing or invalid {block}")
        for key, kind in fields.items():
            if key not in value or (kind is not None and value[key] is not None and type(value[key]) is not kind):
                raise ValueError(f"missing or invalid {block}.{key}")
            if kind is not None and data["kind"] == "full" and value[key] is None:
                raise ValueError(f"missing full state {block}.{key}")
    return {"schema": 1, "kind": data["kind"], "rules_version": data["rules_version"], "shape_valid": True, "full_restore_candidate": data["kind"] == "full"}


def validate_situation(situation):
    if type(situation) is not int or not -4 <= situation <= 4:
        raise ValueError("situation must be an integer from -4 to 4")

def success_probability(dc, skill=0, situation=0):
    """Exact percentage for a single uniform d20 check (no fate)."""
    validate_situation(situation)
    return 5 * max(0, min(20, 21 + skill + situation - dc))

def fate_budget(duration):
    return FATE_BUDGETS[duration]

def _resolve(dc, skill, situation, die):
    validate_situation(situation)
    margin = die + skill + situation - dc
    grade = ("serious_failure" if margin <= -6 else "failure" if margin < 0 else
             "success" if margin < 5 else "significant" if margin < 10 else "exceptional")
    return dict(dc=dc, skill=skill, situation=situation, die=die, total=die+skill+situation, margin=margin, grade=grade)

def roll(dc, skill=0, situation=0):
    validate_situation(situation)
    return _resolve(dc, skill, situation, secrets.randbelow(20) + 1)

def fate(dc, die, remaining, skill=0, situation=0):
    """Resolve an explicitly authorised pre-roll choice, returning the new balance.

    The caller owns the check lifecycle, persisted balance and event IDs.
    This pure helper never generates a random number or writes game state.
    """
    if type(die) is not int or not 1 <= die <= 20:
        raise ValueError("fate die must be an integer from 1 to 20")
    if type(remaining) is not int or remaining < 1:
        raise ValueError("no valid fate balance available")
    result = _resolve(dc, skill, situation, die)
    result.update(source="fate", fate_spent=1, fate_remaining=remaining-1)
    return result
def story():
    return {k: secrets.choice(v) for k,v in AXES.items()}
def names(count):
    if not 0 <= count <= len(NAMES):
        raise ValueError("count outside pool")
    return secrets.SystemRandom().sample(NAMES, count)
def palette(motifs):
    # Caller must filter and abstract safe motifs before passing them.
    pool = list(dict.fromkeys(motifs))[:15]
    return secrets.SystemRandom().sample(pool, min(len(pool), 3 + secrets.randbelow(2)))
def resonance(kind, turn, last=-5, eligible=True):
    rates = {"atmosphere":15, "allusion":5, "mechanic":10, "main_plot":0}
    rate = rates[kind]
    if not eligible or (kind == "allusion" and turn-last < 5):
        return False
    return secrets.randbelow(100) < rate
def canonical_bytes(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",",":"), allow_nan=False).encode("utf-8")
def seal(path, data):
    raw = canonical_bytes(data)
    with Path(path).open("xb") as f:
        f.write(raw)
    return hashlib.sha256(raw).hexdigest()
def verify(path, digest):
    return secrets.compare_digest(hashlib.sha256(Path(path).read_bytes()).hexdigest(), digest)
def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="command",required=True)
    r=sub.add_parser("roll"); r.add_argument("dc",type=int); r.add_argument("--skill",type=int,default=0); r.add_argument("--situation",type=int,default=0)
    q=sub.add_parser("probability"); q.add_argument("dc",type=int); q.add_argument("--skill",type=int,default=0); q.add_argument("--situation",type=int,default=0)
    b=sub.add_parser("fate-budget"); b.add_argument("duration",choices=list(FATE_BUDGETS))
    d=sub.add_parser("difficulty"); d.add_argument("mode",choices=list(DIFFICULTIES))
    e=sub.add_parser("effective-dc"); e.add_argument("base_dc",type=int); e.add_argument("offset",type=int)
    t=sub.add_parser("adaptive-step"); t.add_argument("offset",type=int); t.add_argument("successes",type=int); t.add_argument("--critical-low",action="store_true"); t.add_argument("--no-path",action="store_true"); t.add_argument("--window",type=int,choices=[4,6,8],default=6)
    w=sub.add_parser("adaptive-window"); w.add_argument("duration",choices=list(ADAPTIVE_WINDOWS))
    sv=sub.add_parser("validate-save"); sv.add_argument("source")
    f=sub.add_parser("fate"); f.add_argument("dc",type=int); f.add_argument("--die",type=int,required=True); f.add_argument("--remaining",type=int,required=True); f.add_argument("--skill",type=int,default=0); f.add_argument("--situation",type=int,default=0)
    sub.add_parser("story")
    n=sub.add_parser("names"); n.add_argument("count",type=int)
    a=sub.add_parser("resonance"); a.add_argument("kind",choices=["atmosphere","allusion","mechanic","main_plot"]); a.add_argument("turn",type=int); a.add_argument("--last",type=int,default=-5)
    s=sub.add_parser("seal"); s.add_argument("source"); s.add_argument("target")
    v=sub.add_parser("verify"); v.add_argument("path"); v.add_argument("digest")
    args=p.parse_args()
    if args.command=="roll": result=roll(args.dc,args.skill,args.situation)
    elif args.command=="probability": result={"success_percent":success_probability(args.dc,args.skill,args.situation)}
    elif args.command=="fate-budget": result={"fate_budget":fate_budget(args.duration)}
    elif args.command=="difficulty": result=difficulty_profile(args.mode)
    elif args.command=="effective-dc": result={"dc":effective_dc(args.base_dc,args.offset)}
    elif args.command=="adaptive-window": result={"window":ADAPTIVE_WINDOWS[args.duration]}
    elif args.command=="validate-save":
        try:
            result=validate_save(json.loads(Path(args.source).read_text(encoding="utf-8")))
        except (OSError, ValueError) as exc:
            p.error(str(exc))
    elif args.command=="adaptive-step":
        try:
            result={"offset":adaptive_step(args.offset,args.successes,args.critical_low,not args.no_path,args.window)}
        except ValueError as exc:
            p.error(str(exc))
    elif args.command=="fate":
        try:
            result=fate(args.dc,args.die,args.remaining,args.skill,args.situation)
        except ValueError as exc:
            p.error(str(exc))
    elif args.command=="story": result=story()
    elif args.command=="names": result=names(args.count)
    elif args.command=="resonance": result=resonance(args.kind,args.turn,args.last)
    elif args.command=="seal": result=seal(args.target,json.loads(Path(args.source).read_text(encoding="utf-8")))
    else: result=verify(args.path,args.digest)
    print(json.dumps(result,ensure_ascii=True))
if __name__=="__main__": main()
