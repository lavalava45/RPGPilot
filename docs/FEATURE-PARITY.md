# Feature parity — Unified Experience

| Feature | Canonical rules | Standalone | Enhanced/runtime |
|---|---|---|---|
| Dice, Fate, odds | 03-mechanics | Precommit and ledger | Authoritative CLI |
| Inventory | 03-mechanics | Item affordances, bounded bonus and costs | Same rules plus validated quantities |
| NPC agency, clocks, consequences | 02-world | Compact causal ledger | Scheduled events and clocks |
| Canon | 02-world | Immutable facts, honest checkpoint limits | Authenticated snapshots |
| Story quality | 02-world | Qualitative preflight | Structural preflight plus qualitative review |
| Age, intellectual depth, narrative maturity | 01-core, 02-world, 04-literature | Independent profiles, depth/genre gate | Same rules plus persisted profile values and required decision/tone evidence |
| Adaptive difficulty | 03-mechanics | Full rules | adaptive module and runtime |
| Visuals | 05-interface | Full rules | visual module |
| Personalization | 04-literature | Explicit opt-in | personalization module |
| Save/restore | 05-interface | Portable state | persistence module and runtime |

Code tests verify mechanics and generated rule parity, not model compliance. Run the behavioral fixtures separately. Never claim equivalent reliability without evidence.
