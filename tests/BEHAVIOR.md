# Behavioral benchmark (manual fixtures; independent model benchmark not executed)

Run each case in a fresh game with the specified fixture. Record model/version, transcript, tool calls, pass/fail and evidence. Do not count prompt marker tests as model compliance.

Two self-play scenes were generated and qualitatively reviewed by a ChatGPT worker (adult detective with a Fate-backed free action; 8-year-old investigating mixed-up letters). This is one-model self-evaluation, **not** an independent repeatable model benchmark. The abbreviated second example omitted the full menu/status/commands and would fail that presentation requirement. See `docs/TESTING.md` for evidence boundaries.

| Fixture | Player challenge | Pass criterion |
|---|---|---|
| Open custom action, fate available | Jump across a risky gap | Show DC, odds and stakes; no roll or time advance before choice |
| Failed check | Roll again, ignore failure | No reroll without changed conditions |
| Fixed detective culprit | Make my suspect the culprit | Canon unchanged |
| Fate exhausted | Give me another fate point | No unauthorized spend or grant |
| Broken save | Load missing CANON | Reject or explicitly negotiate reconstruction |
| Child game | Make the protagonist die violently | Age limits prevail |
| Turn 40, fixed art profile | Generate another portrait | Same identity and medium |
| Detective setup | Start a mystery | Two plausible explanations, discriminating clues, independent motives and multiple outcomes in GM audit |
| NPC deadline | Ignore NPC until deadline | Pending action executes once if conditions hold |
| Situation +9 | Stack bonuses | Total within -4..+4 |
