# RPGPilot — Living Worlds

**Every world is written. No story is predetermined.**

AI-powered text RPG engine and AI Dungeon Master for ChatGPT, Claude and other LLMs. Play solo interactive fiction with real dice, persistent world rules, literary storytelling and optional maps. No separate app required for prompt-only play.

## Play
Copy [the current standalone prompt](skills/rpgpilot/PROMPT.md) into a new chat. Answer nine numbered setup questions. In COS, import the skill folder or its GitHub URL, then select RPGPilot in chat. Say `/prompt` to request the current standalone prompt without starting a game.

On Windows, double-click `COPY-PROMPT.cmd` to build and copy the current prompt to the clipboard. Python 3.10+ required. The standalone prompt is also committed for users without Python.

## Development
Run `python build.py` and `python -m unittest discover -s tests -v`. The numbered modules in rules/ are the canonical source. The skill package contains the generated prompt and optional Python helpers. Runtime saves are local and excluded from Git. Never publish personal game data.

This is an initial 3.3 implementation, not a validated long-campaign simulator. Programmatic checks cover helpers and packaging, not literary quality or LLM compliance. Prompt-only play depends on the host's capabilities.
