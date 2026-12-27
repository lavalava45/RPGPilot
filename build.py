"""Build standalone and opt-in enhanced prompt editions from one rules source."""
from pathlib import Path
import argparse
import json
import shutil

ROOT = Path(__file__).resolve().parent
REPOSITORY = (ROOT / "rules").is_dir()
PROMPT = (ROOT / "skills" / "rpgpilot" if REPOSITORY else ROOT) / "PROMPT.md"
MODULES = PROMPT.parent / "modules"

# Sections are extracted from the numbered canonical rule files; never maintained twice.
OPTIONAL = {
    "adaptive": ("03-mechanics.md", "### Адаптивность", "### Вероятность успеха"),
    "visual": ("05-interface.md", "### Автоматическое визуальное сопровождение", "## Состояние и сохранения"),
    "persistence": ("05-interface.md", "## Состояние и сохранения", "## Команды и помощь игроку"),
}

def sources():
    source = ROOT / ("rules" if REPOSITORY else "source")
    items = sorted(source.glob("[0-9][0-9]-*.md"))
    if not items:
        raise RuntimeError("No rules")
    return {p.name: p.read_text(encoding="utf-8").strip() for p in items}

def extract(text, begin, end):
    if text.count(begin) != 1 or text.count(end) != 1:
        raise ValueError(f"Missing or duplicated section: {begin}")
    start = text.index(begin)
    finish = text.index(end, start)
    return text[start:finish].strip()

def build():
    data = sources()
    prompt = "\n\n".join(data.values()) + "\n"
    PROMPT.parent.mkdir(parents=True, exist_ok=True)
    PROMPT.write_text(prompt, encoding="utf-8", newline="\n")
    MODULES.mkdir(parents=True, exist_ok=True)
    for name, (filename, begin, end) in OPTIONAL.items():
        (MODULES / f"{name}.md").write_text(extract(data[filename], begin, end) + "\n", encoding="utf-8", newline="\n")
    (MODULES / "personalization.md").write_text(data["04-literature.md"].split("### Межчатовая персонализация", 1)[1].strip() + "\n", encoding="utf-8", newline="\n")
    if REPOSITORY:
        target = PROMPT.parent
        (target / "source").mkdir(exist_ok=True)
        for name, body in data.items():
            (target / "source" / name).write_text(body + "\n", encoding="utf-8", newline="\n")
        (target / "runtime").mkdir(exist_ok=True)
        for source in (ROOT / "runtime").glob("*.py"):
            shutil.copyfile(source, target / "runtime" / source.name)
        shutil.copyfile(ROOT / "runtime" / "PROTOCOL.md", target / "RUNTIME.md")
        shutil.copyfile(ROOT / "build.py", target / "build.py")
        shutil.copyfile(ROOT / "COPY-PROMPT.cmd", target / "COPY-PROMPT.cmd")
    # Default enhanced edition is reproducible from the same canonical source.
    (PROMPT.parent / "ENHANCED.md").write_text(select(), encoding="utf-8", newline="\n")
    return PROMPT

def select(*, adaptive=False, visual=False, persistence=False, personalization=False):
    """Assemble a shorter, valid enhanced prompt without copying optional text."""
    data = sources()
    parts = []
    for filename, source in data.items():
        if filename == "03-mechanics.md" and not adaptive:
            section = extract(source, "### Адаптивность", "### Вероятность успеха")
            source = source.replace(section, "При выборе профиля 5 до первого хода загрузи modules/adaptive.md.\n")
        elif filename == "04-literature.md" and not personalization:
            # Literary guidance stays. Unselected personal-data mining rules do not load.
            source = source.split("### Межчатовая персонализация", 1)[0].strip()
            source += "\nМежчатовая персонализация отключена до явного выбора 9.2 и загрузки modules/personalization.md; без этого не используй прошлые беседы."
        elif filename == "05-interface.md":
            if not visual:
                section = extract(source, "### Автоматическое визуальное сопровождение", "## Состояние и сохранения")
                source = source.replace(section, "До выбора визуального режима и загрузки modules/visual.md — только текст; не создавай изображения без явного разрешения.\n")
            if not persistence:
                section = extract(source, "## Состояние и сохранения", "## Команды и помощь игроку")
                source = source.replace(section, "Состояние сохраняет runtime RPGPilot; не выдавай не подтверждённые сохранения.\n")
        parts.append(source.strip())
    return "\n\n".join(parts) + "\n"

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--edition", choices=["standalone", "enhanced"], default="standalone")
    for feature in ("adaptive", "visual", "persistence", "personalization"):
        p.add_argument("--" + feature, action="store_true")
    a = p.parse_args()
    build()
    if a.edition == "enhanced":
        result = select(adaptive=a.adaptive, visual=a.visual, persistence=a.persistence, personalization=a.personalization)
        target = PROMPT.parent / ("ENHANCED-custom.md" if any((a.adaptive, a.visual, a.persistence, a.personalization)) else "ENHANCED.md")
        target.write_text(result, encoding="utf-8", newline="\n")
        print(json.dumps({"path": str(target), "bytes": len(result.encode("utf-8"))}, ensure_ascii=False))
    else:
        print(PROMPT)

if __name__ == "__main__":
    main()
