# Built-in command understanding: scope and verification

SkyGlide's built-in planner uses its own compact English phrase examples and token weights, bundled as JavaScript. There is no model file to fetch, API key to enter, model server to start, or separate inference package. These examples produce a **navigation draft**, not an action: supported steps go through normal approval. The separate screen-ink grammar resolves only explicit, bounded on-screen marks. An annotation's words are literal, even when they look like commands.

A complete affirmative clause must identify exactly one supported operation before either the built-in planner or an optional local model can return that operation. A matching keyword is not enough. Describing a window, mentioning two targets, unsupported verbs, negation, alternatives, conditionals, and multiple actions jammed into one clause do not grant a step. This favors saying “No plan” over substituting an action the user did not ask for.

## Hand-written challenge set

Run this from the repository root with Node.js 22 or newer:

```sh
node tests/local-drafts-evaluation.js
node --test tests/local-drafts-heldout.test.js
# Add per-phrase results without changing the committed fixture:
SKYGLIDE_EVAL_DETAILS=1 node tests/local-drafts-evaluation.js
```

The fixed examples are in [the fixture](../tests/fixtures/local-drafts-heldout.json), separate from the intent model's phrase data. The positive set covers all 15 navigation labels and multi-step requests. The negative set mixes unsupported, non-command, misleading and ambiguous statements; each supplies a plausible structured ID reply to try at the optional-model boundary. Annotation cases check literal text, coordinate and label placement, clearing, and invalid or unsupported input using a fixed in-memory frame.

| Fixed text cases | Previous built-in path | Updated path |
|---|---:|---:|
| Complete, correctly ordered navigation plans | 10/38 | 27/38 |
| Wrong navigation plans on supported requests | 0/38 | 0/38 |
| Unsupported or ambiguous requests refused by the built-in planner | 38/39 | 39/39 |
| Unsupported or ambiguous requests whose optional-model reply was blocked | 22/39 | 39/39 |
| Exact screen-ink result or intended refusal | 13/13 | 13/13 |

The remaining 11 supported paraphrases got no plan. Figures are from text inputs at two code revisions, not a representative or independently sampled test population. They do not measure microphone recognition, native Windows execution, live visual understanding, or a larger model's accuracy. The optional-model row checks client validation against fixture replies, never a real model call. Future phrases or languages should add held-out cases as well as examples; keep review boundaries unchanged.

To reproduce the prior planner results, use the baseline ancestor with the same evaluator, fixture, and local annotation parser:

```sh
old=$(mktemp /tmp/skyglide-local-draft.XXXXXX.cjs)
git show 9dc8f07:ui/local-drafts.js > "$old"
node tests/local-drafts-evaluation.js "$old"
```
