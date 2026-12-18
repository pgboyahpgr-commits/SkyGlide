# Local navigation drafts

**No key, no model download:** use the built-in English intent model. Voice standby is a separate opt-in; typed drafts work without the microphone. Try “Draft a plan to bring up the calculator then place it in the middle.” In Windows-controls mode, supported spoken paraphrases can also work without “draft a plan.”

The nearest-exemplar model uses original phrase examples, weighted token similarity, a minimum match, separation from the runner-up and a unique semantic anchor per clause. It is a limited intent classifier, not a general language or vision model. Its 15 choices cover opening Notepad, Calculator and three known folders, window placement, scrolling, and zoom. It cannot launch arbitrary executables or issue general commands.

**Optional language model:** Install Ollama yourself and fetch `qwen2.5:1.5b` with `ollama pull qwen2.5:1.5b`. The [Ollama listing](https://ollama.com/library/qwen2.5:1.5b) gives a 986 MB Q4_K_M download, not the total RAM requirement. [Qwen’s source checkpoint](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) is Apache-2.0. SkyGlide neither bundles nor downloads these weights. Internet access is required for a fresh install; memory use and speed depend on hardware.

Enable **Tools → Draft navigation by voice → Try my local Ollama model** for this session. With the “Draft a plan …” prefix, qualifying phrasing that the built-in model cannot classify goes to the fixed Ollama chat endpoint on 127.0.0.1:11434. The model tag is fixed, redirects are blocked, and no proxy or API key is used. Only request text is sent, never screenshots, titles, history, or microphone recordings. Use a trusted local server: SkyGlide cannot control whether another local process logs or forwards requests. The opt-in clears on lock or restart. Stop discards in-flight results; it cannot retract text a user already sent to a local server. There is no hosted fallback. Other explicitly chosen providers are unaffected.

The model uses [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs). The client independently checks completion, fields, intent count, and allowed IDs against the original clauses. It converts IDs into existing reviewed navigation steps; it never treats model prose, paths, keys or coordinates as instructions. Each step requires fresh approval. Stop, changed targets, malformed output or an unavailable server cannot authorize an action.

## Verification

- `node --test tests/local-drafts.test.js`: held-out paraphrases for the 15 intents, ambiguity/refusal, malformed and mismatched replies.
- `python tests/local_drafts_panel.py`: real assembled panel, mocked OS/microphone/provider. Verifies opt-in, visible review, cancellation, no remote fallback, and locking.
- To test the optional weights on Windows, start Ollama, enable the checkbox, say “Draft a plan to kindly bring up calculator then position it on the right,” and inspect both steps. Stop before approving. Repeat with Ollama closed: no cloud fallback or OS input should occur.
- The optional weights have not been benchmarked live or on a physical Windows microphone. Fixture timings are not end-to-end latency or accuracy measurements.
