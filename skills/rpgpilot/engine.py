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
def roll(dc, skill=0, situation=0):
    die = secrets.randbelow(20) + 1
    margin = die + skill + situation - dc
    grade = ("serious_failure" if margin <= -6 else "failure" if margin < 0 else
             "success" if margin < 5 else "significant" if margin < 10 else "exceptional")
    return dict(dc=dc, skill=skill, situation=situation, die=die, total=die+skill+situation, margin=margin, grade=grade)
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
    sub.add_parser("story")
    n=sub.add_parser("names"); n.add_argument("count",type=int)
    a=sub.add_parser("resonance"); a.add_argument("kind",choices=["atmosphere","allusion","mechanic","main_plot"]); a.add_argument("turn",type=int); a.add_argument("--last",type=int,default=-5)
    s=sub.add_parser("seal"); s.add_argument("source"); s.add_argument("target")
    v=sub.add_parser("verify"); v.add_argument("path"); v.add_argument("digest")
    args=p.parse_args()
    if args.command=="roll": result=roll(args.dc,args.skill,args.situation)
    elif args.command=="story": result=story()
    elif args.command=="names": result=names(args.count)
    elif args.command=="resonance": result=resonance(args.kind,args.turn,args.last)
    elif args.command=="seal": result=seal(args.target,json.loads(Path(args.source).read_text(encoding="utf-8")))
    else: result=verify(args.path,args.digest)
    print(json.dumps(result,ensure_ascii=True))
if __name__=="__main__": main()
