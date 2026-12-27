# Changelog

## 4.1.1 — Age safety without infantilization

- Independent intellectual complexity and narrative maturity profiles, added as setup questions 10 and 11; quick start remains three answers, with balanced/literary defaults regardless of age.
- Story depth and genre preflight, including concrete tradeoffs, distinct consequences and comedy mechanisms. Structural checks do not measure artistic quality.
- Age-appropriate stakes remain unchanged; mechanical DC and resource profiles do not depend on narrative settings. New settings persist and can be explicitly changed for future scenes.
- Respectful prose and visual direction without automatic preschool stylization. Existing authenticated saves remain compatible; new scenario templates require preflight evidence.

## 4.1.0 — Unified Experience

- Explicit runtime versus standalone routing, no competing dice authorities.
- Load optional modules before use, including personalization.
- Shared item bonus ceiling, combined costs and creative item affordances.
- Compact standalone world ledger and parity regression tests.
- Save format and runtime rules_version remain 4.0 for compatibility.


## 4.0.0 — Living Worlds Runtime

- Preserve the complete, ready-to-paste standalone prompt and a portable Agent Skill, while adding an opt-in modular enhanced edition built from the same numbered rules source.
- New headless JSON CLI in `runtime/`: authenticated, atomic sessions; precommitted open and free-form checks; real d20, Fate, situational and inventory bonuses; consumable item charges; bounded resource and recovery effects; skill advancement; adaptive difficulty.
- Independent NPC deadlines and plans, private knowledge, causal world clocks, pending events, chapters tied to fulfilled milestones, non-spoiler exports, authenticated checkpoints and explicit branch-aware recovery.
- Genre-aware structural story preflight and optional anonymized fingerprints to reject repeat story cores. The structural gate is **not** a claim of literary quality.
- Meaningful inventory hints appear directly in action choices, without inventing or requiring items. Text-only, visual and personalization behavior remain opt-in as before, and art direction stays stable for the game.
- `/prmopt` alias for `/prompt` and a one-click Windows `COPY-PROMPT.cmd` supplied both at repository root and in the skill archive.
- Integration, regression, corruption, stale-writer, checkpoint-branch, portability and 100-turn tests; adversarial behavioral fixtures documented separately from the automatically verified code.

## 3.6.2 — Fair checks and story quality

Pre-roll confirmation for new open checks, bounded situational modifiers, genre-specific story quality gate, independent NPC plans and manual behavioral benchmark.

## 3.6.1 — Compact rules & consistent art direction

- Automatically choose a visual style once, lock it through chapters and restores, unless the player explicitly requests a change.
- Compact the standalone Russian rules without changing the 3.6 mechanics or save schema.
- Improve project documentation, diagrams and downloadable release packaging.

## New in 3.4
Action menus show the exact chance of success for openly known single d20 checks by default. Use /шансы to switch between tactical, balanced and immersive displays. Fate points allow the player to assign a die value (1–20) before a roll, once per point, e.g. `4, судьба 20`. Budgets are 1/2/3/4 for mini/short/medium/long games and 2 per chapter for campaigns/open worlds. No reroll, no automatic victory, no carryover between chapters.

Optional Python helper examples (from repository root):

- `python skills/rpgpilot/engine.py probability 15 --skill 1` → 35%.
- `python skills/rpgpilot/engine.py fate-budget short` → 2 points.
- `python skills/rpgpilot/engine.py fate 15 --die 20 --remaining 2 --skill 1` → total 21, 1 point remaining.

Helpers are stateless; the game master must persist the balance and check identity, prevent duplicate spends and enforce pre-roll authorisation.

## New in 3.4.1
The player sees a short command introduction before the first scene, a compact command strip under each turn's status and contextual tips when new options become useful. Type /команды, /помощь or /help for the full command reference at any point, including during setup or a pause. Help never advances game time or consumes resources.

## New in 3.4.2
Visual modes automatically trigger opening artwork, key NPC portraits and locations, scenes roughly every 3–5 turns, and an illustrated epilogue; maps and investigation diagrams update when known world facts change. The GM records a stable visual profile for the protagonist and recurring NPCs, reuses prior image references when supported, and changes appearance only for established story events or player-approved choices. Text-only mode stays text-only unless the player explicitly requests an image. If a tool or quota is unavailable, the GM explains the limitation and continues with text instead of pretending an image exists.

## New in 3.5
Player agency means freedom to attempt actions, not guaranteed outcomes. Safety, age suitability, canon, fair checks and causality take precedence over fulfilling wishes. Four fixed difficulty profiles use DC offsets −2/0/+2/+4, distinct starting consumables, recovery and failure stakes. Adaptive mode starts at standard and evaluates non-overlapping windows of six meaningful random checks, adjusting only not-yet-fixed future DCs. Explicit age bands prohibit lethal protagonist stakes for young children, including hardcore mode. Quick start is offered immediately alongside the direct age question.

Optional helper examples: `python skills/rpgpilot/engine.py difficulty hardcore`, `python skills/rpgpilot/engine.py effective-dc 12 4`, `python skills/rpgpilot/engine.py adaptive-step 0 5`. Helpers do not persist campaign state.

## New in 3.6
Art direction is chosen per game from setting, atmosphere, age and player preference (e.g. graphic novel, watercolor, stylized animation, film photography or abstract art). Each actual image prompt uses the same concrete visual tags plus scene details and three-layer character profiles. Specify a style in the visualization answer (`4, comic`) or use `/стиль визуальный`; no extra setup question.

Independent process clocks, pending events and NPC-specific knowledge make the world advance by established triggers. Checks, menu stakes and advancement are logged; hidden checks become auditable when revealed. Versioned JSON saves distinguish public exports from full saves; `/prompt` returns only literal available source. Adaptive windows are 4/6/8 checks with ±1 DC adjustments or ±2 on unanimous results. Command help is grouped and the rules end with a short turn contract.

Optional helpers: `python skills/rpgpilot/engine.py adaptive-window short`, `python skills/rpgpilot/engine.py adaptive-step 0 3 --window 4`, `python skills/rpgpilot/engine.py validate-save save.json` (schema shape only). 3.5 games should explicitly migrate, finishing existing adaptive windows under their original rules.

