# Master Index · find the right instruction

Start with one Markdown page and a few entries. Each entry points to its canonical source. Keep instructions at the destination. The sample entries below refer to sections of this file so the example works in isolation.

| Use when | Entry | Availability | Target |
|---|---|---|---|
| Reviewing a release note | Release review | Available | [Release review](#release-review) |
| Checking terminology | Glossary check | Available | [Glossary check](#glossary-check) |
| Deploying a build | Deployment | Inactive | No active target |

### Try it

Ask the agent to use the table for “Check the wording of these product terms.” It should choose Glossary check. “Deploy this build” should report an inactive entry. “Resize a photo” should return no match. None of these requests should activate an extra tool.

### Release review

Compare each feature claim with its cited verification record. Flag unsupported claims.

### Glossary check

Check that each technical term has one consistent spelling. Return the inconsistent terms.

### Adapt it

Replace sample targets with relative links to your own files. Link the index once from the project entry page. Keep generated inventory separate from the curated page. Removing the entry link detaches the index.
