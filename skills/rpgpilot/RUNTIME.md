# RPGPilot 4.0 — mechanics protocol

**Game master = writing, dialogue, meaningful decisions, motives and scene content. Runtime = dice, odds, fate, inventory, resources, skill progression, time, NPC deadlines, clocks and save integrity.** Never infer a successful tool call from a prose description.

Run from the repository or from the installed `rpgpilot` skill folder. Python 3.10+, standard library only. The runtime is a CLI JSON boundary; an LLM host must have actual permission to write action files and invoke the CLI. The skill itself does not secretly acquire tool access.

1. Answer the eleven setup questions, or age/setting/genre quick start. Age, mechanical difficulty, intellectual depth and narrative maturity are independent; default to balanced depth and literary tone regardless of age. Select optional modules by actually loading the relevant file or generating the enhanced edition. Do not put real personal data in a scenario.
2. Prepare an original scenario JSON containing `game_id`, `age`, `duration`, `difficulty`, `story`, `canon`, `skills`, `resources`, `inventory`, `art_direction`, `intellectual_complexity` (`accessible`, `balanced`, `deep`) and `narrative_maturity` (`simple`, `literary`, `rich`). `story` requires distinct motives, multiple routes and outcomes, `depth_examples` (objects with `decision` and `alternatives` containing `approach`, `tradeoff`, `consequence`: accessible >=1 decision with >=2 alternatives, balanced >=2 with >=2, deep >=2 with >=3) and a nonempty `tone_example`. Comedy requires at least two distinct `humor_mechanisms`; detective mysteries additionally require competing explanations, discriminating clues and a possible reinterpretation. Test with `python -m runtime preflight scenario.json` and require `result.ready`. A structural pass is **not** a literary-quality pass; critically review actual tradeoffs, tone, age safety and premise before launch. Existing scenario JSON templates need the new story evidence, but authenticated old saves still load without new fields.
3. Initialize `python -m runtime init <approved/game/dir> scenario.json`. The directory must be empty. Do not initialize before preflight passes.
4. For a numbered menu, write an `offer` request with 1–8 precommitted options. Each check has `id`, `label`, `skill`, `base_dc`, `situation` (integer −4…4), optional `item_id`, `time_cost`, `stakes` and `lethal`. The runtime returns the exact `dc`, `chance`, applicable `item_hints` and `stakes`. Show relevant items in the option as `**[Предмет: название, +N]**`, not every item on every turn. An item may contribute up to +2, with the sum capped at +4. Use `choose` on a menu ID with `mode=roll` or `mode=fate,die=N`.
5. For an unforeseen free action, send `propose` with a unique check ID and the same check fields. **Stop without advancing game time.** Show the returned DC, chance, stakes and applicable item, then ask for roll, fate or cancel. Use `confirm` only after the player answers. Fate is the player's explicit choice before the die, never an after-the-fact replacement. If an action obviously succeeds/fails without a check, narrate the established outcome and advance appropriate world time with `tick` rather than invent a dice roll.
6. Use `schedule` for specific future consequences, `npc_plan` for a named NPC's next causally grounded step, `clock_add` and `clock_trigger` for pre-registered threat clocks (unique trigger IDs), `knowledge` to record a fact and its causal source, `award` for significant random-check milestones (one award per check ID), `rest` for bounded recoveries, and `chapter` for objective chapter transitions **only with a new completed `milestone_id`** recorded in triggers. Do not manufacture random pressure every turn.
7. Use `status`, `inventory`, `inspect` and `checkpoint` to inspect or preserve the actual game. Mutations are persisted atomically; a checksum/HMAC protects against accidental/untrusted modifications. At every tenth turn a checkpoint is created automatically. `recover` explicitly chooses a valid checkpoint inside the game's `backups` directory and quarantines the damaged current state. Recovery can undo turns after that checkpoint; it cannot reconstruct events that were never saved.
8. `show ... export` yields public JSON with hidden facts removed. Full exports contain spoilers and should be shared only on explicit request after warning. Public exports cannot restore the canonical secret truth. The runtime JSON is authoritative in enhanced mode. Do not import a manually edited save as trusted canon.
9. Explicit player requests to change intellectual depth or narrative maturity use `{"type":"narrative_profile","intellectual_complexity":"deep","narrative_maturity":"rich"}` (one or both settings). This changes future presentation and design only; it preserves current menu, pending check, time, age, difficulty and resources. Legacy missing settings are returned as null, not a fabricated preference. Do not automatically change profiles from dice results.

```powershell
python -m runtime preflight examples/demo-scenario.json
python -m runtime init games/demo examples/demo-scenario.json
python -m runtime show games/demo status
python -m runtime apply games/demo examples/action-propose.json
python -m runtime apply games/demo examples/action-confirm.json
python -m runtime checkpoint games/demo
python -m runtime recover games/demo games/demo/backups/seq-000010.json
```

Example request (write as UTF-8 JSON file):

```json
{"type":"propose","id":"CH-17","label":"Inspect the rusted valve","skill":"technology","base_dc":12,"situation":0,"item_id":"torch","time_cost":1,"stakes":{"success":{"resources":{"energy":-1}},"failure":{"resources":{"energy":-2}}}}
```

The runtime verifies arithmetic and transaction consistency, not whether a prose premise is plausible, an outcome feels meaningful, or an image is faithful. Evaluate these separately. Its local HMAC is not a cryptographic promise against an attacker who can change the key and all files. Do not claim a structural story gate proves literary quality.
