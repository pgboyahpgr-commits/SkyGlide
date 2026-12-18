# Local navigation drafts

**No key, no model download:** use the built-in English intent model. Voice standby is a separate opt-in; typed drafts work without the microphone. Try “Draft a plan to bring up the calculator then place it in the middle.” In Windows-controls mode, supported spoken paraphrases can also work without “draft a plan.”

The nearest-exemplar model uses original phrase examples, weighted token similarity, a minimum match, separation from the runner-up and a unique semantic anchor per clause. It is a limited intent classifier, not a general language or vision model. Its 15 choices cover opening Notepad, Calculator and three known folders, window placement, scrolling, and zoom. It cannot launch arbitrary executables or issue general commands.

**Included in the full x64 installer:** [Qwen2.5 0.5B Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/blob/6dd44a1fb35d11b5d1b28902876ce3cc9e882d0e/qwen2.5-0.5b-instruct-q4_k_m.gguf) (491 MB, Apache-2.0) runs locally on a PC with AVX2. The built-in model handles familiar phrasing first. The bundled worker handles remaining eligible requests, returns only the allowed action IDs, and stops if canceled or timed out. No model download happens after installation. It uses two CPU threads to read the prompt on computers reporting at least four logical processors, and one thread to generate the draft; smaller machines use one throughout. This does not change microphone recognition or the reviewed action set. The portable ZIP has the built-in classifier, not the language model.

**Optional Ollama:** If you already use a separately installed Ollama runtime, pick one **local** model:

| Preset | Setup in a terminal | Published weight download |
| --- | --- | --- |
| Compact · Qwen2.5 1.5B | `ollama pull qwen2.5:1.5b` | [986 MB, Q4_K_M](https://ollama.com/library/qwen2.5:1.5b) |
| Expanded · Qwen3.5 4B | `ollama pull qwen3.5:4b-q4_K_M` | [3.3 GB, Q4_K_M](https://ollama.com/library/qwen3.5:4b-q4_K_M) |

Both upstream checkpoints ([1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct), [4B](https://huggingface.co/Qwen/Qwen3.5-4B)) are Apache-2.0. These two Ollama presets are neither bundled nor downloaded by SkyGlide. An initial model download needs internet. Download size is not the runtime RAM requirement. For a smaller download choose Compact; Expanded has more parameters, but has not been shown more accurate or faster on SkyGlide commands. On Expanded, SkyGlide [asks Ollama to turn off thinking](https://docs.ollama.com/capabilities/thinking) for the short classification response. SkyGlide does not use Qwen's vision capability.

Enable **Tools → Draft navigation by voice → Try my local Ollama model** for this session, then choose the model you installed. With “Draft a plan …”, eligible phrasing the built-in model cannot classify goes to the fixed Ollama chat endpoint on 127.0.0.1:11434. The native app only accepts the two listed presets. It never accepts a custom model tag or URL, follows redirects, uses a proxy, or sends an API key. Only request text is sent, never screenshots, titles, history, or microphone recordings. Use a trusted local server: SkyGlide cannot control whether another local process logs or forwards requests. The opt-in clears on lock or restart. Stop discards in-flight results; it cannot retract text a user already sent to a local server. There is no hosted fallback. Other explicitly chosen providers are unaffected.

The model uses [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs). The client independently checks completion, fields, intent count, and allowed IDs against the original clauses. It converts IDs into existing reviewed navigation steps; it never treats model prose, paths, keys or coordinates as instructions. Each step requires fresh approval. Stop, changed targets, malformed output or an unavailable server cannot authorize an action.

**Why these two?** Compact preserves the smallest supported setup. Expanded adds another local size tier without introducing a different backend or broader actions. [Ministral 3 3B](https://ollama.com/library/ministral-3:3b) is a plausible alternative at 3.0 GB, also Apache-2.0, not a third supported preset. A leaderboard cannot decide which works better for this app. Before changing defaults, use the same held-out command transcripts on the same Windows laptop, and compare correct complete plans, mistaken plans, refusals, and median/p95 time to visible review (cold and warm runs separately). Measure speech errors on real microphone input separately from intent classification.

## Verification

- `node --test tests/local-drafts.test.js`: held-out paraphrases for the 15 intents, ambiguity/refusal, malformed and mismatched replies.
- `python tests/local_plan_payload.py`: compile and exercise both native request shapes, strict preset selection and text limits; requires a C++17 compiler (no Ollama needed).
- `python tests/local_drafts_panel.py`: assembled panel with mocked OS, microphone, and model bridges. Verifies the bundled and opt-in routes, visible review, cancellation, no remote fallback, and locking.
- `python tests/bundled_planner.py <SkyPlan.exe> <model.gguf>`: real inference, strict inputs, and missing-weight handling with the packaged worker.
- `node tests/bundled-planner-eval.js <SkyPlan.exe> <model.gguf>`: additional held-out phrasing, pre-inference rejection, and one-shot worker timing.
- To test the optional weights on Windows, start Ollama, enable the checkbox, say “Draft a plan to kindly bring up calculator then position it on the right,” and inspect both steps. Stop before approving. Repeat with Ollama closed: no cloud fallback or OS input should occur.
- The optional weights have not been benchmarked live or on a physical Windows microphone. Fixture timings are not end-to-end latency or accuracy measurements.
