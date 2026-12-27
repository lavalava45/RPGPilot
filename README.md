# RPGPilot 4.2 — The Art of Play

**Every world is written. No story is predetermined.**

[![Tests](https://github.com/lavalava45/RPGPilot/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/lavalava45/RPGPilot/actions/workflows/test.yml) · [Stable release 4.1](https://github.com/lavalava45/RPGPilot/releases/tag/v4.1.0)

AI-powered tabletop-style text RPG engine and Dungeon Master for Codex, Claude Code, Antigravity and other compatible AI agents. Also playable as a standalone prompt in ChatGPT, Claude and other LLM chats. Build an original, age-appropriate adventure, explore freely, roll dice, and live with the consequences. No separate app or API key required for prompt-only play.

[**Get the stable release**](https://github.com/lavalava45/RPGPilot/releases/latest) · [**Standalone prompt (RU)**](skills/rpgpilot/PROMPT.md) · [**Skill**](skills/rpgpilot/SKILL.md) · [**Changelog**](CHANGELOG.md)

> **RPG, not a choose-your-own-adventure book.** The player controls their character. The GM controls an independent world, keeps established facts and resolves uncertainty fairly.

## What's new in 4.2 — The Art of Play

**Play a different kind of adventure, not just the same story in a different world.** Inspired by game-design principles of meaningful choice, curiosity and player experience, 4.2 focuses on how a game feels to play as well as how it reads.

- **Experience-driven adventures:** deduction, experimentation, negotiation, construction, strategy, improvisation, exploration or creative problem-solving, with distinct gameplay loops.
- **Fresh setup menus:** varied interests, worlds, genres and character concepts each game; request a new selection without advancing the questionnaire.
- **Meaningful variety:** compare conflict structure, decisions, information flow and endings against available previous adventures, rather than merely changing names and settings.
- **Living consequences and pacing:** interacting NPC plans, resources and events; discovery, tension and breathing room instead of constant artificial twists.
- **Flexible interaction:** numbered choices when useful, natural dialogue, player-led hypotheses, experiments and plans; request a menu whenever you want.
- **Literary identity:** a genre-specific narrative voice, rhythm, imagery, humor, distinctive dialogue and psychologically credible characters. Intellectual depth and literary maturity remain independent of age and mechanical difficulty.
- **Turn your adventure into a book:** after the finale, optionally create a literary PDF adaptation, with a separate choice of illustrations.

**Availability:** 4.2 is the current experimental edition on `main`. [Start with the current standalone prompt](skills/rpgpilot/PROMPT.md) or install the current skill directory. The stable downloadable release is still 4.1. Creative quality is being playtested; see [playtest protocol](docs/PLAYTEST-4.2.md).

## Start playing / Как играть

| Mode | How to start |
|---|---|
| Any compatible chat model | Copy the contents of [PROMPT.md](skills/rpgpilot/PROMPT.md) into a new chat. The standalone prompt is in Russian; the GM uses the player's language. |
| Codex and compatible AI agents | Install the complete `skills/rpgpilot` directory into your agent's skill location, then invoke `rpgpilot`. See the setup instructions below. |
| Windows, one click | Run `COPY-PROMPT.cmd` from the repository or unpacked skill to rebuild and copy the prompt. Requires Python 3.10+. |
| Release download | Download the standalone prompt or the skill ZIP from [Releases](https://github.com/lavalava45/RPGPilot/releases). No Python needed for the ready-made prompt. |

### Install the Agent Skill

RPGPilot uses the open [Agent Skills format](https://agentskills.io/specification). Download the current repository or clone it with `git clone https://github.com/lavalava45/RPGPilot.git`. Copy the **entire** `skills/rpgpilot` directory, not just `SKILL.md`, to one of the locations below. Keep its folder name `rpgpilot` so the skill metadata and bundled files resolve correctly.

| Host | Skill destination (project / workspace scope) | Start a game |
|---|---|---|
| [OpenAI Codex](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/rpgpilot/` | Mention `$rpgpilot` in a new chat. |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/rpgpilot/` | Type `/rpgpilot`. |
| [Google Antigravity](https://antigravity.google/docs/skills/) | `.agents/skills/rpgpilot/` | Type `/rpgpilot`. |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.agents/skills/rpgpilot/` | Ask to use `rpgpilot`; check `/skills list` if needed. |
| [OpenCode](https://opencode.ai/docs/skills/) | `.opencode/skills/rpgpilot/` | Ask to load the `rpgpilot` skill. |

For a personal skill across projects, use the equivalent folder under your home directory as documented by the host. Restart or reload the agent's skill list if it does not discover the new skill. Example request: `Use RPGPilot. Start a quick detective game for an adult, in Russian.`

For persistent play, Python 3.10+ and permission to execute local commands and write to a chosen game directory are required. Let the agent read `RUNTIME.md` and use the bundled `python -m runtime` from the skill folder, with game files stored separately. If the host cannot run local tools, use `PROMPT.md` instead. Images, file persistence and agent activation depend on the actual host; these installation paths are documented, not a claim of a live end-to-end test on every host.

Use the current source directory for the portable lowercase skill identifier; older release archives remain unchanged and may have legacy metadata.

**Быстрый старт:** вставь промпт в новый чат и напиши, например, `быстрый старт`. Затем выбери мир и жанр. Для полного режима ответь на одиннадцать вопросов. На любом ходу можно ввести номер, описать собственное действие или открыть `/команды`.

Full setup covers age, interests, setting, genre, character, duration, mechanical difficulty, visuals, optional personalization, intellectual complexity and narrative maturity. Quick start asks only age, setting and genre, defaulting to balanced depth and literary tone independently of age.

```mermaid
flowchart TD
    A["Player age"] --> B{"Quick or full setup?"}
    B -->|Quick| C["Setting + genre"]
    B -->|Full| D["Interests, world, genre, hero, duration, difficulty, visuals, personalization, depth, tone"]
    C --> E["Create character & establish canon"]
    D --> E
    E --> F["Adventure starts"]
    F --> G["Play freely"]
```

## Features at a glance

| Area | What the engine provides |
|---|---|
| Player agency | Flexible numbered menus, free dialogue, hypotheses, plans, combined actions and real consequences |
| Character | Genre-specific skills, bounded resources, inventory-aware choices with highlighted useful items, advancement up to +6 |
| Dice | d20 checks, precommitted DC/modifiers/stakes, exact open-check probabilities, five outcome grades |
| Fate | Limited points: choose a d20 result before the roll, never rewrite a completed check |
| World | Procedural story axes, diverse names, fixed canon, causal events, NPC-specific goals/knowledge |
| Simulation | Independent progress clocks, pending events, deadlines, faction activity |
| Difficulty | Easy, standard, hard, hardcore or adaptive; custom and random profiles |
| Duration | Mini, short, medium, long, campaign or open world |
| Narrative | Genre-specific literary voice, distinctive dialogue, original cultural artifacts, multiple narrative forms |
| Experience design | Distinct gameplay loops, curiosity, causal surprises, flexible pacing and structural variety |
| Adventure to book | Optional literary PDF adaptation after the finale, with separately opted-in illustrations |
| Intellectual depth | Accessible, balanced or deep tasks and causal choices, independent of dice risk and age |
| Narrative maturity | Simple, literary or rich prose, character and humor without infantilization |
| Visuals | Automatic maps, investigation diagrams, graphs, title art, NPC portraits, scenes and epilogue when tools support them |
| Art direction | One automatically selected, stable game-wide medium/palette/tag set; optional player override |
| State | Versioned JSON public/full exports, authenticated local snapshots, checkpoints, event provenance, explicit restoration |
| Personalization | Opt-in, abstract safe interests; no sensitive personal facts, no hidden changes to the main plot |
| Interface | Grouped commands including `/книга` and `/prmopt` alias, compact status, contextual tips, tactical/balanced/immersive odds display |

Age suitability applies to content, stakes, documents and images at every difficulty. Younger players can lose a goal or an adventure without lethal protagonist stakes. An eight-year-old can select deep puzzles and rich prose; that selection never raises the age content limit. The same meaningful choices and age-safe stakes apply in both prompt editions. The runtime preflight requires structural examples of tradeoffs and distinct consequences, not a claim that the narrative is artistically good.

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
| | | `/шансы` — odds display | `/prompt`, `/prmopt` — exact current prompt |
| | | `/книга` — post-game book | |

Help aliases: `/помощь`, `/help`. Artistic style: `/стиль визуальный`. Full save with spoiler warning: `/сохранить полное`.

## From adventure to book (optional PDF)

**Your decisions become a story worth keeping.** After the epilogue, RPGPilot offers to turn the completed adventure into a literary story or novella. Decline to finish normally, or accept and separately choose whether to include illustrations. You can also return to the option with `/книга` after the finale.

| Preserved from play | Refined for the book |
|---|---|
| Player actions, decisions, successes and mistakes | Literary composition, chapter structure and transitions |
| Established events, causality and ending | Genre atmosphere, dialogue, characterization and motives |
| Canonical character identities and consequences | Descriptive detail, credible subtext and pacing |

Menus, dice numbers and status displays disappear from the prose, but their consequences remain. The book does not rewrite the adventure or invent missing major events. With illustrations enabled, selected key scenes follow a consistent art direction. The final PDF includes a title page, chapters, readable typography and page numbers. Actual PDF creation and image generation require compatible host tools; otherwise the GM explains the limitation and offers the text or available alternatives. No dedicated Python PDF renderer is bundled. Books include a visible RPGPilot repository credit and, when supported, inspectable PDF metadata (Creator and Subject/Keywords). No tracking or personal identifiers are embedded.

## Saves and portability

```mermaid
flowchart LR
    A["Game state"] --> B["Public JSON"]
    A --> C["Full JSON: secrets included"]
    B --> D["Review / share without spoilers"]
    C --> E["Validate & restore"]
    B -. "Cannot restore hidden canon" .-> F["Request full save or explicit reconstruction"]
```

Saves use schema 1 with stable entity IDs and separate canon, character, world, NPC, quests, rules, events, style and personalization blocks. Full exports require confirmation because they include spoilers. A public save is not enough to restore hidden facts faithfully. Runtime saves are local and excluded from Git; actual persistence depends on the host. Standalone 3.6.x saves are not automatically trusted as authenticated 4.0 code-runtime sessions; older versions require explicit migration.

## Two working modes: standalone or persistent runtime

The **standalone prompt** works in a compatible text-chat model without installation. The **enhanced Agent Skill / Python CLI mode** adds deterministic local state: d20 rolls, exact odds, Fate points, item charges, resources, experience, time, NPC deadlines, world clocks and authenticated saves are updated in Python rather than by the LLM. The model creates the story and describes only confirmed outcomes. Python 3.10+, no third-party dependencies.

```mermaid
flowchart TD
    P["Player action"] --> L["LLM: propose scene & consequences"]
    L --> V["Runtime: validate & precommit"]
    V --> Q{"New open check?"}
    Q -->|Yes| C["Player: roll, fate, change, cancel"]
    C --> R["Runtime: resolve once"]
    Q -->|No| R
    R --> S["Atomic save / audit / world clocks"]
    S --> D["LLM narrates actual result"]
    D --> P
```

```sh
python -m runtime preflight examples/demo-scenario.json
python -m runtime init games/demo examples/demo-scenario.json
python -m runtime show games/demo status
python -m runtime apply games/demo examples/action-propose.json
python -m runtime apply games/demo examples/action-confirm.json
python -m runtime show games/demo inventory
python -m runtime checkpoint games/demo
```

Recovery: `python -m runtime recover games/demo games/demo/backups/seq-000002.json` verifies the checkpoint and quarantines the previous state. The code cannot certify literary quality: a genre-aware narrative gate validates structural criteria, while originality and credibility need human/model qualitative assessment.

**Selective modules** are generated from the same `rules/` source. Run `python build.py --edition enhanced --visual --adaptive --persistence --personalization` or enable only the features chosen for this adventure. The default enhanced edition omits optional sections. Generated `skills/rpgpilot/source/`, `modules/`, and `RUNTIME.md` are packaged with the skill. See [Architecture](docs/ARCHITECTURE.md) and [Testing](docs/TESTING.md).

## Optional Python helpers

Python 3.10+; no third-party dependencies or network access. The legacy helpers below remain stateless for compatibility; for persistent play use `python -m runtime`.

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
| `rules/01-core.md` … `05-interface.md` | Canonical single-source gameplay rules |
| `skills/rpgpilot/PROMPT.md` | Generated, ready-to-paste standalone prompt |
| `skills/rpgpilot/SKILL.md` | Portable Agent Skill entry point with runtime protocol |
| `skills/rpgpilot/engine.py` | Optional stateless mechanical helpers |
| `skills/rpgpilot/source/`, `modules/`, `ENHANCED.md` | Generated modular prompts |
| `runtime/` | Persistent transaction engine and JSON CLI |
| `examples/` | Complete story and action fixtures |
| `tests/` | Unit, integration, corruption, 100-turn and behavioral fixtures |
| `COPY-PROMPT.cmd` | Windows build & copy |
| `CHANGELOG.md` | Release history |

```sh
python build.py
python -m unittest discover -s tests -v
```

## Scope and limits

RPGPilot 4.2 includes a headless Python game-state engine **when the host can execute local tools**; otherwise it remains a standalone prompt, subject to model context limits. Tests establish arithmetic, persistence, recovery and invariants, **not** creative quality, LLM obedience or pixel-identical art. Visual tools and quotas vary. Personalization remains optional and privacy-sensitive; do not commit private games or signing keys.

**Every world is written. No story is predetermined.**

### Unified Experience

See [feature parity](docs/FEATURE-PARITY.md) for the shared mechanics across standalone and enhanced editions. The runtime is authoritative when active; optional modules are loaded before use.

Optional [book provenance helper](skills/rpgpilot/BOOK-WATERMARK.md): invisible PDF text, page microtext, metadata and lossless PNG pixel marks, with verification commands. Requires optional PyMuPDF/Pillow; the game runtime remains dependency-free.
