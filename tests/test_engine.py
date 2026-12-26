import json
import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"skills/rpgpilot"))
sys.path.insert(0,str(ROOT))
import engine
import build
class Tests(unittest.TestCase):
    def test_roll_boundaries(self):
        for die,grade in [(1,"serious_failure"),(9,"failure"),(10,"success"),(15,"significant"),(20,"exceptional")]:
            with patch("engine.secrets.randbelow",return_value=die-1):
                self.assertEqual(engine.roll(10)["grade"],grade)
    def test_story(self):
        self.assertEqual(set(engine.story()),set(engine.AXES))
        self.assertGreater(len({tuple(engine.story().values()) for _ in range(100)}),95)
    def test_probability_exhaustive(self):
        for dc in range(1,31):
            for skill in range(-4,7):
                for situation in range(-4,5):
                    expected = 5 * sum(die + skill + situation >= dc for die in range(1,21))
                    self.assertEqual(engine.success_probability(dc,skill,situation),expected)
    def test_probability_examples_and_limits(self):
        for dc,skill,expected in [(12,2,55),(14,3,50),(15,1,35),(10,3,70),(30,0,0),(1,0,100)]:
            self.assertEqual(engine.success_probability(dc,skill),expected)
    def test_fate_budgets(self):
        self.assertEqual([engine.fate_budget(d) for d in ["mini","short","medium","long","campaign","open"]],[1,2,3,4,2,2])
    def test_fate_spend_without_randomness(self):
        with patch("engine.secrets.randbelow",side_effect=AssertionError("fate must not roll")):
            first=engine.fate(15,20,2,1)
            self.assertEqual((first["total"],first["grade"],first["source"],first["fate_remaining"],first["fate_spent"]),(21,"significant","fate",1,1))
            second=engine.fate(12,1,first["fate_remaining"])
            self.assertEqual((second["die"],second["grade"],second["fate_remaining"]),(1,"serious_failure",0))
            with self.assertRaises(ValueError): engine.fate(10,20,second["fate_remaining"])
            self.assertEqual(engine.fate(25,20,1)["grade"],"failure")
    def test_fate_invalid_inputs(self):
        with patch("engine.secrets.randbelow",side_effect=AssertionError("invalid request must not roll")):
            for die in (0,21,-1,1.5,True,"20"):
                with self.assertRaises(ValueError): engine.fate(10,die,2)
            for remaining in (0,-1,1.5,True,"2"):
                with self.assertRaises(ValueError): engine.fate(10,20,remaining)
    def test_names(self):
        self.assertEqual(len(set(engine.names(30))),30)
    def test_palette(self):
        self.assertEqual(engine.palette(["a","a"]),["a"])
    def test_resonance(self):
        with patch("engine.secrets.randbelow",return_value=0):
            self.assertFalse(engine.resonance("main_plot",10))
            self.assertFalse(engine.resonance("allusion",4,0))
            self.assertTrue(engine.resonance("allusion",5,0))
        for kind,rate in [("atmosphere",15),("allusion",5),("mechanic",10)]:
            with patch("engine.secrets.randbelow",return_value=rate):
                self.assertFalse(engine.resonance(kind,10))
            with patch("engine.secrets.randbelow",return_value=rate-1):
                self.assertTrue(engine.resonance(kind,10))
    def test_seal(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"canon.json"
            digest=engine.seal(p,{"truth":1})
            self.assertTrue(engine.verify(p,digest))
            with self.assertRaises(FileExistsError): engine.seal(p,{"truth":2})
            p.write_text("{}")
            self.assertFalse(engine.verify(p,digest))
    def test_prompt(self):
        p=ROOT/"skills/rpgpilot/PROMPT.md"
        before=p.read_bytes()
        self.assertEqual(build.build().read_bytes(),before)
        s=before.decode()
        for marker in ["RPGPilot 4.0", "8. Визуальное", "9. Персонализация", "Every world is written. No story is predetermined.", "6–8", "Вероятность успеха", "Очки судьбы", "/судьба", "/шансы", "4, судьба 20"]:
            self.assertIn(marker,s)
    def test_command_reference_and_discovery(self):
        prompt=(ROOT/"skills/rpgpilot/PROMPT.md").read_text(encoding="utf-8")
        help_section=prompt.split("## Команды и помощь игроку\n",1)[1].split("### Подсказки интерфейса",1)[0]
        commands=["команды","статус","инвентарь","карта","связи","улики","журнал","навыки","график","иллюстрация","титры","сохранить","загрузить","правила","пауза","визуализация","персонализация","стиль","шансы","судьба","prompt"]
        for command in commands:
            self.assertIn(f"- /{command} — ",help_section)
        for marker in ["также /помощь, /help", "не увеличивают номер хода", "не расходуют очки судьбы", "Перед первой игровой сценой", "/статус · /карта · /журнал · /команды", "Доступно: /улики", "Не чаще одной такой подсказки за ход", "Полный справочник показывай только по запросу"]:
            self.assertIn(marker,prompt)
    def test_visual_schedule_and_continuity(self):
        prompt=(ROOT/"skills/rpgpilot/PROMPT.md").read_text(encoding="utf-8")
        visuals=prompt.split("### Автоматическое визуальное сопровождение\n",1)[1].split("## Команды и помощь игроку",1)[0]
        for marker in ["Режим 1 — только текст", "режим 2 — автоматические схемы", "режим 3 — автоматические художественные изображения", "Художественное сопровождение (режимы 3 и 4)", "Функциональное сопровождение (режимы 2 и 4)", "Перед первой игровой сценой", "При первом знакомстве с важным NPC", "при первом посещении необычной значимой локации", "с 3-го полноценного хода", "к 5-му ходу", "На финале", "обнови карту", "детективную схему", "не более одной автоматической художественной генерации", "действительно вызови доступный генератор", "считай пропуск или ошибку успешной иллюстрацией", "не повторяй неработающий вызов", "визуальный паспорт с устойчивым ID", "Каждую последующую генерацию с этим героем", "ранее утверждённое изображение как референс", "Не заменяй лицо", "сохраняя остальные", "Не принимай случайные ошибки генератора за новые факты мира", "номер последнего успешного художественного изображения", "не генерируй титры повторно"]:
            self.assertIn(marker,visuals)
    def test_difficulty_profiles_and_dc(self):
        expected={"easy":(-2,125,125),"standard":(0,100,100),"hard":(2,80,75),"hardcore":(4,65,50),"adaptive":(0,100,100)}
        for mode,(offset,supplies,recovery) in expected.items():
            self.assertEqual(engine.difficulty_profile(mode),dict(offset=offset,supplies_percent=supplies,recovery_percent=recovery))
            self.assertEqual(engine.effective_dc(12,offset),12+offset)
        self.assertEqual(engine.effective_dc(1,-2),1)
        self.assertEqual(engine.success_probability(engine.effective_dc(12,4),2),35)
    def test_adaptive_window(self):
        self.assertEqual(engine.ADAPTIVE_WINDOWS, {"mini":4,"short":4,"medium":6,"long":8,"campaign":8,"open":8})
        for window, lower, upper in [(4,1,3),(6,2,5),(8,2,6)]:
            for offset in range(-2,5):
                for successes in range(window+1):
                    for low in (False,True):
                        for path in (False,True):
                            if low or successes <= lower:
                                expected = max(-2,offset-(2 if successes==0 else 1))
                            elif successes >= upper and path:
                                expected = min(4,offset+(2 if successes==window else 1))
                            else:
                                expected = offset
                            self.assertEqual(engine.adaptive_step(offset,successes,low,path,window),expected)
        for bad in (-1,7,True,2.5):
            with self.assertRaises(ValueError): engine.adaptive_step(0,bad)
        for bad in (-3,5,True,1.5):
            with self.assertRaises(ValueError): engine.adaptive_step(bad,4)
        for bad in (0,5,10,True):
            with self.assertRaises(ValueError): engine.adaptive_step(0,3,window=bad)
    def test_save_schema_example_and_invalid_shapes(self):
        prompt=(ROOT/"skills/rpgpilot/PROMPT.md").read_text(encoding="utf-8")
        example=json.loads(prompt.split("```json\n",1)[1].split("\n```",1)[0])
        self.assertTrue(engine.validate_save(example)["shape_valid"])
        self.assertTrue(engine.validate_save(example)["full_restore_candidate"])
        public=copy.deepcopy(example)
        public["kind"]="public"
        public["CANON"]["facts"]=None
        self.assertFalse(engine.validate_save(public)["full_restore_candidate"])
        for key in ("game_id","time","CANON","STYLE","EVENTS"):
            bad=copy.deepcopy(example)
            del bad[key]
            with self.assertRaises(ValueError): engine.validate_save(bad)
        for schema in (True,2,None):
            bad=copy.deepcopy(example)
            bad["schema"]=schema
            with self.assertRaises(ValueError): engine.validate_save(bad)
        for key in ("checks","spends","triggers"):
            bad=copy.deepcopy(example)
            bad["EVENTS"][key]=[]
            with self.assertRaises(ValueError): engine.validate_save(bad)
        bad=copy.deepcopy(example)
        del bad["RULES"]["menu"]
        with self.assertRaises(ValueError): engine.validate_save(bad)
    def test_art_direction_and_turn_contract(self):
        prompt=(ROOT/"skills/rpgpilot/PROMPT.md").read_text(encoding="utf-8")
        for marker in ["4–8 конкретных положительных стилевых тегов", "цветной комикс", "документальная фотография", "стилизованная 2D-анимация", "абстрактная сюрреалистическая графика", "/стиль визуальный", "временные наложения", "При первом знакомстве с важным NPC", "CANON-v1#epoch-1", "отложенных событий", "ID меню/варианта", "потолок базового модификатора +6", "не реконструируй", "Контракт игрового хода"]:
            self.assertIn(marker.lower(),prompt.lower())
        self.assertTrue(prompt.rstrip().endswith("на финале — развязка без искусственного меню."))
        for marker in ['мастер автоматически выбирает Art Direction', 'Стиль заблокирован на всю историю', 'Не перевыбирай стиль при смене места, настроения или главы', 'Только явный запрос игрока', '3.6 → 3.6.1 совместимо']:
            self.assertIn(marker,prompt)
    def test_age_setup_and_priority(self):
        prompt=(ROOT/"skills/rpgpilot/PROMPT.md").read_text(encoding="utf-8")
        for marker in ["Число всегда означает возраст", "Быстрый старт предлагай сразу в первом вопросе", "всего три обязательных ответа", "6–7 лет:", "8–9 лет:", "10–12 лет:", "гибель героя", "согласованность канона → честность проверок → причинность и независимость мира → свобода действий игрока", "а не право получить желаемый результат", "В режимах 1–4 не адаптируй сложность автоматически", "мини/короткая 4, средняя 6, большая/кампания/открытый мир 8"]:
            self.assertIn(marker,prompt)

    def test_situation_limits(self):
        with patch("engine.secrets.randbelow", side_effect=AssertionError("invalid must not roll")):
            for bad in (-5,5,True,1.5):
                for fn in (lambda: engine.roll(12,situation=bad),lambda: engine.success_probability(12,situation=bad),lambda: engine.fate(12,20,1,situation=bad)):
                    with self.assertRaises(ValueError): fn()
