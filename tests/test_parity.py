import unittest
from pathlib import Path
import build

class ParityTests(unittest.TestCase):
    def test_optional_modules_match_sources(self):
        sources = build.sources()
        for name, (file, begin, end) in build.OPTIONAL.items():
            self.assertEqual((build.MODULES / (name + ".md")).read_text(encoding="utf-8").strip(), build.extract(sources[file], begin, end))
        personal = sources["04-literature.md"].split("### Межчатовая персонализация", 1)[1].strip()
        self.assertEqual((build.MODULES / "personalization.md").read_text(encoding="utf-8").strip(), personal)
        self.assertIn(personal, build.select(personalization=True))
        self.assertNotIn(personal, build.select())
    def test_mechanics_in_both_editions(self):
        for prompt in (build.PROMPT.read_text(encoding="utf-8"), build.select()):
            for marker in ("Бонус предмета не более +2", "совокупную цену", "компактный реестр", "не заменяй его выдуманным броском"):
                self.assertIn(marker, prompt)
    def test_independent_adaptation_and_depth_in_every_edition(self):
        for prompt in (build.PROMPT.read_text(encoding="utf-8"), build.select(), build.select(visual=True, persistence=True)):
            for marker in ("10. Интеллектуальная глубина", "11. Зрелость рассказа", "balanced и literary независимо от возраста", "RULES.intellectual_complexity", "STYLE.narrative_maturity", "Предстартовый тест глубины и жанра", "story.depth_examples", "story.humor_mechanisms", "Не снижай глубину", "не как единственное ядро balanced/deep"):
                self.assertIn(marker, prompt)
    def test_skill_routes(self):
        skill = (build.PROMPT.parent / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("not PROMPT.md", skill)
        self.assertIn("never silently switch authorities", skill)
        for module in ("adaptive", "visual", "personalization", "persistence"):
            self.assertIn("modules/" + module + ".md", skill)

    def test_experience_and_literature(self):
        for prompt in (build.PROMPT.read_text(encoding="utf-8"), build.select()):
            for marker in ("Experience Core", "доминирующую деятельность", "Кривая интереса", "Авторская манера", "clear_menu с причиной", "По просьбе игрока всегда возвращай номерное меню"):
                self.assertIn(marker, prompt)

    def test_optional_book_export_in_both_editions(self):
        for prompt in (build.PROMPT.read_text(encoding="utf-8"), build.select()):
            for marker in ("Книга по мотивам приключения (необязательно)", "Добавить иллюстрации?", "При отказе закончи", "Сохрани сюжет, поступки и действия героя", "Конечный формат — настоящий PDF", "не выдумывай файл или ссылку", "/книга"):
                self.assertIn(marker, prompt)

    def test_varied_setup_in_both_editions(self):
        for prompt in (build.PROMPT.read_text(encoding="utf-8"), build.select()):
            for marker in ("Вариативная анкета", "другие варианты", "Фиксированные механические профили 6–11 не перемешивай", "Не приводи постоянные примеры возраста"):
                self.assertIn(marker, prompt)
            self.assertNotIn("например 12 или 52", prompt)

    def test_book_attribution_in_both_editions(self):
        for prompt in (build.PROMPT.read_text(encoding="utf-8"), build.select()):
            for marker in ("Создано с помощью RPGPilot — https://github.com/lavalava45/RPGPilot", "Creator", "Subject или Keywords", "фактическое чтение записанных метаданных", "скрытые трекеры"):
                self.assertIn(marker, prompt)
