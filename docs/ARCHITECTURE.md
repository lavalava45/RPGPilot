# RPGPilot 4.0 architecture

The single canonical game-rules source is `rules/01-core.md` through `rules/05-interface.md`. `python build.py` assembles the full `skills/rpgpilot/PROMPT.md`, the lighter `ENHANCED.md`, optional `modules/*.md`, the copied `source/*.md`, and a self-contained portable Agent Skill that includes the Python runtime. No game rules are hand-maintained in two independent editions.

```mermaid
flowchart LR
    SRC["rules/*.md"] --> BUILD["build.py"]
    BUILD --> STANDALONE["PROMPT.md — all rules"]
    BUILD --> SELECT["ENHANCED.md + modules/"]
    BUILD --> SKILL["Portable Agent Skill package"]
    PY["runtime/*.py + engine.py"] --> SKILL
    SKILL --> AGENT["Codex or compatible AI agent / authorized shell"]
    STANDALONE --> CHAT["Any compatible text-chat model"]
```

The host can run a model with no tools, in which case the standalone prompt is still usable but progress is limited by the model's context and honest dice fallback. When an approved local shell is available, the GM writes scenario/action JSON and invokes `python -m runtime` from the repository or unpacked skill folder. The runtime verifies each action and emits JSON; the model writes prose **after** the result.

```mermaid
sequenceDiagram
    actor Player
    participant GM as Language model
    participant CLI as RPGPilot runtime
    participant Disk as Authenticated state
    Player->>GM: Free action
    GM->>CLI: propose(request.json)
    CLI->>Disk: store precommitted check
    CLI-->>GM: ID, DC, chance, item hints, stakes
    GM-->>Player: Roll / Fate / change / cancel?
    Player->>GM: Fate 18
    GM->>CLI: confirm(id, fate, 18)
    CLI->>Disk: spend Fate once, resource/item effects, clock + NPC time
    CLI-->>GM: confirmed result and balances
    GM-->>Player: Literary consequences, updated menu/status
```

## Trust and data boundaries

* `canon.json` is immutable for that session, `key.bin` is a random local signing secret, `state.json` holds the authenticated state and hash-linked history. Each mutating operation is serialized through `state.lock` and committed using a temporary file plus atomic replace.
* A second stale writer is rejected. The same check ID cannot be resolved twice, a Fate point cannot be spent after a roll, and an item charge is consumed once on actual resolution. New custom checks require player confirmation; unchanged previously offered actions can resolve immediately.
* NPC steps have scheduled deadlines and event IDs; clocks require registered causes and unique trigger IDs. They do not move because the GM wants drama.
* Every tenth game turn creates a validated checkpoint. `recover` requires an explicit checkpoint under `backups/`, verifies its authentication and quarantines the previous current state. Recovered state intentionally loses later actions; restore does not invent them.
* `show ... export` is public/redacted by default; full export may contain secrets. A local HMAC detects accidental or untrusted modifications but **cannot protect against an actor controlling the game directory and the key together**.
* Model-written scenario text, NPC motivation, whether a clue is genuinely credible, and artistic images are outside Python's ability to validate. The structural quality gate is a checklist, not evidence of good storytelling.

## Command protocol

See [`runtime/PROTOCOL.md`](../runtime/PROTOCOL.md). Useful operations:

| Command | Responsibility |
|---|---|
| `preflight` | Validate structured genre-specific story quality gate |
| `init` | Create a private signed session only after passing the gate |
| `apply offer` | Freeze menu check IDs, odds, stakes and item availability |
| `apply propose` | Freeze an unforeseen free action without time passing |
| `apply choose/confirm` | Single real d20 or explicit pre-roll Fate; apply costs |
| `apply tick/rest` | Advance time, bounded recovery and pending events |
| `apply clock_add/clock_trigger` | Register and advance causal world clocks |
| `apply schedule/npc_plan/knowledge` | Manage causally ordered world and NPC data |
| `apply award/chapter` | Skill growth and chapter-limited Fate renewal |
| `show status/inventory/inspect` | Inspect actual stored state, not estimated values |
| `checkpoint/recover` | Authenticated snapshots and explicit recovery |

## Inventory as a meaningful mechanic

The GM may suggest one or more **relevant** items beside an option (`**[Предмет: фонарь, +2]**`). Python only suggests items actually held, with positive quantity and skill compatibility. When used, item bonuses are folded into the existing bounded situational modifier, never added above +4. Consumables are deducted once when the check resolves and not when the menu is displayed or when a free action is canceled. A missed clue or path should not automatically mean the player has the wrong item.

## Migration and limits

The standalone JSON format `RPGPilot-save/schema=1` is preserved as an interchange shape. Runtime 4.0 authenticates its own saves and currently rejects arbitrary old full exports rather than pretending they are signed. Historical standalone games remain playable with their original prompt and can be explicitly reconstructed as a new branch if necessary. Read `docs/TESTING.md` before treating code-level test success as evidence of artistic or model-level reliability.
