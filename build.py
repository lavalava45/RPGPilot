from pathlib import Path
ROOT = Path(__file__).resolve().parent
def build():
    modules = sorted((ROOT / "rules").glob("*.md"))
    if not modules:
        raise RuntimeError("No rules")
    prompt = "\n\n".join(p.read_text(encoding="utf-8").strip() for p in modules) + "\n"
    target = ROOT / "skills/rpgpilot/PROMPT.md"
    target.write_text(prompt, encoding="utf-8", newline="\n")
    return target
if __name__ == "__main__":
    print(build())
