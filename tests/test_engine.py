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
        for marker in ["8. Визуальное", "9. Персонализация", "Every world is written. No story is predetermined.", "6–8"]:
            self.assertIn(marker,s)
