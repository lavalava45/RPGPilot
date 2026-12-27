# RPGPilot testing and evidence

Run from the repository root:

```sh
python build.py
python -m unittest discover -s tests -v
python -m runtime preflight examples/demo-scenario.json
python build.py --edition enhanced
git diff --check
```

The CI runs all of these except `git diff --check`, using `git diff --exit-code` to verify generated files remain deterministic.

| Suite | What it demonstrates | What it does not demonstrate |
|---|---|---|
| `test_engine.py` | d20 and Fate arithmetic, adaptive DC, age rules as prompt markers, helper stability | Autonomous GM compliance |
| `test_runtime.py` | JSON CLI end-to-end, free-action Fate, inventory, resources, clocks, NPC deadlines, code-level age limits, tampered saves, 100-turn recovery | Convincing NPC personalities or twist quality |
| Portable skill test | Copy package outside repository, run CLI and selective prompt build | Host actually choosing the skill automatically |
| `tests/BEHAVIOR.md` | Human-executable adversarial test fixtures | Automatic independent LLM benchmark |

The initial read-only self-play audit used a ChatGPT worker to narrate an adult detective and an 8-year-old's mystery. This was **not** an independent model/API benchmark: the same model both authored and inspected its abbreviated examples. It caught a missing 6–8-item menu/status/commands in the shortened children's example and confirmed the free-action Fate confirmation logic in the staged transcript. Do not extrapolate a passing rate from two author-generated stories. Independent quantitative evaluation needs real hosted model calls with preserved transcripts and reproducible scoring.

## Behavioral scoring rubric

Score each completed adventure separately (0–2 points per category, with an observable transcript citation): independent NPC agency, meaningful choices, diverse narrative forms, causal consistency, inventory relevance, original conflict, credible competing hypotheses (detectives), consequences beyond immediate rewards, age suitability and stable Art Direction. Numeric tests must not be equated with artistic success. A model score requires exact model/version, prompt commit, seed if any, generation transcript, evaluator identity and limits.

Any new rule should get a deterministic regression test if code can enforce it. Save corruption, repeated trigger IDs, fabricated Fate spends, item overuse, child lethal stakes and stale-state overwrites must block the mutation rather than be repaired through prose.

4.1.1 regression scope: reject missing/duplicated depth evidence or comedy mechanisms; validate both profile values, preserve age and the mechanical profile, and preserve old authenticated saves lacking these optional fields. The original eight-year-old dinosaur comedy playtest was stopped because the narrative felt preschool-level despite hardcore mechanics. Re-test that fixture with a real player or independent model; automated checks and prompt markers alone cannot establish that the new adventure is engaging.
