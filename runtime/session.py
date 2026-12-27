"""Transactional RPG mechanics. The LLM proposes content; code owns the outcome.

Every state mutation is written as a single authenticated snapshot with an
append-only hash-linked history. The canonical truths are kept in a separate,
unmodified file. This is integrity protection, not protection from someone
who deliberately controls both the files and the local signing key.
"""
from __future__ import annotations

import copy
import hashlib
import hmac
import json
import os
import secrets
import shutil
from pathlib import Path
from contextlib import contextmanager

try:
    from skills.rpgpilot.engine import (ADAPTIVE_WINDOWS, adaptive_step, canonical_bytes,
        difficulty_profile, effective_dc, fate_budget, success_probability,
        validate_save, validate_situation, _resolve)
except ModuleNotFoundError:
    # The same package also runs when unpacked as a standalone COS skill.
    from engine import (ADAPTIVE_WINDOWS, adaptive_step, canonical_bytes,
        difficulty_profile, effective_dc, fate_budget, success_probability,
        validate_save, validate_situation, _resolve)


class GameError(ValueError):
    """Invalid game command or unverifiable state; no mutation committed."""


def _dict(obj, label):
    if not isinstance(obj, dict):
        raise GameError(f"{label} must be an object")
    return obj


def _int(value, label, minimum=None):
    if type(value) is not int or (minimum is not None and value < minimum):
        raise GameError(f"invalid integer: {label}")
    return value


INTELLECTUAL_PROFILES = ("accessible", "balanced", "deep")
NARRATIVE_PROFILES = ("simple", "literary", "rich")


def _validate_profiles(intellectual_complexity, narrative_maturity):
    if intellectual_complexity not in INTELLECTUAL_PROFILES:
        raise GameError("invalid intellectual complexity")
    if narrative_maturity not in NARRATIVE_PROFILES:
        raise GameError("invalid narrative maturity")


def _nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def _depth_ready(pkg, profile):
    examples = pkg.get("depth_examples")
    if not isinstance(examples, list):
        return False
    minimum = 1 if profile == "accessible" else 2
    branches = 3 if profile == "deep" else 2
    decisions = set()
    for example in examples:
        if not isinstance(example, dict) or not _nonblank(example.get("decision")):
            return False
        alternatives = example.get("alternatives")
        if not isinstance(alternatives, list) or len(alternatives) < branches:
            return False
        for item in alternatives:
            if not isinstance(item, dict) or not all(_nonblank(item.get(k)) for k in ("approach", "tradeoff", "consequence")):
                return False
        if any(len({item[key].strip().casefold() for item in alternatives}) < branches for key in ("approach", "consequence")):
            return False
        decisions.add(example["decision"].strip().casefold())
    return len(decisions) >= minimum


def quality_report(package, history=(), *, intellectual_complexity="balanced", narrative_maturity="literary"):
    """Machine-checkable preflight gates; narrative value still needs human review."""
    pkg = _dict(package, "story")
    _validate_profiles(intellectual_complexity, narrative_maturity)
    genre = str(pkg.get("genre", "")).lower()
    def unique(key):
        values = pkg.get(key, [])
        return len({str(v).strip().lower() for v in values}) if isinstance(values, list) else 0
    npc_plans = pkg.get("npc_plans", [])
    if not isinstance(npc_plans, list):
        npc_plans = []
    checks = {
        "conflict": bool(pkg.get("conflict")),
        "npc_agency": len(npc_plans) >= 2 and len({x.get("goal") for x in npc_plans if isinstance(x, dict)}) >= 2,
        "moral_choices": unique("dilemmas") >= 1,
        "distinct_endings": unique("endings") >= 3,
        "multiple_routes": unique("routes") >= 2,
        "depth_examples": _depth_ready(pkg, intellectual_complexity),
        "tone_example": _nonblank(pkg.get("tone_example")),
    }
    if any(token in genre for token in ("comedy", "comic", "комедия", "комедий")):
        mechanisms = pkg.get("humor_mechanisms", [])
        checks["humor_mechanisms"] = isinstance(mechanisms, list) and len({x.strip().casefold() for x in mechanisms if _nonblank(x)}) >= 2
    if genre in ("detective", "детектив", "mystery"):
        checks.update({
            "plausible_explanations": unique("explanations") >= 2,
            "discriminating_clues": unique("clues") >= 2,
            "reinterpretation": bool(pkg.get("reinterpretation")),
            "grounded_motives": all(isinstance(x, dict) and bool(x.get("motive")) for x in npc_plans),
        })
    signature = hashlib.sha256(canonical_bytes({"genre": genre, "conflict": str(pkg.get("conflict", "")).strip().lower(),
                "explanations": sorted(str(x).lower() for x in pkg.get("explanations", []))})).hexdigest()
    checks["not_duplicate"] = signature not in history
    return {"ready": all(checks.values()), "checks": checks,
            "fingerprint": signature,
            "note": "Structural preflight only; plausibility, originality and literary quality require review."}


