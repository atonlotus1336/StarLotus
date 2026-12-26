# Third-party notices

StarLotus contains, adapts, invokes, or records provenance for third-party
software. The original licenses and notices for those components continue to
apply. See [the distribution guide](PRIVATE-DISTRIBUTION.md) for the scope of
the StarLotus license.

## Directly identified components

| Component | Relationship | License and attribution |
|---|---|---|
| [Hermes Agent Self-Evolution](https://github.com/NousResearch/hermes-agent-self-evolution) | Provenance only. The separate maintainer source tree is excluded from public downloads. | MIT; Copyright (c) 2026 Nous Research |
| [Prime Agent](https://github.com/PrimeIntellect-ai/prime-agent) | Pinned external source/runtime used by the governed Prime bridge | MIT; Copyright (c) 2025 Mario Zechner; Copyright (c) 2026 Prime Intellect |
| [Oh My Pi](https://github.com/can1357/oh-my-pi) (`@oh-my-pi/pi-coding-agent`) | Pinned OMP coding-sidecar dependency | MIT; Copyright (c) 2025 Mario Zechner; Copyright (c) 2025-2026 Can Bölük; Copyright (c) 2026 Stencil Labs, Inc. |
| [Herdr](https://github.com/herdrdev/herdr) | Pinned external reviewer-process host; binaries and upstream source are not bundled | Apache License 2.0; retain the upstream license and notices when redistributing Herdr itself |
| [DSPy](https://github.com/stanfordnlp/dspy) and [GEPA](https://github.com/gepa-ai/gepa) | Dependencies referenced by Hermes Agent Self-Evolution | MIT; consult each dependency's distributed metadata for its exact notice |
| [Darwinian Evolver](https://github.com/imbue-ai/darwinian_evolver) | Optional external CLI only; no source is bundled by this kit | AGPL-3.0; use remains subject to the upstream license |

## MIT permission notice

For the MIT-licensed components identified above, permission is granted, free
of charge, to any person obtaining a copy of the applicable software and
associated documentation files (the "Software"), to deal in the Software
without restriction, including without limitation the rights to use, copy,
modify, merge, publish, distribute, sublicense, and/or sell copies of the
Software, and to permit persons to whom the Software is furnished to do so,
subject to the following condition:

The applicable copyright notice and this permission notice shall be included
in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Transitive dependencies

Container and language-package dependencies retain their own licenses. Consult
the SBOM and package metadata shipped with the relevant artifact. This notice
records the directly identified components; it is not a representation that a
built image or dependency bundle has completed legal clearance.

## Optional Japanese learning deck

The Japanese vocabulary deck uses material from the JMdict dictionary by James
William Breen and the Electronic Dictionary Research and Development Group
(EDRDG), under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
[EDRDG license statement](https://www.edrdg.org/edrdg/licence.html)

Example sentences and translations retain their Tatoeba and Tanaka Corpus
credits. The Tatoeba export uses
[CC BY 2.0 France](https://creativecommons.org/licenses/by/2.0/fr/).
The Japanese ZIP contains `ATTRIBUTION.md` and `sources.jsonl` with
per-card sources, contributor credits and notes on adaptations. This data has
its own terms. The StarLotus application license guides distribution of the code.
