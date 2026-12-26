---
name: "RPGPilot"
description: "Play RPGPilot 3.5 literary AI text RPGs with independent worlds, real dice, distinct difficulty profiles, age-appropriate stakes, quick or full setup, automatic maps and consistent illustrations; show command help and export the current standalone prompt."
---
# RPGPilot — Living Worlds
Every world is written. No story is predetermined.

Read PROMPT.md in this skill directory in full before playing. It is the authoritative generated standalone ruleset. For /prompt or a request for the current prompt, return its exact contents as a copyable artifact or text, without starting a game. Do not substitute this short SKILL.md. For a new game ask question 1; for a saved game restore state. Use the optional engine.py with Python 3.10+ when shell access is available; inspect its CLI help. Never claim a tool ran when it did not. Store game data only in an approved local game directory, not the skill package or Git. Use prompt-only fallbacks when tools are unavailable. Do not disclose hidden canon during play.

Use engine.py probability DC --skill N --situation N for an openly known single check; fate-budget DURATION for the initial allocation; and fate DC --die N --remaining N --skill N --situation N only for an explicitly authorised, unresolved check. These helpers are stateless. The GM must validate applicability, carry forward the actual remaining balance, and record the result and spend exactly once under the check ID in the game state. Do not run roll for an assigned fate value. If Python is unavailable, apply the same formula, budget and rules from PROMPT.md explicitly.

When the player enables a visual mode, follow the automatic event and turn schedule in PROMPT.md and use the real available visual tools; never merely promise an illustration or assume a tool is present. Persist visual character profiles, prior usable image references and illustration timing in STYLE. Text-only mode requires an explicit one-off visual request before generating an image.

Offer quick start in the initial direct age question. For difficulty, age-appropriate stakes and rule priority follow PROMPT.md. Optional helpers: engine.py difficulty MODE, effective-dc BASE_DC OFFSET, adaptive-step OFFSET SUCCESSES [--critical-low] [--no-path]. Pass the resulting effective DC to roll, probability and fate; never apply the offset twice. Only an adaptive game evaluates new six-check windows; track state and completed window IDs in the game, not in these stateless helpers.
