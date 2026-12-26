# RPGPilot — Living Worlds

**Every world is written. No story is predetermined.**

AI-powered text RPG engine and AI Dungeon Master for ChatGPT, Claude and other LLMs. Play solo interactive fiction with real dice, persistent world rules, literary storytelling and optional maps. No separate app required for prompt-only play.

## Play
Copy [the current standalone prompt](skills/rpgpilot/PROMPT.md) into a new chat. Enter the player's age directly and choose full setup (nine questions) or quick start (age, setting and genre only). In COS, import the skill folder or its GitHub URL, then select RPGPilot in chat. Say `/prompt` to request the current standalone prompt without starting a game.

On Windows, double-click `COPY-PROMPT.cmd` to build and copy the current prompt to the clipboard. Python 3.10+ required. The standalone prompt is also committed for users without Python.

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

## Development
Run `python build.py` and `python -m unittest discover -s tests -v`. The numbered modules in rules/ are the canonical source. The skill package contains the generated prompt and optional Python helpers. Runtime saves are local and excluded from Git. Never publish personal game data.

This is the 3.6 implementation, not a validated long-campaign simulator. Programmatic checks cover helpers and packaging, not literary quality, image consistency or LLM compliance. Prompt-only play depends on the host's capabilities.
