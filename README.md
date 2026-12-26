# RPGPilot — Living Worlds

**Every world is written. No story is predetermined.**

[![Tests](https://github.com/lavalava45/RPGPilot/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/lavalava45/RPGPilot/actions/workflows/test.yml) · [Release 3.6.1](https://github.com/lavalava45/RPGPilot/releases/tag/v3.6.1)

AI-powered tabletop-style text RPG engine and Dungeon Master for ChatGPT, Claude and other LLMs. Build an original, age-appropriate adventure in chat, explore freely, roll dice, and live with the consequences. No separate app or API key required for prompt-only play.

[**Get the latest release**](https://github.com/lavalava45/RPGPilot/releases/latest) · [**Standalone prompt (RU)**](skills/rpgpilot/PROMPT.md) · [**Skill**](skills/rpgpilot/SKILL.md) · [**Changelog**](CHANGELOG.md)

> **RPG, not a choose-your-own-adventure book.** The player controls their character. The GM controls an independent world, keeps established facts and resolves uncertainty fairly.

## Start playing / Как играть

| Mode | How to start |
|---|---|
| Any compatible chat model | Copy the contents of [PROMPT.md](skills/rpgpilot/PROMPT.md) into a new chat. The standalone prompt is in Russian; the GM uses the player's language. |
| Chat On Steroids (COS) | Import the `skills/rpgpilot` folder (or use the repository's skill import if supported), then select RPGPilot in chat. |
| Windows, one click | Run `COPY-PROMPT.cmd` from the repository to rebuild and copy the prompt. Requires Python 3.10+. |
| Release download | Download the standalone prompt or the skill ZIP from [Releases](https://github.com/lavalava45/RPGPilot/releases). No Python needed for the ready-made prompt. |

**Быстрый старт:** вставь промпт в новый чат и напиши, например, `52, быстрый старт`. Затем выбери мир и жанр. Для полного режима ответь на девять вопросов. На любом ходу можно ввести номер, описать собственное действие или открыть `/команды`.

Full setup covers age, interests, setting, genre, character, duration, difficulty, visuals and optional personalization. Quick start asks only age, setting and genre, using defaults for the rest.

```mermaid
flowchart TD
    A["Player age"] --> B{"Quick or full setup?"}
    B -->|Quick| C["Setting + genre"]
    B -->|Full| D["Interests, world, genre, hero, duration, difficulty, visuals, personalization"]
    C --> E["Create character & establish canon"]
    D --> E
    E --> F["Adventure starts"]
    F --> G["Play freely"]
```

## Features at a glance

| Area | What the engine provides |
|---|---|
| Player agency | Numbered action menu, free-form and combined actions, experimental strategies, real consequences |
| Character | Genre-specific skills, bounded resources, inventory, advancement up to +6 |
| Dice | d20 checks, precommitted DC/modifiers/stakes, exact open-check probabilities, five outcome grades |
| Fate | Limited points: choose a d20 result before the roll, never rewrite a completed check |
| World | Procedural story axes, diverse names, fixed canon, causal events, NPC-specific goals/knowledge |
| Simulation | Independent progress clocks, pending events, deadlines, faction activity |
| Difficulty | Easy, standard, hard, hardcore or adaptive; custom and random profiles |
| Duration | Mini, short, medium, long, campaign or open world |
| Narrative | Age-appropriate literary prose, dialogue, original cultural artifacts, multiple narrative forms |
| Visuals | Automatic maps, investigation diagrams, graphs, title art, NPC portraits, scenes and epilogue when tools support them |
| Art direction | One automatically selected, stable game-wide medium/palette/tag set; optional player override |
| State | Versioned JSON public/full exports, checkpoints, check IDs, event provenance, explicit restoration |
| Personalization | Opt-in, abstract safe interests; no sensitive personal facts, no hidden changes to the main plot |
| Interface | 21 grouped commands, compact status, contextual tips, tactical/balanced/immersive odds display |

Age suitability applies to prose, stakes, documents and images at every difficulty. Younger players can lose a goal or an adventure without lethal protagonist stakes. Adult games can remain challenging and serious.

## The game loop

```mermaid
flowchart TD
    A["Player action / free-form intent"] --> B{"Possible under canon?"}
    B -->|No| C["Explain constraints"]
    B -->|Yes| D{"Meaningful uncertainty?"}
    D -->|No| E["Resolve established consequences"]
    D -->|Yes| F["Commit DC, modifiers & stakes"]
    F --> G{"Fate declared before roll?"}
    G -->|Yes| H["Spend 1 fate point: assigned die"]
    G -->|No| I["Real d20 or agreed fallback"]
    H --> J["Resolve & record outcome"]
    I --> J
    E --> K["Advance time, NPCs, resources, clocks"]
    J --> K
    C --> L["Scene, status, available actions"]
    K --> L
    L --> A
```

The GM must not change a roll, a DC or established facts to force a preferred ending. A player may attempt anything permitted by the world, but success is not guaranteed.

### Checks and difficulty

For a single open check: **d20 + skill + situation ≥ DC**. The exact probability is calculated from the number of successful faces, with no automatic natural-1 or natural-20 override.

| Difficulty | DC offset | Starting consumables | Recovery | Stakes |
|---|---:|---:|---:|---|
| Easy | −2 | 125% | 125% | Nonlethal; fewer irreversible setbacks |
| Standard | 0 | 100% | 100% | Real losses and complications |
| Hard | +2 | 80% | 75% | Higher cost of failure |
| Hardcore | +4 | 65% | 50% | Severe consequences, age-dependent |
| Adaptive | starts at 0 | 100% | 100% | Standard stakes, future DC adjusts |

Adaptive mode evaluates non-overlapping windows of 4, 6 or 8 meaningful random checks (depending on game length), adjusts future uncommitted DCs by 1 or sometimes 2, and keeps the offset within −2…+4. Fixed modes do not silently adapt.

Fate budget: 1/2/3/4 points for mini/short/medium/long games, 2 per chapter for campaigns/open worlds. Example: `4, судьба 20` chooses option 4 with a pre-roll die value of 20; it can still fail if the total misses the DC.

### Independent world

```mermaid
flowchart LR
    A["Established canon"] --> W["World state"]
    T["Game time & player actions"] --> W
    N["NPC goals & individual knowledge"] --> W
    W --> C["Progress clocks"]
    W --> P["Pending events & deadlines"]
    C --> E["Triggered consequences"]
    P --> E
    E --> W
    W --> R["Player-visible scene"]
```

Clocks advance only on established triggers, not because the GM wants suspense. Important objects and truths are set before discovery; clues can have multiple paths. A real canon hash is available only with appropriate tools and private storage.

## Visuals: choose once, stay consistent

| Option | Automatic output |
|---|---|
| 1 — Text only | No automatic images |
| 2 — Functional | Maps, detective boards, relationship and progress diagrams |
| 3 — Artistic | Title screen, character portraits, key locations, scenes and epilogue |
| 4 — Both | Functional + artistic |

**Style is automatic by default.** RPGPilot chooses a fitting medium based on your world, genre, atmosphere and age. Comic, watercolor, film photography, 2D animation, ink, oil painting, abstract collage and other directions are possible. It locks the selection for the entire story, including chapter transitions and restores; only the player's explicit instruction changes it. You may optionally choose `4, comic` at setup or change it with `/стиль визуальный`.

```mermaid
flowchart LR
    A["Setting + genre + age"] --> B["Art Direction: choose once"]
    B --> C["Fixed medium, palette & 4–8 tags"]
    D["Character visual passport"] --> F["Image request"]
    E["Current scene & temporary state"] --> F
    C --> F
    F --> G["Available image generator"]
    G --> H["Illustration"]
    H -. "Reusable reference, if supported" .-> D
```

A three-layer character passport separates identity, canonical changes (clothes, equipment, scars), and temporary details (mud, fatigue, lighting). Automatic artistic images are scheduled at suitable events and approximately every 3–5 turns. Tools/quotas may vary; when unavailable, RPGPilot reports the limitation and continues in text. Absolute visual identity is not guaranteed by generative tools.

## Commands

Commands do not advance time, roll dice or spend resources. Natural-language requests work too.

| State | World & investigation | Media & settings | System |
|---|---|---|---|
| `/статус` — status | `/карта` — map | `/иллюстрация` — scene art | `/команды` — help |
| `/инвентарь` — inventory | `/связи` — relationships | `/титры` — title art | `/правила` — rules |
| `/навыки` — skills | `/улики` — clues | `/визуализация` — visual mode | `/пауза` — pause |
| `/судьба` — fate | `/журнал` — journal | `/персонализация` — personalization | `/сохранить` — export |
| `/график` — graph | | `/стиль` — style | `/загрузить` — load |
| | | `/шансы` — odds display | `/prompt` — exact current prompt |

Help aliases: `/помощь`, `/help`. Artistic style: `/стиль визуальный`. Full save with spoiler warning: `/сохранить полное`.

## Saves and portability

```mermaid
flowchart LR
    A["Game state"] --> B["Public JSON"]
    A --> C["Full JSON: secrets included"]
    B --> D["Review / share without spoilers"]
    C --> E["Validate & restore"]
    B -. "Cannot restore hidden canon" .-> F["Request full save or explicit reconstruction"]
```

Saves use schema 1 with stable entity IDs and separate canon, character, world, NPC, quests, rules, events, style and personalization blocks. Full exports require confirmation because they include spoilers. A public save is not enough to restore hidden facts faithfully. Runtime saves are local and excluded from Git; actual persistence depends on the host. Version 3.6 saves remain compatible with 3.6.1; older rules require explicit migration.

## Optional Python helpers

Python 3.10+; no third-party dependencies or network access. All helpers are stateless: the GM must record checks, balances and state transitions.

```sh
python skills/rpgpilot/engine.py probability 15 --skill 1
python skills/rpgpilot/engine.py roll 12 --skill 2
python skills/rpgpilot/engine.py fate 15 --die 20 --remaining 2 --skill 1
python skills/rpgpilot/engine.py difficulty hardcore
python skills/rpgpilot/engine.py adaptive-window short
python skills/rpgpilot/engine.py adaptive-step 0 3 --window 4
python skills/rpgpilot/engine.py validate-save save.json
```

The validator checks save shape, not semantic integrity or secrecy. If a compatible random-number tool is unavailable, the GM asks the player to roll or agree to a narrative mode rather than invent randomness.

## Project layout & development

| Path | Purpose |
|---|---|
| `rules/01-core.md` … `05-interface.md` | Canonical modular instructions |
| `skills/rpgpilot/PROMPT.md` | Generated, ready-to-paste standalone prompt |
| `skills/rpgpilot/SKILL.md` | Skill entry point |
| `skills/rpgpilot/engine.py` | Optional mechanical helpers |
| `tests/test_engine.py` | Automated tests |
| `COPY-PROMPT.cmd` | Windows build & copy |
| `CHANGELOG.md` | Release history |

```sh
python build.py
python -m unittest discover -s tests -v
```

## Scope and limits

RPGPilot is a prompt-driven RPG framework, not a standalone executable game or fully deterministic simulator. Model compliance, context retention, persistence and image quality depend on the platform. Tests cover helper math, schema shape and packaging/rule checks; they do not prove faithful long campaigns or pixel-identical character images. Personalization is optional and restricted to safe abstract interests. No personal game data belongs in this repository.

**Every world is written. No story is predetermined.**
