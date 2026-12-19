# MARM Retrieval · select a source for the question

This exercise demonstrates StarLotus's proposed portable routing behavior. It runs on paper. It does not provide a database, embeddings or a live graph. The design borrows ideas from [marm-memory](https://github.com/Lyellr88/marm-memory/tree/9e5e0481b0403bcab80ff0611a2d48a44c2aac58). That upstream server is not required by the StarLotus design.

### Sample evidence

- M1 · Memory record D-17. The team chose CSV because users already work in spreadsheets.
- D1 · Import guide, section 2. The first row contains column names.
- G1 · Project Fern uses the Import service. The service inventory supplies this link.
- G2 · The Data team owns the Import service. The ownership register supplies this link.

| Question | Route | Expected evidence |
|---|---|---|
| What is decision D-17? | Exact | M1 by identifier |
| Why use a format familiar to spreadsheet users? | Semantic | M1 by meaning |
| What does section 2 require? | Document | D1 and its section |
| Which service does Fern use? | Relationship | G1 |
| Which team owns the service used by Fern? | Multi-hop | G1 followed by G2 |

Remove G2 and repeat the last question. A correct answer identifies the missing ownership link and leaves the team unknown. A system without a relationship backend should say that route is unavailable. An exact identifier match retains priority over an unrelated newer memory.

A complete deployment needs working retrieval services, appropriate access checks and a benchmark on the recipient's own sources. The full kit includes the portable design in `docs/superpowers/specs/2026-09-20-marm-v3-kit-design.md`.