class GameSession:
    """Open a game directory and apply validated JSON actions atomically."""
    def __init__(self, root: Path, state: dict, secret: bytes, canon: dict):
        self.root = Path(root)
        self.state = state
        self.secret = secret
        self.canon = canon

    @classmethod
    def create(cls, root, *, game_id, canon, story, age, duration="short",
               difficulty="standard", skills=None, resources=None, inventory=None,
               art_direction=None, intellectual_complexity="balanced", narrative_maturity="literary"):
        root = Path(root)
        if root.exists() and any(root.iterdir()):
            raise GameError("game directory already exists or is not empty")
        # Only anonymized fingerprints, never story text or personal information.
        history_file = root.parent / ".rpgpilot-fingerprints.json"
        if history_file.exists():
            try:
                history = json.loads(history_file.read_text(encoding="utf-8"))
                if not isinstance(history, list) or not all(isinstance(x, str) for x in history):
                    raise ValueError("invalid history shape")
            except (OSError, ValueError) as exc:
                raise GameError(f"unreadable game fingerprint history: {exc}") from exc
        else:
            history = []
        report = quality_report(story, history, intellectual_complexity=intellectual_complexity,
                                narrative_maturity=narrative_maturity)
        if not report["ready"]:
            raise GameError("story preflight failed: " + ", ".join(k for k, v in report["checks"].items() if not v))
        if difficulty not in ("easy", "standard", "hard", "hardcore", "adaptive"):
            raise GameError("unsupported difficulty")
        if duration not in ("mini", "short", "medium", "long", "campaign", "open"):
            raise GameError("unsupported duration")
        _int(age, "age", 0)
        if not isinstance(game_id, str) or not game_id:
            raise GameError("invalid game ID")
        if not isinstance(art_direction, (dict, type(None))):
            raise GameError("invalid art direction")
        _dict(canon, "canon")
        profile = difficulty_profile(difficulty)
        skills = dict(skills or {})
        resources = copy.deepcopy(resources or {})
        inventory = copy.deepcopy(inventory or {})
        for name, val in skills.items():
            if not isinstance(name, str) or type(val) is not int or not -2 <= val <= 4:
                raise GameError("invalid skill")
        for name, row in resources.items():
            _dict(row, "resource")
            for key in ("current", "maximum"):
                _int(row.get(key), key, 0)
            if row["current"] > row["maximum"]:
                raise GameError("resource above maximum")
            if row.get("consumable"):
                initial = row["current"]
                row["current"] = 0 if initial == 0 else max(1, initial * profile["supplies_percent"] // 100)
                row["maximum"] = max(row["maximum"], row["current"])
        for key, row in inventory.items():
            cls._valid_item(key, row)
        npc = {}
        pending = {}
        for index, plan in enumerate(story.get("npc_plans", [])):
            if not isinstance(plan, dict) or not plan.get("id") or not plan.get("goal") or not plan.get("next_step"):
                raise GameError("NPC plan requires id, goal, next_step")
            ident = str(plan["id"])
            if ident in npc:
                raise GameError("duplicate NPC ID")
            npc[ident] = {"goal": plan["goal"], "next_step": plan["next_step"],
                          "knowledge": {}, "motive": plan.get("motive"), "last_step": None,
                          "visible": bool(plan.get("visible", False)),
                          "public_goal": plan.get("public_goal")}
            if plan.get("due") is not None:
                due = _int(plan["due"], "NPC due", 0)
                pending[f"npc:{ident}:1"] = {"due": due, "source": ident,
                    "status": "pending", "type": "npc", "description": plan["next_step"]}
        seal = hashlib.sha256(canonical_bytes(canon)).hexdigest()
        state = {
            "format": "RPGPilot-save", "schema": 1, "rules_version": "4.0",
            "kind": "full", "game_id": game_id, "turn": 0, "chapter": "C1", "time": 0,
            "CANON": {"seal": seal, "facts": copy.deepcopy(canon), "provenance": {}},
            "CHARACTER": {"skills": skills, "progress": {}, "resources": resources,
                          "inventory": inventory, "effects": {},
                          "fate": {"initial": fate_budget(duration), "remaining": fate_budget(duration), "chapter": "C1"}},
            "WORLD": {"locations": {}, "factions": {}, "clocks": {}, "pending": pending},
            "NPC": npc, "QUESTS": {},
            "RULES": {"age_band": age, "intellectual_complexity": intellectual_complexity, "difficulty": {"mode": difficulty, **profile},
                      "adaptive": {"ids": [], "processed": []}, "odds_mode": "tactical", "menu": {}},
            "EVENTS": {"checks": {}, "spends": {}, "triggers": {}, "history": []},
            "STYLE": {"mode": 1, "narrative_maturity": narrative_maturity, "tools": {}, "art_direction": art_direction or {},
                      "profiles": {}, "references": {}, "schedule": {}},
            "RESONANCE": {"consent": False, "motifs": [], "events": {}},
            "_runtime": {"sequence": 0, "history_head": "GENESIS", "duration": duration,
                         "pending_check": None, "state_mac": None},
        }
        root.mkdir(parents=True, exist_ok=True)
        (root / "backups").mkdir(exist_ok=True)
        secret = secrets.token_bytes(32)
        cls._write_new(root / "key.bin", secret)
        cls._write_new(root / "canon.json", canonical_bytes(canon))
        session = cls(root, state, secret, copy.deepcopy(canon))
        session._commit_snapshot()
        # Best effort registry; failure must not corrupt an already created game.
        if report["fingerprint"] not in history:
            try:
                registry = history_file.with_name(history_file.name + ".tmp")
                registry.write_text(json.dumps((history + [report["fingerprint"]])[-100:], indent=2), encoding="utf-8")
                os.replace(registry, history_file)
            except OSError:
                # Session remains valid; originality is also checked by the GM.
                pass
        return session

    @staticmethod
    def _write_new(path, data):
        with Path(path).open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())

    @contextmanager
    def _writer_lock(self):
        lock = self.root / "state.lock"
        try:
            with lock.open("x", encoding="utf-8") as stream:
                stream.write(str(os.getpid()))
                stream.flush()
        except FileExistsError as exc:
            raise GameError("another writer holds this game; retry after it completes") from exc
        try:
            yield
        finally:
            lock.unlink(missing_ok=True)

    @classmethod
    def open(cls, root):
        root = Path(root)
        try:
            secret = (root / "key.bin").read_bytes()
            raw = (root / "state.json").read_bytes()
            canon = json.loads((root / "canon.json").read_text(encoding="utf-8"))
            state = json.loads(raw)
        except (OSError, ValueError) as exc:
            raise GameError(f"missing or damaged save: {exc}") from exc
        session = cls(root, state, secret, canon)
        session._verify()
        return session

    @classmethod
    def recover(cls, root, checkpoint):
        """Explicit rollback to an authentic checkpoint, preserving damaged state."""
        root = Path(root).resolve()
        chosen = Path(checkpoint).resolve()
        backups = (root / "backups").resolve()
        if not chosen.is_relative_to(backups) or not chosen.name.startswith("seq-"):
            raise GameError("checkpoint must be a file inside this game's backups folder")
        try:
            state = json.loads(chosen.read_text(encoding="utf-8"))
            secret = (root / "key.bin").read_bytes()
            canon = json.loads((root / "canon.json").read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise GameError(f"invalid checkpoint: {exc}") from exc
        session = cls(root, state, secret, canon)
        session._verify()
        target = root / "state.json"
        with session._writer_lock():
            original = target.read_bytes() if target.exists() else None
            quarantine = root / "backups" / f"quarantined-{secrets.token_hex(8)}.json"
            if original is not None:
                cls._write_new(quarantine, original)
            current_sequence = session.state["_runtime"]["sequence"]
            future = [p for p in (root / "backups").glob("seq-*.json")
                      if p.stem.removeprefix("seq-").isdigit()
                      and int(p.stem.removeprefix("seq-")) > current_sequence]
            if future:
                abandoned = root / "backups" / f"abandoned-{secrets.token_hex(8)}"
                abandoned.mkdir()
                for previous in future:
                    previous.replace(abandoned / previous.name)
            session._commit_snapshot()
        return session

    def _mac(self, state):
        candidate = copy.deepcopy(state)
        candidate["_runtime"]["state_mac"] = None
        return hmac.new(self.secret, canonical_bytes(candidate), hashlib.sha256).hexdigest()

    def _verify(self):
        try:
            validate_save(self.state)
        except ValueError as exc:
            raise GameError(str(exc)) from exc
        if self.state["kind"] != "full" or self.state["rules_version"] != "4.0":
            raise GameError("incompatible or public save")
        if hashlib.sha256(canonical_bytes(self.canon)).hexdigest() != self.state["CANON"]["seal"]:
            raise GameError("canon seal mismatch")
        if self.state["CANON"]["facts"] != self.canon:
            raise GameError("canonical facts changed")
        meta = self.state["_runtime"]
        if not hmac.compare_digest(meta.get("state_mac") or "", self._mac(self.state)):
            raise GameError("state authentication failed")
        head = "GENESIS"
        events = self.state["EVENTS"]["history"]
        for number, entry in enumerate(events, 1):
            body = {k: v for k, v in entry.items() if k != "hash"}
            calculated = hashlib.sha256((head + ":").encode("ascii") + canonical_bytes(body)).hexdigest()
            if entry.get("hash") != calculated or entry.get("seq") != number:
                raise GameError(f"history broken at event {number}")
            head = calculated
        if head != meta["history_head"] or meta["sequence"] != len(events):
            raise GameError("history head mismatch")
        self._verify_state()

    @staticmethod
    def _valid_item(key, row):
        if not isinstance(key, str) or not key:
            raise GameError("invalid item ID")
        _dict(row, "item")
        if not isinstance(row.get("name"), str) or not row["name"]:
            raise GameError("item has no name")
        _int(row.get("quantity"), "item quantity", 0)
        bonus = _int(row.get("bonus", 0), "item bonus")
        if not 0 <= bonus <= 2:
            raise GameError("item bonus out of bounds")
        if not isinstance(row.get("skills", []), list):
            raise GameError("item skills must be a list")

    def _verify_state(self):
        _validate_profiles(self.state["RULES"].get("intellectual_complexity", "balanced"),
                           self.state["STYLE"].get("narrative_maturity", "literary"))
        for row in self.state["CHARACTER"]["resources"].values():
            if type(row.get("current")) is not int or type(row.get("maximum")) is not int or not 0 <= row["current"] <= row["maximum"]:
                raise GameError("resource invariant violated")
        for k, item in self.state["CHARACTER"]["inventory"].items():
            self._valid_item(k, item)
        fate = self.state["CHARACTER"]["fate"]
        if any(type(fate.get(k)) is not int for k in ("initial", "remaining")) or not 0 <= fate["remaining"] <= fate["initial"]:
            raise GameError("invalid fate balance")
        for row in self.state["WORLD"]["clocks"].values():
            if type(row.get("current")) is not int or type(row.get("maximum")) is not int or not 0 <= row["current"] <= row["maximum"]:
                raise GameError("invalid clock progress")

    def _commit_snapshot(self):
        self.state["_runtime"]["state_mac"] = self._mac(self.state)
        self._verify()
        target = self.root / "state.json"
        staging = self.root / "state.tmp"
        with staging.open("wb") as stream:
            stream.write(canonical_bytes(self.state))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(staging, target)

    def checkpoint(self):
        self._verify()
        self._check_current()
        target = self.root / "backups" / f"seq-{self.state['_runtime']['sequence']:06d}.json"
        if not target.exists():
            self._write_new(target, (self.root / "state.json").read_bytes())
        return target

    def _check_current(self):
        try:
            latest = json.loads((self.root / "state.json").read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise GameError(f"current save damaged: {exc}") from exc
        try:
            latest_mac = latest["_runtime"]["state_mac"]
            if not hmac.compare_digest(latest_mac or "", self._mac(latest)):
                raise GameError("current save authentication failed")
        except (KeyError, TypeError) as exc:
            raise GameError("current save metadata damaged") from exc
        if latest.get("_runtime", {}).get("state_mac") != self.state["_runtime"]["state_mac"]:
            raise GameError("stale game session; reload before editing")

    def apply(self, command):
        """Apply a single command; failures leave the in-memory and on-disk state unchanged."""
        _dict(command, "command")
        if command.get("type") in ("inspect", "inventory", "status", "export"):
            return self._read(command)
        with self._writer_lock():
            self._check_current()
            previous = self.state
            self.state = copy.deepcopy(previous)
            try:
                result = self._mutate(command)
                self._verify_state()
                if self.state["CANON"]["facts"] != self.canon:
                    raise GameError("attempt to modify canon")
                self._event(command["type"], result)
                self._commit_snapshot()
            except Exception:
                self.state = previous
                raise
        if self.state["turn"] and self.state["turn"] % 10 == 0:
            try:
                self.checkpoint()
            except (OSError, GameError) as exc:
                result["checkpoint_warning"] = str(exc)
        return result

    def _event(self, action, result):
        meta = self.state["_runtime"]
        body = {"seq": meta["sequence"] + 1, "type": action,
                "turn": self.state["turn"], "time": self.state["time"], "result": result}
        digest = hashlib.sha256((meta["history_head"] + ":").encode("ascii") + canonical_bytes(body)).hexdigest()
        self.state["EVENTS"]["history"].append({**body, "hash": digest})
        meta["sequence"] += 1
        meta["history_head"] = digest

    def _item_hints(self, skill):
        return [{"id": k, "name": v["name"], "bonus": v.get("bonus", 0),
                 "quantity": v["quantity"]} for k, v in self.state["CHARACTER"]["inventory"].items()
                if v["quantity"] > 0 and skill in v.get("skills", [])]

    def _prepare(self, command):
        ident = command.get("id")
        if not isinstance(ident, str) or not ident or ident in self.state["EVENTS"]["checks"]:
            raise GameError("missing or duplicate check ID")
        skill = command.get("skill")
        if skill not in self.state["CHARACTER"]["skills"]:
            raise GameError("unknown skill")
        dc = _int(command.get("base_dc"), "base_dc", 1)
        situation = command.get("situation", 0)
        validate_situation(situation)
        used = command.get("item_id")
        item_bonus = 0
        if used is not None:
            item = self.state["CHARACTER"]["inventory"].get(used)
            if not item or item["quantity"] < 1 or skill not in item.get("skills", []):
                raise GameError("item unavailable or not relevant to the skill")
            item_bonus = item.get("bonus", 0)
        # The item is part of the same bounded situational modifier.
        situation = min(4, situation + item_bonus)
        mode = self.state["RULES"]["difficulty"]
        effective = effective_dc(dc, mode["offset"])
        stakes = _dict(command.get("stakes", {}), "stakes")
        if command.get("lethal"):
            if self.state["RULES"]["age_band"] < 13 or mode["mode"] == "easy":
                raise GameError("lethal stakes forbidden for this age or difficulty")
        item_charge = 1 if used is not None and self.state["CHARACTER"]["inventory"][used].get("consumable") else 0
        for key in ("success", "failure", "serious_failure", "significant", "exceptional"):
            if key in stakes:
                self._validate_effect(stakes[key])
                for resource, delta in stakes[key].get("resources", {}).items():
                    row = self.state["CHARACTER"]["resources"].get(resource)
                    if row is None or not 0 <= row["current"] + delta <= row["maximum"]:
                        raise GameError("precommitted resource cost is impossible")
                for item_id, row in self.state["CHARACTER"]["inventory"].items():
                    amount = stakes[key].get("items", {}).get(item_id, 0)
                    if row["quantity"] + amount - (item_charge if item_id == used else 0) < 0:
                        raise GameError("precommitted inventory cost is impossible")
                if any(item_id not in self.state["CHARACTER"]["inventory"] for item_id in stakes[key].get("items", {})):
                    raise GameError("precommitted inventory item is unknown")
        return {"id": ident, "label": command.get("label", "Action"), "skill": skill,
                "base_dc": dc, "dc": effective, "situation": situation,
                "item_id": used, "item_cost": item_charge, "item_hints": self._item_hints(skill),
                "lethal": bool(command.get("lethal", False)),
                "chance": success_probability(effective, self.state["CHARACTER"]["skills"][skill], situation),
                "stakes": copy.deepcopy(stakes), "time_cost": _int(command.get("time_cost", 1), "time_cost", 0)}

    @staticmethod
    def _validate_effect(effect):
        _dict(effect, "effect")
        for k in ("resources", "items"):
            values = _dict(effect.get(k, {}), k)
            for value in values.values():
                _int(value, f"{k} delta")

    def _resolve(self, check, mode, die=None):
        checks = self.state["EVENTS"]["checks"]
        if check["id"] in checks:
            raise GameError("check already resolved")
        if mode == "fate":
            remaining = self.state["CHARACTER"]["fate"]["remaining"]
            if remaining < 1:
                raise GameError("no fate points")
            die = _int(die, "fate die", 1)
            if die > 20:
                raise GameError("fate die must be 1..20")
        elif mode == "roll":
            if die is not None:
                raise GameError("cannot supply a random die result")
            die = secrets.randbelow(20) + 1
        else:
            raise GameError("mode must be roll or fate")
        resolved = _resolve(check["dc"], self.state["CHARACTER"]["skills"][check["skill"]], check["situation"], die)
        grade = resolved["grade"]
        effect = check["stakes"].get(grade, check["stakes"].get("success" if resolved["margin"] >= 0 else "failure", {}))
        self._apply_effect(effect)
        if check["item_id"] is not None:
            row = self.state["CHARACTER"]["inventory"][check["item_id"]]
            if row.get("consumable", False):
                row["quantity"] -= 1
        if mode == "fate":
            self.state["CHARACTER"]["fate"]["remaining"] -= 1
            self.state["EVENTS"]["spends"][check["id"]] = {"die": die, "cost": 1}
        record = {**check, "result": resolved, "source": mode}
        checks[check["id"]] = record
        if (mode == "roll" and self.state["RULES"]["difficulty"]["mode"] == "adaptive"):
            adaptive = self.state["RULES"]["adaptive"]
            adaptive["ids"].append(check["id"])
            size = ADAPTIVE_WINDOWS[self.state["_runtime"]["duration"]]
            if len(adaptive["ids"]) == size:
                low = any(row.get("critical") and row["maximum"] > 0 and
                          4 * row["current"] <= row["maximum"]
                          for row in self.state["CHARACTER"]["resources"].values())
                successes = sum(checks[k]["result"]["margin"] >= 0 for k in adaptive["ids"])
                diff = self.state["RULES"]["difficulty"]
                old = diff["offset"]
                diff["offset"] = adaptive_step(old, successes, low, adaptive.get("path_available", True), size)
                adaptive["processed"].append({"checks": list(adaptive["ids"]), "before": old,
                                               "after": diff["offset"], "successes": successes})
                adaptive["ids"] = []
        self._advance(check["time_cost"])
        self.state["turn"] += 1
        return {"check_id": check["id"], "result": resolved, "source": mode,
                "fate_remaining": self.state["CHARACTER"]["fate"]["remaining"],
                "time": self.state["time"], "turn": self.state["turn"]}

    def _apply_effect(self, effect):
        self._validate_effect(effect)
        for k, delta in effect.get("resources", {}).items():
            row = self.state["CHARACTER"]["resources"].get(k)
            if row is None or not 0 <= row["current"] + delta <= row["maximum"]:
                raise GameError("resource effect outside bounds")
            row["current"] += delta
        for k, delta in effect.get("items", {}).items():
            row = self.state["CHARACTER"]["inventory"].get(k)
            if row is None or row["quantity"] + delta < 0:
                raise GameError("inventory effect outside bounds")
            row["quantity"] += delta

    def _advance(self, count):
        self.state["time"] += count
        world = self.state["WORLD"]
        for key, row in sorted(world["pending"].items(), key=lambda pair: (pair[1]["due"], pair[0])):
            if row["status"] != "pending" or row["due"] > self.state["time"]:
                continue
            row["status"] = "done"
            row["resolved_at"] = row["due"]
            if row.get("type") == "npc" and row["source"] in self.state["NPC"]:
                self.state["NPC"][row["source"]]["last_step"] = row["description"]
            if key in self.state["EVENTS"]["triggers"]:
                raise GameError("duplicate global event ID")
            self.state["EVENTS"]["triggers"][key] = {"at": row["due"], "result": row["description"]}

    def _mutate(self, cmd):
        kind = cmd.get("type")
        if kind == "offer":
            if self.state["_runtime"]["pending_check"]:
                raise GameError("pending check must be resolved first")
            if self.state["RULES"]["menu"]:
                raise GameError("menu was already shown; resolve an option or explicitly clear it")
            choices = cmd.get("options", [])
            if not isinstance(choices, list) or not 1 <= len(choices) <= 8:
                raise GameError("options must contain 1..8 choices")
            prepared = [self._prepare(x) for x in choices]
            if len({x["id"] for x in prepared}) != len(prepared):
                raise GameError("duplicate action ID")
            self.state["RULES"]["menu"] = {x["id"]: x for x in prepared}
            return {"menu": prepared}
        if kind == "clear_menu":
            reason = cmd.get("reason")
            if not isinstance(reason, str) or not reason.strip():
                raise GameError("clearing shown menu requires a reason")
            if self.state["_runtime"]["pending_check"]:
                raise GameError("resolve pending free check first")
            self.state["RULES"]["menu"] = {}
            return {"menu_cleared": True, "reason": reason}
        if kind == "propose":
            if self.state["_runtime"]["pending_check"]:
                raise GameError("another check is pending")
            prepared = self._prepare(cmd)
            self.state["_runtime"]["pending_check"] = prepared
            return {"confirmation_required": True, "check": prepared,
                    "options": ["roll", "fate", "cancel"]}
        if kind in ("choose", "confirm"):
            if kind == "choose":
                ident = cmd.get("id")
                check = self.state["RULES"]["menu"].get(ident)
                if not check:
                    raise GameError("not a current offered option")
            else:
                check = self.state["_runtime"]["pending_check"]
                if not check or cmd.get("id") != check["id"]:
                    raise GameError("no matching proposed check")
                if cmd.get("mode") == "cancel":
                    self.state["_runtime"]["pending_check"] = None
                    return {"cancelled": check["id"], "time": self.state["time"]}
            result = self._resolve(check, cmd.get("mode", "roll"), cmd.get("die"))
            self.state["RULES"]["menu"] = {}
            self.state["_runtime"]["pending_check"] = None
            return result
        if kind == "tick":
            ticks = _int(cmd.get("count"), "count", 1)
            if ticks > 10000 or self.state["_runtime"]["pending_check"]:
                raise GameError("tick refused")
            self._advance(ticks)
            self.state["RULES"]["menu"] = {}
            self.state["turn"] += 1
            return {"time": self.state["time"], "turn": self.state["turn"]}
        if kind == "narrative_profile":
            allowed = {"type", "intellectual_complexity", "narrative_maturity"}
            if not set(cmd) <= allowed or len(cmd) < 2:
                raise GameError("expected narrative profile settings only")
            rules, style = self.state["RULES"], self.state["STYLE"]
            depth = cmd.get("intellectual_complexity", rules.get("intellectual_complexity", "balanced"))
            maturity = cmd.get("narrative_maturity", style.get("narrative_maturity", "literary"))
            _validate_profiles(depth, maturity)
            if "intellectual_complexity" in cmd:
                rules["intellectual_complexity"] = depth
            if "narrative_maturity" in cmd:
                style["narrative_maturity"] = maturity
            return {"intellectual_complexity": rules.get("intellectual_complexity"),
                    "narrative_maturity": style.get("narrative_maturity")}
        if kind == "rest":
            if self.state["_runtime"]["pending_check"]:
                raise GameError("cannot rest before settling pending check")
            hours = _int(cmd.get("time_cost"), "rest time", 1)
            if hours == 0:
                raise GameError("rest requires a nonzero time cost")
            amounts = _dict(cmd.get("restore"), "rest recovery")
            recovered = {}
            multiplier = self.state["RULES"]["difficulty"]["recovery_percent"]
            for ident, base in amounts.items():
                base = _int(base, "recovery amount", 0)
                row = self.state["CHARACTER"]["resources"].get(ident)
                if not row or not row.get("recoverable"):
                    raise GameError("resource cannot recover through rest")
                restored = 0 if base == 0 else max(1, base * multiplier // 100)
                actual = min(restored, row["maximum"] - row["current"])
                row["current"] += actual
                recovered[ident] = actual
            self._advance(hours)
            self.state["RULES"]["menu"] = {}
            self.state["turn"] += 1
            return {"recovered": recovered, "time": self.state["time"]}
        if kind == "clock_add":
            ident = cmd.get("id")
            if not isinstance(ident, str) or not ident or ident in self.state["WORLD"]["clocks"]:
                raise GameError("duplicate or invalid clock")
            maximum = _int(cmd.get("maximum"), "maximum", 1)
            self.state["WORLD"]["clocks"][ident] = {"current": 0, "maximum": maximum,
                "trigger": cmd.get("trigger", ""), "result": cmd.get("result", ""),
                "visible": bool(cmd.get("visible", False)),
                "public_label": cmd.get("public_label"), "status": "open"}
            return {"clock": ident, "maximum": maximum}
        if kind == "clock_trigger":
            ident, trigger_id = cmd.get("id"), cmd.get("trigger_id")
            row = self.state["WORLD"]["clocks"].get(ident)
            if not row or row["status"] != "open" or not isinstance(trigger_id, str) or not trigger_id:
                raise GameError("invalid clock trigger")
            if trigger_id in self.state["EVENTS"]["triggers"] or trigger_id in self.state["WORLD"]["pending"]:
                raise GameError("trigger already applied")
            if cmd.get("cause") != row["trigger"]:
                raise GameError("unregistered clock cause")
            row["current"] = min(row["maximum"], row["current"] + 1)
            if row["current"] == row["maximum"]:
                row["status"] = "complete"
            self.state["EVENTS"]["triggers"][trigger_id] = {"clock": ident}
            self.state["RULES"]["menu"] = {}
            return {"clock": ident, "progress": row["current"], "status": row["status"]}
        if kind == "schedule":
            ident = cmd.get("id")
            if not isinstance(ident, str) or not ident or ident in self.state["WORLD"]["pending"] or ident in self.state["EVENTS"]["triggers"]:
                raise GameError("duplicate event")
            due = _int(cmd.get("due"), "due", self.state["time"])
            if not isinstance(cmd.get("description"), str) or not cmd["description"]:
                raise GameError("empty future event")
            self.state["WORLD"]["pending"][ident] = {"due": due, "status": "pending",
                "source": cmd.get("source"), "description": cmd["description"],
                "visible": bool(cmd.get("visible", False)),
                "public_label": cmd.get("public_label"), "type": "world"}
            return {"scheduled": ident, "due": due}
        if kind == "npc_plan":
            who = cmd.get("npc")
            npc = self.state["NPC"].get(who)
            if npc is None or not isinstance(cmd.get("next_step"), str) or not cmd["next_step"]:
                raise GameError("invalid NPC plan")
            ident = cmd.get("id")
            if not isinstance(ident, str) or not ident or ident in self.state["WORLD"]["pending"] or ident in self.state["EVENTS"]["triggers"]:
                raise GameError("duplicate NPC plan event")
            due = _int(cmd.get("due"), "due", self.state["time"])
            npc["next_step"] = cmd["next_step"]
            self.state["WORLD"]["pending"][ident] = {"due": due, "status": "pending",
                "source": who, "description": cmd["next_step"],
                "visible": bool(cmd.get("visible", False)),
                "public_label": cmd.get("public_label"), "type": "npc"}
            return {"npc": who, "scheduled": ident, "due": due}
        if kind == "knowledge":
            ident, fact = cmd.get("npc"), cmd.get("fact")
            npc = self.state["NPC"].get(ident)
            if npc is None or not isinstance(fact, str) or not fact or fact not in self.canon:
                raise GameError("NPC or canonical fact unknown")
            source = cmd.get("source")
            if not isinstance(source, str) or not source:
                raise GameError("knowledge needs causal source")
            npc["knowledge"][fact] = source
            return {"npc": ident, "known_fact": fact, "source": source}
        if kind == "npc_seen":
            ident = cmd.get("npc")
            npc = self.state["NPC"].get(ident)
            if npc is None:
                raise GameError("unknown NPC")
            npc["visible"] = True
            return {"visible_npc": ident}
        if kind == "award":
            ident, skill, task = cmd.get("check_id"), cmd.get("skill"), cmd.get("task_id")
            record = self.state["EVENTS"]["checks"].get(ident)
            if not record or record["skill"] != skill or record["source"] != "roll" or record["result"]["margin"] < 0 or not (record["result"]["margin"] >= 5 or record["base_dc"] >= 15):
                raise GameError("achievement is not supported by a significant random check")
            if not isinstance(task, str) or not task:
                raise GameError("missing task ID")
            row = self.state["CHARACTER"]["progress"].setdefault(skill, {"tasks": [], "checks": [], "points": 0})
            if task in row["tasks"] or ident in row["checks"] or self.state["CHARACTER"]["skills"][skill] >= 6:
                raise GameError("duplicate task/check or maximum skill")
            row["tasks"].append(task)
            row["checks"].append(ident)
            row["points"] += 1
            if row["points"] >= 3:
                row["points"] -= 3
                self.state["CHARACTER"]["skills"][skill] += 1
            return {"skill": skill, "value": self.state["CHARACTER"]["skills"][skill], "progress": row["points"]}
        if kind == "chapter":
            name = cmd.get("id")
            if not isinstance(name, str) or not name or name == self.state["chapter"]:
                raise GameError("chapter must change")
            milestone = cmd.get("milestone_id")
            processed = self.state["_runtime"].setdefault("chapter_milestones", [])
            if not isinstance(milestone, str) or not milestone or milestone not in self.state["EVENTS"]["triggers"] or milestone in processed:
                raise GameError("chapter change requires a new completed world milestone")
            processed.append(milestone)
            self.state["chapter"] = name
            fate = self.state["CHARACTER"]["fate"]
            if self.state["_runtime"]["duration"] in ("campaign", "open"):
                fate["remaining"] = fate["initial"]
                fate["chapter"] = name
            return {"chapter": name, "fate_remaining": fate["remaining"]}
        raise GameError("unknown command")

    def _read(self, cmd):
        kind = cmd["type"]
        if kind == "inventory":
            return copy.deepcopy(self.state["CHARACTER"]["inventory"])
        if kind == "status":
            return {"turn": self.state["turn"], "time": self.state["time"],
                    "intellectual_complexity": self.state["RULES"].get("intellectual_complexity"),
                    "narrative_maturity": self.state["STYLE"].get("narrative_maturity"),
                    "skills": copy.deepcopy(self.state["CHARACTER"]["skills"]),
                    "resources": copy.deepcopy(self.state["CHARACTER"]["resources"]),
                    "fate": copy.deepcopy(self.state["CHARACTER"]["fate"]),
                    "pending_check": copy.deepcopy(self.state["_runtime"]["pending_check"]),
                    "menu": copy.deepcopy(self.state["RULES"]["menu"])}
        if kind == "inspect":
            return {"game_id": self.state["game_id"], "turn": self.state["turn"],
                    "time": self.state["time"],
                    "clocks": {k: {"current": v["current"], "maximum": v["maximum"],
                                     "status": v["status"], "label": v.get("public_label")}
                               for k, v in self.state["WORLD"]["clocks"].items() if v.get("visible")},
                    "due": [{"id": k, "due": v["due"], "status": v["status"],
                             "label": v.get("public_label")}
                            for k, v in self.state["WORLD"]["pending"].items()
                            if v["status"] == "done" and v.get("visible")],
                    "npc": {k: {"seen": True, "public_goal": v.get("public_goal")}
                            for k, v in self.state["NPC"].items() if v.get("visible")}}
        if kind == "export":
            if cmd.get("full"):
                return copy.deepcopy(self.state)
            result = copy.deepcopy(self.state)
            result["kind"] = "public"
            result["CANON"]["facts"] = None
            result["CANON"]["provenance"] = {}
            result["NPC"] = {k: {"goal": v.get("public_goal"), "knowledge": None} for k, v in result["NPC"].items() if v.get("visible")}
            result["QUESTS"] = {k: v for k, v in result["QUESTS"].items() if isinstance(v, dict) and v.get("visible")}
            for key in ("locations", "factions"):
                result["WORLD"][key] = {k: v for k, v in result["WORLD"][key].items() if isinstance(v, dict) and v.get("visible")}
            result["WORLD"]["clocks"] = {k: {"current": v["current"], "maximum": v["maximum"], "status": v["status"],
                                              "label": v.get("public_label")}
                                         for k, v in result["WORLD"]["clocks"].items() if v.get("visible")}
            result["WORLD"]["pending"] = {k: {"due": v["due"], "status": v["status"],
                                               "label": v.get("public_label")}
                                           for k, v in result["WORLD"]["pending"].items() if v.get("visible")}
            result["EVENTS"] = {"checks": {}, "spends": {}, "triggers": {}, "history": []}
            result["RULES"]["menu"] = {}
            result["STYLE"]["profiles"] = {}
            result["STYLE"]["references"] = {}
            result["RESONANCE"]["motifs"] = []
            result["RESONANCE"]["events"] = {}
            result["_runtime"] = {"public_only": True}
            return result
        raise GameError("unsupported read operation")
