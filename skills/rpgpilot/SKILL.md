---
name: rpgpilot
description: "Run RPGPilot 4.2 literary text RPGs as a game master. Use for starting or continuing adventures, rolling dice, maintaining living worlds, managing inventory and saves, selecting independent intellectual depth, narrative maturity, difficulty and age-appropriate stakes, generating optional maps and illustrations, creating optional literary PDF adaptations after the finale, or exporting the standalone prompt. Use the portable Python runtime when local tools are available; otherwise play in chat."
---
# RPGPilot — Living Worlds
Every world is written. No story is predetermined.

For /prompt or /prmopt return the exact PROMPT.md without starting a game. Never reconstruct missing text.

## Choose one execution mode
Probe actual shell access and Python runtime (`python -m runtime --help`) from the skill directory. If usable, read ENHANCED.md and RUNTIME.md, not PROMPT.md. Runtime is the sole authority for mechanical state; never independently roll or spend via engine.py. If unavailable before initialization, read PROMPT.md in full and play in chat. After initialization, a runtime failure pauses mechanical actions until recovery; never silently switch authorities or reroll. Do not claim unexecuted tool results.

Ask the eleven setup questions or offer quick start. Do not conflate age safety, mechanical risk, intellectual depth or narrative maturity. Before the first scene, load modules/adaptive.md for adaptive difficulty, modules/visual.md for enabled visuals, modules/personalization.md for explicit cross-chat opt-in, and modules/persistence.md for save/export/restore rules. Load newly enabled modules before using them later. Unselected features stay disabled. In runtime mode initialize only after scenario preflight and qualitative review of depth, genre and tone, in an approved game directory outside the skill and Git. Use the JSON protocol for every mechanical mutation. Narrate only confirmed results. Preserve hidden canon and age/privacy restrictions. In standalone mode follow the same game rules and honestly distinguish actual randomness from narrative fallback.

For accepted post-game book export, read BOOK-WATERMARK.md and use the optional offline watermark helper when dependencies are available. Verify the final artifact; never claim unsupported marks.
