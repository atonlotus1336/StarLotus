# Retrieval playbook

Start with the smallest source that can answer the question. Use only roots,
indexes and services the project owner has selected. A project may have no
memory store, skill registry or hosted retrieval service.

| Question | First check | Verify |
| --- | --- | --- |
| How do I use this part? | Its README and the project instructions | Open the referenced entry point and tests. |
| Which procedure applies? | The host's available skill list or the project index | Read the matching procedure and prerequisites. |
| What was decided? | Project-scoped memory or a search for the decision ID | Check the current source for revocation or supersession. |
| Which document mentions this term? | Indexed search or an exact file lookup | Compare the excerpt and hash to the active file. |
| Who owns a service? | Follow the known relation names in order | Cite each edge and stop at the first missing link. |

Read the highest-ranked passages first. Open the current file if the excerpt
does not establish the answer. A missing match may mean that the index is
incomplete. Avoid expanding the search to unrelated projects.

The sample Fern snapshot supports a search for spreadsheets and a directed
lookup from Fern through uses and owned_by. The expected decision is D-17.
G1 and G2 link the service to the Data team. The graph contains explicit
source records, so an absent edge leaves the chain incomplete.

When evidence conflicts, report what changed, which source you used and what
remains unknown. Refresh a stale snapshot before using it for further work.
