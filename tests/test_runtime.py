import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from runtime import GameSession, GameError, quality_report


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "game"
        self.scenario = json.loads((ROOT / "examples" / "demo-scenario.json").read_text(encoding="utf-8"))

    def create(self):
        return GameSession.create(self.root, **self.scenario)

    @staticmethod
    def check(ident="attempt-1", item=None, skill="technology", dc=12, cost=1):
        return {"type": "propose", "id": ident, "label": "Inspect wall",
                "base_dc": dc, "skill": skill, "situation": 1, "item_id": item,
                "time_cost": cost, "stakes": {"success": {"resources": {"energy": -1}},
                                              "failure": {"resources": {"energy": -2}}}}

    def test_story_quality_and_diversity(self):
        report = quality_report(self.scenario["story"])
        self.assertTrue(report["ready"])
        self.assertFalse(quality_report(self.scenario["story"], [report["fingerprint"]])["ready"])
        scenario = copy.deepcopy(self.scenario["story"])
        scenario["explanations"] = ["Neglect", "neglect"]
        self.assertFalse(quality_report(scenario)["checks"]["plausible_explanations"])
        scenario["genre"] = "adventure"
        self.assertTrue(quality_report(scenario)["ready"])
        scenario["endings"] = ["same", "same", "same"]
        self.assertFalse(quality_report(scenario)["checks"]["distinct_endings"])
        with self.assertRaises(GameError):
            GameSession.create(self.root, **{**self.scenario, "story": scenario})

    def test_story_history_blocks_exact_repetition_across_games(self):
        self.create()
        history = self.root.parent / ".rpgpilot-fingerprints.json"
        self.assertTrue(history.exists())
        with self.assertRaisesRegex(GameError, "not_duplicate"):
            GameSession.create(self.root.parent / "second-game", **{**self.scenario, "game_id": "second"})
        novel = copy.deepcopy(self.scenario)
        novel["game_id"] = "novel"
        novel["story"]["conflict"] = "Freshwater delivery permits vanish in a floating city."
        GameSession.create(self.root.parent / "third-game", **novel)

    def test_depth_preflight_rejects_single_chore_and_repeated_approaches(self):
        story = copy.deepcopy(self.scenario["story"])
        story["genre"] = "comedy"
        story["humor_mechanisms"] = ["squeak", "SQUEAK"]
        story["depth_examples"] = story["depth_examples"][:1]
        report = quality_report(story)
        self.assertFalse(report["ready"])
        self.assertFalse(report["checks"]["depth_examples"])
        self.assertFalse(report["checks"]["humor_mechanisms"])
        story["humor_mechanisms"] = ["conflicting incentives", "ironic literal rules"]
        self.assertTrue(quality_report(story, intellectual_complexity="accessible")["ready"])
        story["depth_examples"] *= 2
        self.assertFalse(quality_report(story)["ready"])
        story = copy.deepcopy(self.scenario["story"])
        story["depth_examples"][0]["alternatives"] = story["depth_examples"][0]["alternatives"][:2]
        self.assertTrue(quality_report(story)["ready"])
        self.assertFalse(quality_report(story, intellectual_complexity="deep")["ready"])
        with self.assertRaises(GameError):
            GameSession.create(self.root, **{**self.scenario, "story": story, "intellectual_complexity": "deep"})
        self.assertFalse(self.root.exists())
        story["tone_example"] = "  "
        self.assertFalse(quality_report(story)["checks"]["tone_example"])

    def test_independent_profiles_persist_without_mechanical_or_age_changes(self):
        scenario = {**self.scenario, "age": 8, "difficulty": "hardcore",
                    "intellectual_complexity": "deep", "narrative_maturity": "rich"}
        game = GameSession.create(self.root, **scenario)
        self.assertEqual(game.state["RULES"]["age_band"], 8)
        self.assertEqual(game.state["RULES"]["difficulty"]["offset"], 4)
        self.assertEqual(game.state["RULES"]["intellectual_complexity"], "deep")
        self.assertEqual(game.state["STYLE"]["narrative_maturity"], "rich")
        lethal = {**self.check("lethal"), "lethal": True}
        with self.assertRaises(GameError):
            game.apply(lethal)
        game.apply(self.check("pending"))
        before = copy.deepcopy(game.state)
        game.apply({"type": "narrative_profile", "narrative_maturity": "simple"})
        restored = GameSession.open(self.root)
        for block in ("CHARACTER", "WORLD", "CANON", "RULES"):
            self.assertEqual(restored.state[block], before[block])
        for key in ("time", "turn"):
            self.assertEqual(restored.state[key], before[key])
        self.assertEqual(restored.state["_runtime"]["pending_check"], before["_runtime"]["pending_check"])
        self.assertEqual(restored.state["STYLE"]["art_direction"], before["STYLE"]["art_direction"])
        self.assertEqual(restored.apply({"type": "status"})["narrative_maturity"], "simple")
        self.assertEqual(restored.apply({"type": "export"})["RULES"]["intellectual_complexity"], "deep")
        previous = copy.deepcopy(restored.state)
        for invalid in ({"type": "narrative_profile", "narrative_maturity": "adult-only"},
                        {"type": "narrative_profile", "intellectual_complexity": "deep", "age": 18}):
            with self.assertRaises(GameError):
                restored.apply(invalid)
            self.assertEqual(restored.state, previous)

    def test_legacy_save_without_profiles_remains_readable(self):
        game = self.create()
        del game.state["RULES"]["intellectual_complexity"]
        del game.state["STYLE"]["narrative_maturity"]
        game._commit_snapshot()
        restored = GameSession.open(self.root)
        self.assertIsNone(restored.apply({"type": "status"})["intellectual_complexity"])
        self.assertIsNone(restored.apply({"type": "status"})["narrative_maturity"])
        restored.apply({"type": "narrative_profile", "intellectual_complexity": "deep"})
        self.assertEqual(restored.apply({"type": "status"})["intellectual_complexity"], "deep")
        self.assertIsNone(restored.apply({"type": "status"})["narrative_maturity"])

    def test_visible_clock_and_event_only_expose_safe_fields(self):
        game = self.create()
        game.apply({"type": "clock_add", "id": "public-meter", "maximum": 3,
                    "trigger": "secret culprit name", "result": "hidden ending",
                    "visible": True, "public_label": "Repairs"})
        game.apply({"type": "schedule", "id": "public-event", "due": 2,
                    "description": "Secret witness disappears", "source": "secret organization",
                    "visible": True, "public_label": "Next delivery"})
        game.apply({"type": "tick", "count": 2})
        for public in (game.apply({"type": "inspect"}), game.apply({"type": "export"})):
            flattened = json.dumps(public, ensure_ascii=False)
            self.assertNotIn("secret culprit name", flattened)
            self.assertNotIn("hidden ending", flattened)
            self.assertNotIn("Secret witness disappears", flattened)
            self.assertNotIn("secret organization", flattened)
            clocks = public.get("clocks", public.get("WORLD", {}).get("clocks"))
            self.assertEqual(clocks["public-meter"]["label"], "Repairs")

    def test_combined_item_cost_precommitted_before_fate_roll(self):
        game = self.create()
        impossible = self.check("too-expensive", item="battery")
        impossible["stakes"]["success"]["items"] = {"battery": -2}
        with self.assertRaisesRegex(GameError, "precommitted inventory cost"):
            game.apply(impossible)
        self.assertEqual((game.state["turn"], game.state["time"]), (0, 0))
        affordable = self.check("affordable", item="battery")
        affordable["stakes"]["success"]["items"] = {"battery": -1}
        check = game.apply(affordable)["check"]
        self.assertEqual(check["item_cost"], 1)
        response = game.apply({"type": "confirm", "id": "affordable", "mode": "fate", "die": 20})
        self.assertEqual(response["source"], "fate")
        self.assertEqual(game.state["CHARACTER"]["inventory"]["battery"]["quantity"], 0)

    def test_custom_action_confirmation_fate_inventory_and_resume(self):
        game = self.create()
        proposal = game.apply(self.check(item="battery"))
        self.assertTrue(proposal["confirmation_required"])
        self.assertEqual((game.state["time"], game.state["turn"]), (0, 0))
        self.assertEqual(game.state["CHARACTER"]["inventory"]["battery"]["quantity"], 2)
        self.assertEqual(proposal["check"]["situation"], 2)
        self.assertEqual(proposal["check"]["chance"], 65)
        game = GameSession.open(self.root)
        result = game.apply({"type": "confirm", "id": "attempt-1", "mode": "fate", "die": 18})
        self.assertEqual((result["result"]["die"], result["result"]["total"]), (18, 22))
        self.assertEqual(game.state["CHARACTER"]["inventory"]["battery"]["quantity"], 1)
        self.assertEqual(game.state["CHARACTER"]["resources"]["energy"]["current"], 5)
        self.assertEqual(game.state["CHARACTER"]["fate"]["remaining"], 1)
        with self.assertRaises(GameError):
            game.apply({"type": "confirm", "id": "attempt-1", "mode": "fate", "die": 20})
        self.assertEqual(GameSession.open(self.root).state["turn"], 1)
        self.assertIn("attempt-1", GameSession.open(self.root).state["EVENTS"]["spends"])

    def test_cancel_custom_action_no_cost(self):
        game = self.create()
        game.apply(self.check())
        game.apply({"type": "confirm", "id": "attempt-1", "mode": "cancel"})
        self.assertEqual((game.state["turn"], game.state["time"]), (0, 0))
        self.assertEqual(game.state["CHARACTER"]["fate"]["remaining"], 2)
        self.assertIsNone(GameSession.open(self.root).state["_runtime"]["pending_check"])

    def test_offered_options_items_and_roll(self):
        game = self.create()
        option = {**self.check("scan", item="torch"), "type": "unused"}
        response = game.apply({"type": "offer", "options": [option]})
        self.assertEqual(response["menu"][0]["chance"], 70)
        self.assertIn("torch", [x["id"] for x in response["menu"][0]["item_hints"]])
        with patch("runtime.session.secrets.randbelow", return_value=14):
            outcome = game.apply({"type": "choose", "id": "scan", "mode": "roll"})
        self.assertEqual(outcome["result"]["die"], 15)
        self.assertEqual(game.state["CHARACTER"]["inventory"]["torch"]["quantity"], 1)
        self.assertFalse(game.state["RULES"]["menu"])
        with self.assertRaises(GameError):
            game.apply({"type": "choose", "id": "scan"})

    def test_roll_must_not_accept_fabricated_die_and_bad_effect_is_atomic(self):
        game = self.create()
        game.apply(self.check())
        old = (self.root / "state.json").read_bytes()
        with self.assertRaises(GameError):
            game.apply({"type": "confirm", "id": "attempt-1", "mode": "roll", "die": 20})
        self.assertEqual((self.root / "state.json").read_bytes(), old)
        self.assertEqual(game.state["_runtime"]["sequence"], 1)
        game.apply({"type": "confirm", "id": "attempt-1", "mode": "cancel"})
        bad = self.check("bad", cost=1)
        bad["stakes"]["success"]["resources"] = {"energy": -1000}
        old = (self.root / "state.json").read_bytes()
        with self.assertRaisesRegex(GameError, "precommitted resource cost"):
            game.apply(bad)
        self.assertEqual((self.root / "state.json").read_bytes(), old)

    def test_world_clocks_pending_npc_knowledge_and_idempotence(self):
        game = self.create()
        game.apply({"type": "clock_add", "id": "threat", "maximum": 2, "trigger": "storm", "result": "barrier floods"})
        game.apply({"type": "clock_trigger", "id": "threat", "trigger_id": "storm-1", "cause": "storm"})
        with self.assertRaises(GameError):
            game.apply({"type": "clock_trigger", "id": "threat", "trigger_id": "storm-1", "cause": "storm"})
        game.apply({"type": "clock_trigger", "id": "threat", "trigger_id": "storm-2", "cause": "storm"})
        self.assertEqual(game.state["WORLD"]["clocks"]["threat"]["status"], "complete")
        game.apply({"type": "schedule", "id": "ferry", "due": 3, "source": "harbor", "description": "Ferry departs"})
        game.apply({"type": "tick", "count": 2})
        self.assertEqual(game.state["NPC"]["inspector"]["last_step"], "Inspect sealed records")
        game.apply({"type": "tick", "count": 2})
        self.assertEqual(game.state["NPC"]["engineer"]["last_step"], "Collect water samples")
        self.assertEqual(game.state["WORLD"]["pending"]["ferry"]["status"], "done")
        game = GameSession.open(self.root)
        before = len(game.state["EVENTS"]["triggers"])
        game.apply({"type": "tick", "count": 10})
        self.assertEqual(len(game.state["EVENTS"]["triggers"]), before)
        with self.assertRaises(GameError):
            game.apply({"type": "knowledge", "npc": "engineer", "fact": "cause", "source": ""})
        game.apply({"type": "knowledge", "npc": "engineer", "fact": "cause", "source": "saw leaked report"})
        self.assertNotIn("cause", game.state["NPC"]["inspector"]["knowledge"])

    def test_achievement_one_check_one_award_and_chapter_milestone(self):
        self.scenario["duration"] = "campaign"
        game = self.create()
        for index in range(3):
            ident = f"ACH-{index}"
            game.apply(self.check(ident, cost=0))
            with patch("runtime.session.secrets.randbelow", return_value=19):
                game.apply({"type": "confirm", "id": ident, "mode": "roll"})
            game.apply({"type": "award", "check_id": ident, "skill": "technology", "task_id": f"TASK-{index}"})
            with self.assertRaises(GameError):
                game.apply({"type": "award", "check_id": ident, "skill": "technology", "task_id": f"ANOTHER-{index}"})
        self.assertEqual(game.state["CHARACTER"]["skills"]["technology"], 3)
        self.assertEqual(game.state["CHARACTER"]["progress"]["technology"]["points"], 0)
        with self.assertRaises(GameError):
            game.apply({"type": "chapter", "id": "C2"})
        game.apply({"type": "clock_add", "id": "act-1", "trigger": "deadline", "maximum": 1})
        game.apply({"type": "clock_trigger", "id": "act-1", "trigger_id": "milestone-1", "cause": "deadline"})
        game.apply({"type": "chapter", "id": "C2", "milestone_id": "milestone-1"})
        self.assertEqual(game.state["chapter"], "C2")
        with self.assertRaises(GameError):
            game.apply({"type": "chapter", "id": "C3", "milestone_id": "milestone-1"})

    def test_save_tampering_canon_and_public_redaction(self):
        game = self.create()
        game.apply({"type": "knowledge", "npc": "engineer", "fact": "cause", "source": "report"})
        public = game.apply({"type": "export"})
        self.assertIsNone(public["CANON"]["facts"])
        self.assertEqual(public["EVENTS"]["history"], [])
        self.assertNotIn("engineer", public["NPC"])
        self.assertNotIn("inspector", public["NPC"])
        self.assertEqual(public["WORLD"]["pending"], {})
        game.apply({"type": "npc_seen", "npc": "engineer"})
        public = game.apply({"type": "export"})
        self.assertIsNone(public["NPC"]["engineer"]["knowledge"])
        full = game.apply({"type": "export", "full": True})
        self.assertIn("cause", full["CANON"]["facts"])
        self.assertTrue(GameSession.open(self.root))
        saved = self.root / "state.json"
        corrupted = json.loads(saved.read_text(encoding="utf-8"))
        corrupted["CHARACTER"]["fate"]["remaining"] = 300
        saved.write_text(json.dumps(corrupted), encoding="utf-8")
        with self.assertRaises(GameError):
            GameSession.open(self.root)
        saved.write_bytes(canonical_bytes(full))
        canon_file = self.root / "canon.json"
        canon_file.write_text('{"cause":"now conspiracy"}', encoding="utf-8")
        with self.assertRaises(GameError):
            GameSession.open(self.root)

    def test_one_hundred_turn_session_resume_checkpoint(self):
        game = self.create()
        for index in range(100):
            game.apply({"type": "tick", "count": 1})
            if index % 10 == 9:
                game.checkpoint()
                game = GameSession.open(self.root)
        self.assertEqual((game.state["turn"], game.state["time"]), (100, 100))
        self.assertEqual(game.state["_runtime"]["sequence"], 100)
        self.assertEqual(len(list((self.root / "backups").glob("*.json"))), 10)
        self.assertEqual(len([v for v in game.state["WORLD"]["pending"].values() if v["status"] == "done"]), 2)

    def test_cli_end_to_end(self):
        command = [sys.executable, "-m", "runtime"]
        scenario = ROOT / "examples" / "demo-scenario.json"
        completed = subprocess.run(command + ["init", str(self.root), str(scenario)], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertTrue(json.loads(completed.stdout)["ok"])
        action = Path(self.temp.name) / "request.json"
        action.write_text(json.dumps({"type": "tick", "count": 3}), encoding="utf-8")
        completed = subprocess.run(command + ["apply", str(self.root), str(action)], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertEqual(json.loads(completed.stdout)["result"]["time"], 3)
        completed = subprocess.run(command + ["show", str(self.root), "inspect"], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(json.loads(completed.stdout)["result"]["time"], 3)

    def test_explicit_recovery_and_corrupt_backup_rejected(self):
        game = self.create()
        game.apply({"type": "tick", "count": 10})
        original = game.checkpoint()
        game.apply({"type": "tick", "count": 2})
        state_path = self.root / "state.json"
        state_path.write_bytes(b"not valid JSON")
        with self.assertRaises(GameError):
            GameSession.open(self.root)
        recovered = GameSession.recover(self.root, original)
        self.assertEqual((recovered.state["turn"], recovered.state["time"]), (1, 10))
        self.assertEqual(len(list((self.root / "backups").glob("quarantined-*.json"))), 1)
        self.assertEqual(GameSession.open(self.root).state["time"], 10)
        original.write_bytes(b"corrupt checkpoint")
        with self.assertRaises(GameError):
            GameSession.recover(self.root, original)
        self.assertEqual(GameSession.open(self.root).state["time"], 10)

    def test_recovery_archives_abandoned_future_checkpoints(self):
        game = self.create()
        for _ in range(30):
            game.apply({"type": "tick", "count": 1})
        old_twenty = (self.root / "backups" / "seq-000020.json").read_bytes()
        recovered = GameSession.recover(self.root, self.root / "backups" / "seq-000010.json")
        self.assertEqual(recovered.state["turn"], 10)
        self.assertFalse((self.root / "backups" / "seq-000020.json").exists())
        archived = list((self.root / "backups").glob("abandoned-*/seq-000020.json"))
        self.assertEqual(len(archived), 1)
        self.assertEqual(archived[0].read_bytes(), old_twenty)
        for _ in range(10):
            recovered.apply({"type": "tick", "count": 2})
        new_twenty = (self.root / "backups" / "seq-000020.json").read_bytes()
        self.assertNotEqual(new_twenty, old_twenty)
        self.assertEqual(GameSession.open(self.root).state["time"], 30)

    def test_auto_checkpoint_at_turn_ten(self):
        game = self.create()
        for _ in range(10):
            game.apply({"type": "tick", "count": 1})
        self.assertTrue((self.root / "backups" / "seq-000010.json").exists())
        self.assertEqual(GameSession.open(self.root).state["turn"], 10)

    def test_stale_session_conflict_and_precommitted_menu(self):
        first = self.create()
        stale = GameSession.open(self.root)
        options = [{**self.check("A"), "type": "unused"}]
        first.apply({"type": "offer", "options": options})
        with self.assertRaisesRegex(GameError, "stale"):
            stale.apply({"type": "tick", "count": 1})
        with self.assertRaisesRegex(GameError, "menu was already shown"):
            first.apply({"type": "offer", "options": [{**self.check("B"), "type": "unused"}]})
        old = first.state["RULES"]["menu"]["A"]["dc"]
        self.assertEqual(old, 12)
        with self.assertRaises(GameError):
            first.apply({"type": "clear_menu", "reason": ""})
        first.apply({"type": "clear_menu", "reason": "Visible obstruction changed"})
        first.apply({"type": "offer", "options": [{**self.check("B"), "type": "unused"}]})
        with self.assertRaises(GameError):
            first.apply({"type": "clock_trigger", "id": "missing", "trigger_id": "x", "cause": "storm"})

    def test_missing_lock_blocks_concurrent_writes_without_mutating(self):
        game = self.create()
        (self.root / "state.lock").write_text("external writer", encoding="utf-8")
        before = (self.root / "state.json").read_bytes()
        with self.assertRaisesRegex(GameError, "another writer"):
            game.apply({"type": "tick", "count": 1})
        self.assertEqual((self.root / "state.json").read_bytes(), before)
        (self.root / "state.lock").unlink()
        self.assertEqual(game.apply({"type": "tick", "count": 1})["time"], 1)

    def test_age_guard_and_consumable_economy(self):
        self.scenario["age"] = 8
        self.scenario["difficulty"] = "easy"
        self.scenario["resources"]["food"] = {"current": 4, "maximum": 4,
                                                   "consumable": True, "recoverable": False}
        self.scenario["resources"]["energy"]["recoverable"] = True
        game = self.create()
        self.assertEqual(game.state["CHARACTER"]["resources"]["food"]["current"], 5)
        trial = self.check()
        trial["lethal"] = True
        with self.assertRaises(GameError):
            game.apply(trial)
        self.assertEqual(game.state["time"], 0)
        game.apply({"type": "rest", "time_cost": 1, "restore": {"energy": 2}})
        self.assertEqual(game.state["time"], 1)
        with self.assertRaises(GameError):
            game.apply({"type": "rest", "time_cost": 0, "restore": {"energy": 2}})
        with self.assertRaises(GameError):
            game.apply({"type": "rest", "time_cost": 1, "restore": {"food": 2}})

    def test_adaptive_future_only_and_never_double_applied(self):
        self.scenario["difficulty"] = "adaptive"
        game = self.create()
        initial_menu = game.apply({"type": "offer", "options": [{**self.check("C-0"), "type": "unused"}]})
        self.assertEqual(initial_menu["menu"][0]["dc"], 12)
        for index in range(4):
            if index == 0:
                check_id = "C-0"
                with patch("runtime.session.secrets.randbelow", return_value=19):
                    game.apply({"type": "choose", "id": check_id})
                continue
            check_id = f"C-{index}"
            game.apply(self.check(check_id, cost=0))
            with patch("runtime.session.secrets.randbelow", return_value=19):
                game.apply({"type": "confirm", "id": check_id, "mode": "roll"})
        self.assertEqual(game.state["RULES"]["difficulty"]["offset"], 2)
        self.assertEqual(len(game.state["RULES"]["adaptive"]["processed"]), 1)
        next_check = game.apply(self.check("C-next", dc=12))
        self.assertEqual(next_check["check"]["dc"], 14)
        self.assertEqual(next_check["check"]["chance"], 50)

    def test_portable_skill_build_without_repo_sources(self):
        import shutil
        skill_path = ROOT / "skills" / "rpgpilot"
        portable = Path(self.temp.name) / "portable-skill"
        shutil.copytree(skill_path, portable, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        cli = subprocess.run([sys.executable, "-m", "runtime", "preflight",
             str(ROOT / "examples" / "demo-scenario.json")], cwd=portable, capture_output=True, text=True)
        self.assertEqual(cli.returncode, 0, cli.stderr)
        self.assertTrue(json.loads(cli.stdout)["result"]["ready"])
        build_result = subprocess.run([sys.executable, "build.py", "--edition", "enhanced", "--visual"],
                            cwd=portable, capture_output=True, text=True)
        self.assertEqual(build_result.returncode, 0, build_result.stderr)
        self.assertTrue((portable / "ENHANCED-custom.md").exists())
        self.assertIn("Режим 1 — только текст", (portable / "ENHANCED-custom.md").read_text(encoding="utf-8"))
        session = Path(self.temp.name) / "portable-game"
        cli = [sys.executable, "-m", "runtime"]
        def run(*args):
            result = subprocess.run(cli + list(map(str, args)), cwd=portable,
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return json.loads(result.stdout)["result"]
        run("init", session, ROOT / "examples" / "demo-scenario.json")
        proposal = run("apply", session, ROOT / "examples" / "action-propose.json")
        self.assertTrue(proposal["confirmation_required"])
        resolved = run("apply", session, ROOT / "examples" / "action-confirm.json")
        self.assertEqual(resolved["source"], "fate")
        self.assertEqual(run("show", session, "status")["fate"]["remaining"], 1)
        checkpoint = run("checkpoint", session)["checkpoint"]
        self.assertEqual(run("recover", session, checkpoint)["restored_turn"], 1)


from skills.rpgpilot.engine import canonical_bytes
