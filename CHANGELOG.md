# Changelog

All notable changes to the test suite and the harness.

**Versioning policy.** `SUITE_VERSION` versions the *test dataset*, not the code:

- **Minor/major bump** (`0.4` → `0.5`) — the tests or the methodology changed.
  The old data is archived first (`harness archive --as 0.4`) so live reports
  always show exactly one coherent dataset.
- **Patch bump** (`0.5.6` → `0.5.7`) — scoring fixes and presentation changes
  *within* a dataset. Patches never archive: the archive key is `major.minor`,
  so every `0.5.x` run aggregates into the same "0.5" dataset.
- **No bump** — run-engine, server, and UI changes that don't affect what is
  tested or how it is scored.

Scores are aggregated as the **mean of every scored run per model·task**, so
re-running a model fleshes its number out rather than replacing it; unscored
runs (crash / spiral / DNF) stay out of the mean.

**Changelog layout.** Only the top `## Unreleased` section holds pending work;
its entries are `###` subsections. When a version is cut, those subsections move
under the new `## x.y.z` header. So every `###` below a version number belongs to
that version — there is never an `## Unreleased` stranded between two releases.

---

## Unreleased

## 0.7.65 — Muse Spark 1.3 and closing field notes

- Mark the standard Muse Spark 1.3 configuration as frontier. Keep the Contributor route separate.
- Add seven overview findings based on saved task means, including frontier saturation, local model tradeoffs and the Nemotron comparison.
- Expand the story outline with supporting results and distinguish the closing audit from live coverage.

## 0.7.64 — Per-model gaps, Lightning routing and provider failures

- Plan, price and run only the missing tasks for each selected model in Gaps mode. Recheck coverage before launch and skip models with no selected gaps.
- Route new Nemotron 3.5 Lightning cloud requests through paid CoreWeave BF16 while retaining the original model history.
- Leave trials with only confirmed provider failures unscored and available for retry. Keep endpoint failures in uptime statistics and preserve scores for model failures.

## 0.7.63 — Streaming fallback and Nemotron Ultra routing

- Prevent duplicate Lightning requests after upstream failures. Only fall back to a non-streaming request when the endpoint explicitly rejects streaming before it starts. Record the fallback and deduct elapsed time from its timeout.
- Route all new Nemotron 3 Ultra 550B requests through paid KT NVFP4 on OpenRouter. Preserve the existing history and reprice earlier free usage for forecasts.

## 0.7.62 — New cloud and local models

- Register HY4.1 Flash, Kimi K3.2 Flash, Nemotron 3.5 Lightning Free and Super VL Free on OpenRouter with text sampling settings and pricing.
- Register local Nemotron 3.5 Lightning NVFP4 and Bolt IQ2_XXS. When LM Studio omits precision, read it from the GGUF header and verify the exact file on load.

## 0.7.61 — Moonshot registration and model controls

- Register Kimi K3.2 Flash separately on Moonshot and leave it disabled pending access. Apply documented pricing and fixed sampling settings when adding known K3 models.
- Preserve Moonshot tool calls across turns and show the inherited K3.2 reasoning default.
- Add an Enabled checkbox to the model registry and block changes to it during active runs.

## 0.7.60 — Effective throughput and reporting accuracy

- Calculate effective throughput from total output and full request duration across measured attempts. Show separate decode and prefill rates only when the runtime reports phase timings.
- Recalculate historical speeds from saved evidence across rankings, comparisons, profiles, downloads and archives. Preserve original scores and request records.
- Correct coverage, retry counts, perfect-trial statistics and comparison displays.

## 0.7.59 — Token Waster branding and Nemotron Ultra routing

- Use the faceted TW token in public and private headers and the bold TW mark in browser tabs. Both adapt to light and dark themes.
- Route Nemotron 3 Ultra's AG-008 through the paid KT NVFP4 endpoint. Keep the free route for other tasks, show the paid estimate before launch and record the route alongside the shared model history.

## 0.7.58 — OpenRouter balances

- Show the OpenRouter account balance and remaining API key allowance on Run, in cost confirmations, under Balances and spending, and in the run log. The spending guard continues to use the lower available amount.

## 0.7.57 — Dory2 reruns, isolated pytest and API billing links

- Read verified GGUF receipts from earlier standalone Dory2 runs and record precision in new runtime metadata. Reject missing or conflicting precision evidence.
- Let nested agent scripts import workspace packages and pytest. Add run_pytest for test collection inside the existing Windows sandbox. Record workspace-tools-v2 for matched comparisons.
- Link provider names to billing or account pages on Run, in cost confirmations and under Balances and spending, including when automatic balance checks fail.

## 0.7.56 — Per-model runtimes, Dory2 and website fixes

- Keep LM Studio as the default local loader. Run Dory2 BF16 on a dedicated llama.cpp server and verify the build, weights, context, loop settings and GPU placement before scoring.
- Account for Dory2's repeated layers in memory estimates and show its runtime and settings on Run and model profiles.
- Reduce header height and dismiss menus on outside clicks. Preserve text selection during live log updates, add Copy log and break Run details at separators.

## 0.7.55 — Model discovery, navigation and quantization findings

- Separate public results from private controls, add model search and task score strips to Overview, and support selecting two models across ranking filters.
- Add workload selection to Compare, simplify mobile rankings and bring live progress to the top of Run and Dashboard.
- Show LFM3 web app partial credit, the Bienenelfe memory tradeoff and score shifts between sweeps in field notes and story outlines. Link to matched comparisons and flag the shared GPU session without changing scores.

## 0.7.54 — Publishing performance and live progress

- Review and commit a single verified public export with the CLI's --review option. Refuse to commit if the staged tree changes during review.
- Show elapsed time, stages and file counts in the CLI and Manage results. Background publishing continues across browser refreshes.
- Combine report cleanup and script hashing in one pass, scan files with bounded parallel reads and retain the final security checks after pinning evidence links.

## 0.7.53 — Dependabot constraint discovery

- Move the existing Python pins to constraints.txt so Dependabot can follow the pip constraint reference. All 20 pinned versions remain unchanged.
- Include the constraints file in the public export and check that every direct dependency has an exact pin.

## 0.7.52 — Reasoning effort visibility

- Show recorded reasoning effort separately from documented model and provider defaults on public and private profiles. Identify mixed and unrecorded trial settings without inferring historical levels from current CLI settings.
- Display effort in run selection, startup logs, saved outputs, comparisons and downloads. Capture request metadata for future reports without changing model requests or scores.
- Outline controlled reasoning effort comparisons in docs/V0.8-PLAN.md.

## 0.7.51 — Site navigation, model browsing and report status

- Split the public and private reports into dedicated pages. Group header links by purpose, highlight the current page and preserve links to saved GGUF comparisons.
- Separate model registration, provider credentials, pricing, parameters, spending and server controls. Show API catalogs next to the provider selector and add model search to rankings and comparisons.
- Limit GPU memory selectors to 32 GiB while keeping larger context windows available.
- Show elapsed time while reports rebuild after a benchmark. Disable Stop during that phase so a completed run keeps its completion status.

## 0.7.50 — Phase 1B analytics and API cost forecasting

- Add shareable model report cards, failure costs, output budget usage, agent efficiency, difficulty and context breakdowns, repeat consistency and GPU efficiency to public and private reports. Compare selected tasks and inspect the cost of individual failures.
- Forecast API spend from matching task revisions and output limits. Prefer same-route history, identify fallback estimates and show high-cost and retry scenarios separately. Warn when recorded costs exceed the forecast and compare each completed cycle with its own estimate.
- Expand Overview field notes and add Muse Glimmer, Ornith and Fable 5.2 stories. Benchmark tasks, scoring and retry policies are unchanged.

## 0.7.49 — Phase 1 model profiles and completion metrics

- Show completion rates and scores on completed submissions alongside official results. Highlight category strengths, weaknesses and failure patterns without changing scores.
- Add copyable local settings, GGUF revision links and a GPU fit selector to model pages. Distinguish current presets from recorded settings.
- Expand Overview field notes with evidence links, copyable video briefs and optional YouTube reviews.

## 0.7.48 — Historical quantization comparisons

- Match historical trials by task and recorded settings. Average repeats within each shared setting, then give those settings equal weight per task. Unmatched trials stay in the ordinary results without disqualifying valid comparisons.
- Open matching trials by default in the output viewer. Keep inspection-only trials selectable and preserve links to specific runs.

## 0.7.47 — Side-by-side outputs and quantization summaries

- Compare saved responses and tool calls side by side for two precisions of the same local model. Select individual runs and share a link to the comparison.
- Summarize score and weight changes across matched pairs. Rank tasks by the mean change at higher precision, giving each model equal weight. Trials with different or incomplete settings remain available for inspection only.

## 0.7.46 — Local model precision labels

- Show the selected precision in live progress, job status and dashboard logs. Keep the original model IDs for history and file links.
- Use recorded GGUF precision in report headings, task outputs and matched comparison labels. Remove redundant precision suffixes from model names.

## 0.7.45 — Local context prediction

- Prefer measured first-turn input counts. For unseen prompts, use the pinned GGUF vocabulary and chat template before loading weights. Cache the counts and label fallback estimates.
- Add an offline token preview to Run and show prediction sources alongside measured input in reports and logs.
- Display the measured input range for CTX-008 while preserving the task ID, prompt, scoring and historical links.

## 0.7.44 — LM Studio loading, frontier selection and site navigation

- Load pinned GGUF variants by their exact LM Studio keys. Verify the loaded instance even when the model list omits a nondefault precision. Skip registrations without a unique key.
- Add seven frontier configurations and remove five. Document the coverage, score and availability criteria in the README and Methodology page.
- Standardize headings and navigation across public and private pages. Highlight the current section, add a mobile menu and keep management links available throughout the private site.

## 0.7.43 — OpenAI tool calling and rejection handling

- Use the Responses API for direct OpenAI agentic tasks. Keep reasoning items in memory across tool turns and record the endpoint and token usage for each attempt.
- When a provider rejects tool calling, leave affected tasks unscored, show the reason in the run report and continue tasks that do not require tools.

## 0.7.42 — Local GPU estimates and load telemetry

- Use one VRAM estimate across the loader, Run page and public reports. Calibrate overhead from compatible completed loads while keeping weight sizes specific to each quantization.
- Record background GPU use, free system RAM, requested and observed load settings, and per-task VRAM samples when available.
- Show estimated capacity, confidence and potential spill to system RAM. Compare generation speed only for matched full and partial GPU placements.

## 0.7.41 — Local quantization safeguards and comparisons

- Pin local registrations to specific GGUF files and verify the loaded instance, precision and size before scoring. Keep mismatched results unscored.
- Register nine additional variants, preserve historical model names and align context estimates for sibling precisions.
- Show precision on Run and results pages. Compare matched trials by quality, speed, memory, energy and repeatability, with links from Overview field notes.

## 0.7.40 — Flint field note and story outline

- Show the time Flint V1.1 Free spent on consecutive tasks that reached their deadlines while streaming reasoning without an answer. Include retry time and link to the saved run.
- Add the seven-task example to the story outline and test that separate runs, stalled streams and completed answers break the streak.

## 0.7.39 — Family color recovery and safer saves

- Restore seven family colors from Git and assign distinct colors to the eight remaining default-grey families. Keep the existing Claude, GPT, Gemini and Qwen selections.
- Reject stale or incomplete organizer saves and preserve individual colors across family moves and renames.
- Update only changed files, back up the previous settings and roll back failed writes. Defer report refreshes during active runs.

## 0.7.38 — Model attribution, cost estimates and results navigation

- Check Claude and Codex responses for model changes and native delegation. Preserve identity evidence and leave rejected tasks unscored.
- Refresh OpenRouter rates against eligible endpoints. Register direct API rates, account for cache traffic and long prompts, and show subscription API estimates separately from spend.
- Exclude partial models from the ranked Fleet mean, show coverage by difficulty and keep missing costs out of efficiency comparisons.
- Combine local GPU energy across measured sessions, account for shared cycles and show memory estimates by context.
- Reorganize the public Overview and private dashboard, add billing links and publishable evidence stories, and update the content outline.

## 0.7.37 — SQLite result index and incremental reports

- Index local results in SQLite and share one snapshot across the Run page. The original JSON files remain authoritative.
- Reuse unchanged report pages and downloads. Use `harness report --rebuild` after restoring files with preserved sizes and timestamps.
- Keep public exports and archived reports static and independent of the local index.

## 0.7.36 — CLI tool calls and completion messages

- Accept standalone tool calls, completion summaries inside or alongside a calls array, and completion messages formatted as a done tool.
- Validate the full reply before dispatch, preserve the 32-call limit per turn and return actual tool results before accepting completion.

## 0.7.35 — Muse Glimmer and model registration

- Register Muse Glimmer 1.5 locally and distinguish it from the original local model and the OpenRouter version. Existing model IDs and score histories stay intact.
- Match registrations by endpoint and model ID. Resolve name collisions without overwriting existing entries and skip LM Studio aliases that point to the same GGUF file.

## 0.7.34 — Overview Field Notes and LM Studio offload planning

- Select up to nine findings from twelve topics. Show three per page and feature each model at most once across Field Notes. Group activity from multi-model runs.
- Request one prediction slot per explicit LM Studio load. Use comparable VRAM measurements to plan GPU offload, record telemetry per context group and show estimates on Run.

## 0.7.33 — Windows resource limits and server controls

- Cap each grading job or standalone Python tool at two logical processors. Monitor scratch storage, directory entries and cumulative writes. Check the combined workspace size before copying files back.
- Restart the operator server and configured LAN gateway from Backend. Refuse restart during active runs, report refreshes and concurrent writes.
- Add a Windows Task Scheduler launcher for automatic startup at sign-in under the operator's account.

## 0.7.32 — Windows isolation, frontier labels and Claude 5.6

- Run submitted Python with Windows AppContainer and Job Objects. Bound subprocess output, keep browser grading and Studio capture offline, and verify structured checker outcomes.
- Route Claude and Codex agent actions through the harness workspace tools and enforce the task turn limit. Historical native CLI agent results and host timings used different execution conditions.
- Apply operator request checks to the family manager, separate private tests from public exports and pin the existing Python dependencies.
- Register Claude Opus 5.6 and Sonnet 5.6 through the subscription CLI with API-equivalent pricing. Update the saved frontier model selections.

## 0.7.31 — Cloud output budgets and website fixes

- DeepSeek V4.1 Flash, Gemini 4 Carbon, Ling 3.1 Flash and Qwen4 35B A3B now request 65,536 output tokens. OpenRouter registration uses the highest advertised endpoint limit up to that budget and checks temperature support on eligible routes.
- Overview controls and task summaries wrap on narrow screens. Wide tables scroll within their sections on Backend, Info and Special.
- Added keyboard sorting, accessible control labels and main landmarks. Untested matrix cells link to the task page. Archived methodology pages keep their grading and effort sections available.

## 0.7.30 — Run filters and responsive headings

- Cloud and Local each have independent Incomplete only and Hide disabled filters. Empty groups hide automatically and selected models stay selected.
- Let page titles wrap to fit the available space. Removed forced line breaks in the model finder and Fable story and adjusted the Overview layout.

## 0.7.29 — Collapsible model groups on the Run page

- Browse Cloud and Local models by interface, then family. Collapsed groups show selected counts. Status refreshes preserve selections and expanded groups.

## 0.7.28 — Context sizing and temporary credit holds

- Calibrate against the full live task set, guard against extrapolating from short examples, and reuse exact prompt counts from rejections without treating them as successful grades. The Qwen3.8 27B CTX-008 sizing failure was moved to private recovery storage for a rerun.
- OpenRouter in-flight credit holds use bounded rate-limit backoff. Exhausted holds stay unscored. Ordinary billing refusals still stop the model.

## 0.7.27 — LAN access and model parameter review

- On configured machines, the operator server starts and stops the password-protected HTTPS gateway alongside localhost. Generated apps use a separate port.
- Refresh Model Parameters on the Backend page previews OpenRouter pricing and supported creator sampling settings. Applying selected groups requires confirmation and is blocked during active runs or when the preview is stale.

## 0.7.26 — Provider-aware sampling for new registrations

- OpenRouter registration now omits temperature unless an endpoint advertises support. This fixes the Mistral 5 Nano validation failure.
- Added LFM3 1.7B and Mistral 5 Nano settings, completed the Qwen4 sampling profiles and refreshed DeepSeek V4.1 Flash pricing. See the [model parameter audit](docs/MODEL-PARAMETERS-2026-12-21.md) for source links.

## 0.7.25 — Context planning, provider requests and report display

### Model management and scoring display

- Check installed LM Studio Hub revisions from the backend without downloading weights. Files without a Hub revision are listed separately.
- Show extra precision for near-perfect scores so only a perfect score displays as 1.000.
- Route Kimi K3.1 Pro directly through Moonshot, omit fixed sampling controls and preserve tool-call continuations in memory.

### Output reservations and report typography

- When a hosted OpenAI-compatible endpoint explicitly rejects a prompt plus output reservation, use the reported remaining room for a retry within the existing attempt limit. The full prompt and configured model budget are preserved. Attempts record the adjusted limit. The saved GPT-OSS 120B CTX-008 request left 1,259 tokens available.
- The shared header and report pages use regular-width system fonts. The model finder and overview headings have a smaller, more readable scale.

### Local context planning

- Match exact GGUF variants and account for hybrid, shared and sliding-window caches. Convert NVIDIA MiB to decimal GB before applying the 10% reserve.
- Removed the 96,000-token overrides for Ornith 1.0 35B, Qwen3.6 35B A3B, Qwen3.6 27B and Qwen3 Coder Next. Moved only the four CTX-008 rejections at that limit out of live results for reruns. See [local VRAM audit](docs/LOCAL-VRAM-AUDIT-2026-12-21.md) for the offline estimates.

### Streamed context errors and provider metadata

- Both API streaming adapters use the shared HTTP error policy: context overflow
  is non-retryable, while transient errors retain retries.
- Refreshed provider capabilities and disabled five registrations without a
  verified active OpenRouter route; identities and historical results stay intact.
  Exact route observations and Laguna sampling provenance are recorded in
  `docs/PROVIDER-METADATA-2026-12-20.md`.
- Missing OpenRouter capabilities leave sampling comparisons unverified rather
  than falsely stale; the tooltip explains both missing-record and metadata cases.
  Laguna S now cites its own generation configuration; temperature stays 1.0.

### Claude registration pricing and agent guidance

- New Claude 5.5 CLI registrations use model-specific base API-equivalent rates
  matching their pinned YAMLs; older models retain their existing family rates.
  Regression coverage checks alias resolution, pricing, and existing-file protection.
- Agent instructions now describe both CLI effort transports and distinguish the
  Claude-only default-effort metadata from Codex. No benchmark runs were started.

## 0.7.24 — Accept a leading UTF-8 BOM in pipeline JSON

### Data pipeline grading

The ag-004 checker accepts an optional UTF-8 byte-order mark before the JSON
array. All five content checks and the task prompt are unchanged. Of 237 saved
pipeline outputs across the live, archived and cleared runs, two had a BOM.
Both went from 0/5 to 5/5 on isolated replay. Original grades and checkers are
preserved in each result's grading-history directory.

- 2026-09-25_084930 / codex-cli-gpt-6-luna-high
- 2026-12-20_221953 / codex-cli-gpt-6.1-terra

## 0.7.23 — easy/hard by cloud results, sampling that reaches every route

### LM Studio never received `repetition_penalty`

- Measured against LM Studio (gemma-3-4b, temperature 0): `repetition_penalty: 1.8`
  left the output identical to no penalty; `repeat_penalty: 1.8` changed it. min_p,
  top_k and seed were honoured. Local requests now send `repeat_penalty`; verified
  through the adapter (160 repeats with no penalty, 20 with 1.8).
- LM Studio stores its own repeat penalty as switched off (value 1), so the local
  models whose creators specify 1.0 (Qwen 3.5/3.6/3.8, ornith-1.5-9b, agents-a1,
  gemma-4-26b-a4b-qat) ran as configured. gpt-oss-20b (1.1) ran without its penalty.
  Its 58 results moved to `private/cleared/2026-10-12-repeat-penalty/` for a re-run;
  the stale-sampling check cannot see this, as the recorded key name never changed.

### The house default no longer gets grok-4.6 refused

- grok-4.6's house default sent top_k, which only an Amazon Bedrock us-west-2
  endpoint lists; OpenRouter filters that endpoint out for this account (regional
  surcharge), so with `require_parameters` no endpoint was left and every request
  was refused (two runs on 2026-10-11/12, all tasks dropped unscored, nothing
  zeroed). The house default now sends a key only when at least half of the
  route's endpoints accept it. Probed every enabled OpenRouter model with the exact
  sampling it sends: 29 of 29 served.

### Easy means most cloud models solve it outright

- With frontier models marked, every task is one of three: frontier when a marked
  model scores below 0.8; easy when at least 80% of cloud models score 1.0
  (`EASY_SHARE`); hard otherwise. Local models are left out of the easy test: they
  run from 1B to 400B, so a task a 1B model fails says more about size than about
  the task. No category is easy by decree; every tool-use, extraction,
  hallucination, instruction-following and math task already clears 84%+.
- Two report-style tests pinned to the ranked rule no longer read the operator's
  live frontier marks.

## 0.7.22 — context fit, frontier models, sampling delivery, live run log

### "Sampling no longer matches" means the delivered sampling changed

- The stale-sampling check compared the recorded request against the yaml, so
  correcting a yaml to say what was really delivered flagged 58 results per model
  whose input had not changed (gemini-3.5..3.8, laguna-s-2.1, mercury-2.5-preview).
  It now ignores keys the route never accepts, treats a model whose sampling cannot
  be set as current, and honours `sampling_equivalent` in a yaml: recorded sampling
  known to reach the model the same way (mercury resets temperatures outside
  0.5-1.0 to 1, so its old 0.2 equals sending nothing). A real change still flags.

### The run log says what is running and what each failed attempt did

- A line when each task starts: position in the model's queue, category, time limit,
  attempts allowed and the predicted prompt size (with a context warning when it is
  tight or will not fit). Before, nothing appeared until the task finished, up to
  the 1,500s limit.
- A line for every failed attempt: the failure kind, seconds, tokens out, the reason,
  and whether it is retrying (and which attempt is next) or giving up. Retry lines are
  amber in the /run log, a final give-up red. Test: `tests/test_run_progress.py`.

### Sampling: creator values researched, a house default, and delivery guaranteed

- 18 models ran on the house default (temperature 0.2, nothing else). Creator values
  now set from each creator's own card or docs (source URL in each yaml): glm-5.3,
  glm-5.3-flash, hy4-preview (temperature only; its top_p 1.0 filters nothing and
  Tencent's own endpoint does not take it), ling-3.0-flash, ling-3.0-tiny,
  qwen3.8-27b, minicpm5-2b, ornith-1.5-9b (coding profile 0.6 / presence 0),
  ornith-1.5-35b-a3b, muse-glimmer. ornith-1.0-9b's source moved to `ornith-ai`.
- Gemini 3.6/3.7/3.8 Flash: Google ignores temperature/top_p/top_k and rejects the
  penalties, so they are `sampling_settable: false`. mercury-2.5-preview accepts only
  0.5-1.0 and reset our 0.2 to 1, so it now sends nothing. Neither change alters what
  those models actually received.
- House default for a model with no creator values and a settable temperature:
  `top_p 0.95, top_k 20` (`config.HOUSE_SAMPLING`), each key sent only where the
  route takes it (local: both; OpenRouter: per the catalog; other APIs: neither).
  Applies to grok-4.6/4.7, mistral-large-4-0, muse-spark-1.3-contributor,
  qwen3.7-plus, qwen3.8-max, ling-3.1-flash.
- OpenRouter silently drops a parameter the serving host does not support, and the
  host is the cheapest one that answers. Requests that send sampling now set
  `provider.require_parameters: true`, so only hosts that take every parameter serve
  them (verified: gemini-3.8-flash with temperature/top_p is served; adding top_k is
  refused rather than dropped). `validate` refuses a key no host on the route
  accepts, from the OpenRouter catalog (`harness/catalog.py`, cached a day). That
  caught gemini-3.5/3.6 (top_k, penalties) and laguna-s-2.1 (top_p, top_k), which
  had never been delivered; removed.
- Rebaselined per model, not by archiving the dataset: every result of the 18 models
  whose delivered sampling changed (the 10 above, the 7 on the house default, and
  deepseek-v4-flash, edited the same day) moved to
  `private/cleared/2026-10-08-sampling/` (962 results in 60 run folders, plus the
  hy4-preview run in progress; MANIFEST lists them). Gemini, mercury and laguna keep
  theirs: what they received is unchanged.

### Frontier tasks are defined by the models marked frontier

- A task was "frontier" when the top 8 models by mean averaged under 0.75 on it. As
  more frontier-grade models joined, the top 8 cleared every task (lowest 0.81) and
  the frontier set went empty.
- Models now carry `frontier: true` (a ◆ checkbox per model on /run, or the yaml).
  With any model marked, a task is frontier when at least one marked model scores
  below the 0.8 pass line the reports already use. Every other task is sorted easy
  or hard by how the whole fleet does, as before: a first cut called a task hard
  whenever any non-frontier model failed it, and with ~70 of them, down to 1B local
  models, 40 of 58 tasks read as hard.
  Nothing marked keeps the old top-8 rule, so archived datasets read as before.
- Page text names the marked models instead of "the top 8".

### /run page script error

- The context tooltip added above wrote `'` inside the Python page string, which
  became a bare quote and stopped the whole /run script: the page drew its frame and
  never loaded models. Fixed, and `tests/test_page_scripts_parse.py` now runs
  `node --check` over every inline script on every server page.

### A repetition-loop verdict records what repeated

- The loop guard aborts on an exact cycle of up to 160 characters repeated 24+ times,
  but saved no sample, so a verdict could not be audited (a run of padding spaces
  would trip it the same way as a model saying "let me recheck" forever). The error
  now ends with the cycle and its repeat count.

### Context fit predicted per model and task, shown before and during a run

- `harness/ctxfit.py` predicts each task's prompt size on each model from the tokens
  it actually received before: the model's own count when it has run the task,
  otherwise other models' counts scaled by an offset-plus-ratio fit over the tasks
  both ran (the Claude CLI adds ~18-24k of its own system prompt), otherwise a
  per-tokenizer fit on characters, otherwise chars/3. Leave-one-out on 1,392 results:
  long-context median error 3% (API/local) and 2% (CLI). A CLI count more than 2x
  off the cross-model estimate is not trusted (codex sums input over its own steps).
- Model maximum: yaml `context_length`, else what LM Studio reported at load, else
  the GGUF header; cloud and CLI models from the OpenRouter catalog (cached a day in
  `watch/openrouter_context.json`).
- Verdict per task: fits / tight (within 10%) / output room cut (prompt fits, prompt
  plus output budget does not) / won't fit. Checked against history: all 21 recorded
  context-overflow errors were predicted won't-fit, and all 18 won't-fit cells that
  ran failed that way. Tasks still run and score as before.
- `/run` shows each model's maximum, its largest need and the tasks that won't fit,
  are cut short or are tight. A run logs the plan after loading and appends the
  prediction, the actual input, the loaded window and the maximum to each task's
  line; `metrics.json` gains a `context` record with the same fields.
- Local loading sizes context groups from the prediction instead of chars/3, clamped
  to the model's maximum, so the "loaded" figure is what LM Studio really holds.

### A provider's `finish_reason: error` is retried, not graded

- OpenRouter ends a stream with `finish_reason: error` when the upstream fails
  mid-generation. The harness passed that partial text on to scoring, so it read as
  the model's own format failure (mistral-large-4-0 py-004, 2026-10-07 and
  2026-10-08). It is now a retryable provider error.

## 0.7.21 — cloud budget for UI-added models, grading audit fixes

### Models added from the watch page or /backend got half the cloud budget

- `add_api_model` wrote every new API model with `max_tokens: 32768`, so six cloud
  models ran at half the 65,536 cloud budget (rule 3): mistral-large-4-0, grok-4.7,
  gemini-3.8-flash, hy4-preview, mercury-2.5-preview, muse-spark-1.3-contributor.
  Their yamls are corrected (hy4-preview to 64,000, its lowest provider endpoint).
- New API models get 65,536, or the lowest OpenRouter endpoint's
  `max_completion_tokens` when that is smaller, recorded in `max_tokens_cap_source`.
  The `harness add claude` template now writes 65,536 and `temperature: null` (it
  wrote 16,384 and a temperature the CLI cannot receive) and no comments.
- `validate` refuses a cloud model below 65,536 unless `max_tokens_cap_source`
  records the provider's real cap (ling-3.0-flash, ling-3.1-flash,
  claude-api-haiku-4-5 carry one).
- The 23 cells these models scored 0 after hitting the 32,768 ceiling moved to
  `private/cleared/2026-10-08/` (MANIFEST lists them) for a re-run at the corrected
  budget. Cells that recovered on retry keep their score.

### Claude CLI calls no longer load the operator's MCP connectors

- `--tools ""` disables built-in tools only; every `claude -p` call still loaded the
  claude.ai connectors (8 Claude Docs tools on this machine). One haiku-5-5 attempt on
  ctx-014 spent its single turn on `mcp__claude_ai_Claude_Docs__read`. Both CLI lanes
  now pass `--strict-mcp-config`; verified the init event lists 0 tools.

### Grading fixes

- web-002-maze `test_runs_on_its_own`: an app that loads paused behind a visible
  start/play control is started before it is judged dead. The prompt never says the
  simulation starts on load. Verified on every
  web-002 result that failed this test plus a sample of 1.0s: haiku-5-5 (2026-10-07)
  and ornith-1.5-35b-a3b (2026-08-22) rose 0.8889 → 1.0; apps that never animate
  still fail; empty and blank pages score 0.
- ctx-013, ctx-014, rs-013, rs-015: answer labels match uppercase first, so a
  lowercase code line after the answer block (`has_cycle = True`) no longer overrides
  it. Re-graded every
  checker-scored cell of the four tasks: one change, minicpm5-2b rs-015 0 → 0.1429.
  Only cells whose score changed got a `grading-history/` audit.
- Long-context titles now state measured prompt sizes; the ids keep their old labels.
  ctx-008 "128k" is ~185k tokens (147k–225k by tokenizer), so a model with a 131,072
  context cannot read it and keeps its 0. ctx-013 "64k" is ~27k and ctx-014 "128k"
  is ~34k.
- claude-cli-haiku-5-5 yaml: pricing comments removed (yaml comments are banned);
  source: platform.claude.com/docs/en/models/haiku-5-5/overview, $0.50/$2.50 per MTok
  above 100k input tokens.

## 0.7.20 — stream stalls told apart from think-timeouts, live rebuild status

### A deadline now records whether tokens were still arriving

- All three streaming paths (openai-compat, anthropic, claude CLI) track when
  token-bearing chunks arrive (`_StreamProgress`): first/last token time, longest gap,
  characters per minute. Before, "still generating at the deadline" only meant the
  connection was open — OpenRouter's keep-alive lines kept it alive while the
  provider delivered nothing. grok-4.7's web-002-maze (~7 tok/s) and web-013-billiards
  (~28 tok/s) timeouts, against 75–106 tok/s on its other tasks in the same run,
  could not be told apart from a model that needed more time.
- A think-timeout whose stream was silent for ≥60s at the deadline says "stream
  stalled"; otherwise it says tokens were still arriving, and reports a collapse to
  under 25% of the peak minute. The record is saved on the attempt (`stream`) and in
  the transcript's error event.
- `assess` classifies a stalled think-timeout as `stream-stall`, attributed to infra
  like a timeout where nothing arrived. The result still scores 0 in the mean; only
  its attribution changes. Results recorded before 0.7.20 carry no stream record and
  stay think-timeouts. Tests: `tests/test_stream_progress.py`.

### A score saved during a report rebuild no longer goes stale

- The render cache stamped `reports/` with the input fingerprint taken AFTER
  rendering, so a review saved mid-render was recorded as already rendered and every
  later rebuild skipped: the old score stayed on the pages until some other file in
  `runs/` changed. The stamp now records the inputs as read before rendering.
  Test: `tests/test_render_stamp.py`.
- Pages served by `harness serve` show a banner while a background rebuild is running
  ("scores on this page may be out of date") and a Reload link when it finishes;
  `GET /api/regen` exposes the state. The review page's save message says other pages
  update when the rebuild finishes. Test: `tests/test_regen_banner.py`.

## 0.7.19 — maze self-run check, killed-run recovery

### web-002-maze: "runs on its own" no longer calls `reset()` first

- `test_runs_on_its_own` called `window.game.reset()` and then waited for the timer to
  move. The prompt says `reset()` gives a new maze with elapsed = 0 and is silent on
  autoplay, so an app that pauses autoplay under scripted control (to keep `tick()`
  deterministic) was failed as a "dead app" while animating fine on load. The check
  now samples a fresh load with no API call; an app that only moves when ticked still
  fails, and one that finishes every bot on its own before the second sample passes.
- Verified: the four pause-on-reset apps pass 9/9; four dead-on-load apps and a copy
  with its animation loop removed still fail the check; four 1.0 apps stay 1.0; empty
  and blank submissions score 0.
- Rescored only results whose recorded failure included this test (36), with
  `grading-history/` audits: 4 rose 0.8889 → 1.0 (claude-cli-opus-5-5,
  claude-cli-opus-4-8 ×2, kimi-k3), none fell, the rest were unchanged.

### A killed run no longer locks the harness

- `run.json` now records its `owner` (host, pid, process start time). `active_run()`
  closes out an unfinished run whose owner process is gone on this machine: it stamps
  `finished` with the last `run.log` timestamp and sets `stopped_reason: "interrupted"`.
  Before this, a hard-killed server left `finished: null` and every run-gated action
  refused forever. The start time guards against Windows reusing the PID. Manifests
  without an owner (older runs) or from another host stay active, as before.
- /manage shows an "interrupted" tag on such runs. Tests: `tests/test_active_run.py`.

## 0.7.18 — scorer corrections and the Fable field report

135 automatic results regraded with audit histories: 49 individual scores and
42 model aggregates increased; none decreased. All 169 human-reviewed records
were preserved exactly. [Full aggregate before/after table and receipts](docs/SCORER-CORRECTIONS-0.7.18.md).
809 regression tests passed; the saved apps and reference/trap cases were also
checked directly in the browser grading lane.

### Repair false grading failures and retain the evidence

Scorer corrections within the existing task prompts and budgets, following the
in-place patch policy used for 0.6.4 and 0.7.11:

- Coin analysis excludes the unfiltered canvas border and uses a convex mask of
  strong image edges to measure the coin rather than its backdrop. This also
  restores the correct scan direction for a vertically presented reeded rim.
- Billiards locates the cue from its rendered position instead of assuming the
  playfield starts at the canvas corner. Momentum is compared with a matched
  friction control, rather than treating rolling resistance as collision loss.
- Four button checks compare DOM content instead of just its length; the expense
  check activates a date filter before testing a clear-filter action.
- Sand visibility waits for painting after synchronous physics. The acid fixture
  closes its diagonal escape routes, so a working acid particle cannot leave the
  test pocket before dissolution is observed.
- Rescoring works on copies of saved submissions and retains before/after scores,
  the prior and current checkers, and hash provenance under each cell's
  `grading-history/`. Human grades and generation failures retain their existing
  treatment. Reports can recognize the new grading hash without rewriting the
  historical generation hash.

The original 25 reference, trap and reported-failure cases pass their expected
outcomes. The repaired acid fixture passes both working controls 20/20 times and
rejects a non-eroding control 20/20 times. The ambiguous single-letter-palindrome
requirement and billiards stopping-time cutoff are not changed in this patch.

### Fable's zero, with delivery evidence

Added a dated field report to Stories: “64,092 tokens. No answer.” It compares
the two Fable 5.1 graph-trace attempts and derives rerun counters from a
supplemental public-safe CLI delivery audit. Observed invocation text is escaped,
never executed. The article distinguishes process completion from task completion,
links both receipts, and states the text-only, inherited-effort and two-attempt
limits. The discovery and a Short draft are saved in the content backlog.
Existing scores, task definitions and model settings are unchanged.

### Restore manual-review app popouts

The public viewer's raw-HTML restriction was accidentally inherited by the private
review server, so “Open the app” showed source code. Private HTML/SVG data links
now open the original workspace file on a separate loopback, read-only origin.
The app origin serves workspace assets only, has no grading/configuration routes,
and closes with the parent server. Operator requests validate the exact Origin,
including its port. Source links and public raw-data viewing remain plain text.

Verified the original app bytes and MIME types over HTTP, blocked cross-origin
grading requests and metadata reads, and rendered/played the HY4 billiards build
in the browser. Review grades, scoring rules and model outputs are unchanged.

## 0.7.17 — public experience and release safeguards

### Release version labels and startup feedback

Live reports, citations and downloads now show the current release version;
archived reports retain their recorded dataset version. Recorded run manifests
are unchanged. The results server announces report checking/rebuilding immediately
and prints elapsed preparation time. Startup skips report generation while a
benchmark is active so it cannot interfere with timing-sensitive measurements.

Measured locally: cached starts were about 0.95 seconds; an uncached rebuild took
21 seconds before the server listened, and one first attempt exceeded 90 seconds.
An instrumented full render took 22 seconds, including 8 seconds constructing CSP
policies. These are diagnostic observations, not benchmark results or guarantees.

### Public decisions, evidence stories and safer sharing

The public site now includes a model finder for coding, documents and interactive
apps, with deployment, recorded GPU-memory, quality, completion-time and API-cost
preferences. Shortlists require complete evidence for their selected tasks and
disclose single measurements. Their comparisons retain the selected work scope.

Three evidence stories pair individual attempts with expected behavior, recorded
checker failures and selectable saved artifacts. Previews load on request with
parent access and network access blocked; temporary storage permits interaction
without granting origin access. Replay limitations are explicit.

Navigation and model names are readable without losing exact run identities.
Cost disclosures distinguish API, subscription and local measurements. Missing
prices stay unavailable, including comparisons and run totals. Eight authentication
failure cells in `2026-09-04_185154/claude-cli-fable-5-1` were corrected to unscored
with operator approval; adjacent audits preserve original score records and hashes.

The overview describes measured gaps without claiming a statistical tie from a
fixed threshold. Comparisons offer deterministic paired task bootstrap intervals
only for matching task hashes and recorded conditions, with explicit exclusions
and limits. Task spread and repeatability remain distinct.

Reports provide citations, selected-view CSV/JSON and downloadable share images.
Page-specific social previews include dataset and evidence dates; three featured
comparison pages have permanent URLs. Local publishing commits an evidence
snapshot before pinning report receipts to its public commit hash.

### Export boundary and presentation maintenance

Exporter, publisher and tests share `harness/boundary.py`. Reports regenerate
instead of copying the local report/debug tree. Final output is scrubbed and
scanned for credential-shaped content, private files and linked paths; raw local
receipts remain unchanged. The public viewer serves raw HTML/SVG as text, and
generated reports use CSP hashes calculated after final transformations. A stricter
report-only hosting policy supports further tightening without breaking the UI.

Seventeen presentation assets were extracted from the report module. Regex comment
removal no longer rewrites generated HTML: it corrupted JavaScript strings holding
verbatim model output. Generated-script syntax checks cover this boundary.

## 0.7.16 — family briefings and current field notes

### Family briefings and current field notes

The Families page now uses the full desktop canvas for a selectable lineage
briefing, category fingerprints, model score rails, local/hosted and VRAM
filters, useful sorting, collapsible detail tables, and like-for-like version
movement. Family briefings and overview field notes can open as clean portrait
receipts for Short capture.

The overview now derives three editorial field notes from live evidence: the
largest current repeat swing, the sharpest capability-category split among
recent fully measured models, and the largest local-versus-hosted family gap.
The private content backlog carries the seven resulting Short concepts with
their current run or changelog receipts.

### Family organizer persistence

Family creation, membership moves, renames, colors, and deletion now save
automatically, with an explicit retry button and an unsaved-navigation warning.
The Families report now renders one-model families as full cards instead of
hiding them in a footnote.

### Evidence-led report redesign

The static site now opens with a derived live finding and a task-difficulty
evidence tape, followed by a deduplicated recent-measurement rail. Every
overview matrix cell opens an in-page receipt with score, classification,
attempts, provider, sampling, task hash, and direct evidence links; modifier
clicks still navigate normally.

Model pages lead with a measured verdict, strongest/weakest category, frontier
record, and compact evidence tape; protocol details are collapsed under Test
conditions. Task pages put the artifact first: web-app tasks render the best
recorded build in a sandboxed live preview beside a representative failure,
while text tasks surface the best and failing answer excerpts. Compare pages
state the quality/speed/time decision in plain language, filter to disagreements,
frontier, hard, or failing tasks, and persist the complete comparison in the URL.

The shared visual system uses a carbon/graphite evidence-lab palette, condensed
display hierarchy, stronger keyboard focus, sticky data headers/first columns,
whole-token aggregate formatting, wrapping task titles, and social links that
flow after the content instead of obscuring it. Mobile pages keep wide tables
inside their own scrollers and never widen the document.

The model-registry cache key now includes the YAML text as well as modification
time and size. Two same-size edits made inside one filesystem timestamp tick can
no longer leave the live backend serving the older config; unchanged files still
skip repeated YAML parsing.

### Comment and commit-metadata hygiene

Authored YAML is comment-free, and the public exporter strips full-line YAML
comments as a backstop while leaving hash-valued strings intact. Repository
tests enforce the same rule outside immutable evidence trees. Commit messages
now follow one rule in both repositories: no generated/co-authorship trailers;
model names remain allowed when they are the actual subject of a change.

### Repository cleanup and public-release guardrails

The private and public READMEs now describe the live 58-task v0.7 suite and
the actual aggregation rule (every scored run per model/task is meaned). A
repository test derives the category counts from `tasks/`, so the summaries
cannot silently lag the suite again. Root `pytest` is scoped to `tests/` through
a public `pytest.ini`; it no longer tries to collect thousands of model-written
checker files from `runs/`, `archive/`, and `special/`.

The stale version-by-version work log was removed from the agent instruction
files. `SUITE_VERSION`, the top of this changelog, and generated reports are now
the explicit current-state sources; historical plans remain in `docs/`.

The exported repository's own suite is green again: tests that inspect private
operator files or registrations now skip only in the public build, while their
public portions still run. Public report regeneration also infers Claude/Codex
subscription cost basis from the immutable run model name when the deliberately
private model registry is absent, so cloning and regenerating cannot invent a
per-token subscription price.

## 0.7.15 — the cloud budget is actually the cloud budget

### Six cloud models were tested at HALF the cloud output budget
deepseek-v4-flash, gemini-3.7-flash, glm-5.3, grok-4.6, qwen3.7-plus and
qwen3.8-max carried `max_tokens: 32768` — the LOCAL budget — instead of the
cloud 65,536 the methodology declares. glm-5.3 is the measured proof of what
that does to a thinking model: 99%+ of the halved budget went to reasoning and
12 tasks scored 0 with 2 visible answer tokens; those 12 results were removed
as condition-contaminated, and the yamls now carry 65,536. Cells other models
recorded at 32,768 remain in their means (cross-condition, like any pricing or
provider drift — disclosed here, not silently rewritten). `budget_matrix()`
now reads the cap each run actually enforced from its manifest
(`model_sampling`), not today's yaml, so budget-death evidence measured at
32,768 still qualifies after the raise. ling-3.0-flash stays at 32,768 — that
is the provider's real completion cap, not a misconfiguration.

### The spend ceiling now works in parallel mode
Parallel runs never passed the SpendTracker into their threads at all; when it
was first wired in, a tripped ceiling killed one thread silently and disarmed
the guard for the rest. The tracker is now locked, keeps raising for every
thread once over the cap, and the ceiling trip is re-raised on the main thread
after join so `stopped_reason: spend_ceiling` lands in run.json like serial.

### Provider balance pools are keyed by host, not object identity
Insufficient-balance preflight pools models by normalized base_url (scheme and
trailing-slash insensitive), so two spellings of the same gateway can no longer
each be told the full remaining balance.

### Public export scrubs account identifiers
Provider error bodies recorded in run artifacts can embed account identifiers
(an OpenRouter 404 carried the operator's user_id; a model once typed the
operator's email into a webapp). `export_public.py` now scrubs user_id / key
URLs / operator paths from exported run artifacts; local `runs/` stays
verbatim. The three existing leaks were redacted in place.

### A model that reasons past the deadline owns that zero
The streaming deadline message counted `text_parts` — visible answer text —
and nothing else. Reasoning deltas accumulate in a separate counter, so a
model still thinking at the 900s wall reported **"streamed 0 chars"**, byte
for byte what a dead socket reports. It was read here as provider noise.
It was not: kimi-k3 finished ctx-014 in **859s** with 45,507 output tokens and
crossed the wall on rs-015 — the same model on the same endpoint, differing
only in how long that draw of the think channel ran. Thinking length is a
property of the model, not the network.

Worse than the misread: `timeout` attributes to **infra**, and infra is in
`attributed_excludes`. A model that spent the entire budget reasoning and
produced no answer had its zero *written off as the provider's fault and
dropped from its attributed score* — free credit for exactly the failure
CLAUDE.md 3a says scores 0, and the mirror image of the harness-crash defect
fixed in 0.7.10.

**Three** streaming paths had a deadline, not two — the claude-cli path
(`_stream_claude_cli`) had its own, message "claude CLI exceeded the 900s
budget", counting nothing at all. That is the path every `claude-cli` model
runs on, and it is what recorded sonnet-5's 1,808s zero on ctx-014 (it was
thinking). It already tracked `saw_text`/`first_text_ms` and discarded them at
the deadline; it now counts the CLI's `thinking` content blocks, which it had
been parsing for `tool_use` only.

All three now separate the two cases at the deadline. Reasoning or answer
text seen ⇒ `kind="think_timeout"`, non-retryable (retrying a 900s thinker
just burns another 900s), attributed to the **model**, message naming both
channels: "still generating at the 900s deadline — 61,082 chars of reasoning
and 0 of answer". Nothing at all seen ⇒ `kind="timeout"`, still infra, still
retryable, message says so plainly. The Anthropic stream had no think-channel
counter at all and now has one.

**Cells recorded before this fix cannot be reclassified.** A stalled socket
and a model mid-thought both burn the full budget and leave byte-identical
records, so the eight historical `timeout` cells stay as they are rather than
being relabelled on an inference the data cannot support. They will resolve
the next time those cells are run.

### Calibration round 1 → retune
12 models ran the two candidates. **rs-015 at 190 ops**: six perfect 7/7s
(fable, sol, grok-4.6, terra, glm-5.2, glm-5.3), 0.86 ×2, 0.71, and three
collapses (kimi-k3 900 s timeout with nothing streamed on both tasks — suspect
provider; qwen3.8-max and kimi-k2.7-code burned the budget thinking). σ 0.46
among the top-8 run, but entirely "finished vs. collapsed" — every model that
answered scored ≥ 0.71, so the trace itself was too easy for the top.
**ctx-014 at 1,250 instructions**: a wall — best 1/6 (sol, terra), fable wrote
a script instead of answering, both groks bailed in 6 s with made-up numbers,
five models exhausted their output budget reasoning. σ 0.06: nobody to
separate. Retuned: rs-015 → 300 ops with a denser UNDO/RENAME/MERGE mix (60 of
300 cancelled), ctx-014 → 850 instructions (ctx-013's 640 put the top-8 at
0.75; 1,250 put them at 0.03). New seeds, references and traps re-verified,
independent resolvers re-matched. Every round-1 cell for the two ids was
removed so the next sweep starts clean against the new content.

### tasks-staging/ is runnable by name and counted toward nothing
Putting the two calibration candidates straight into `tasks/` (the 0.6/0.7
precedent) broke the live board the moment nobody had run them: every model
was "partial" against a 57-task suite and the ranking vanished. They now live
in `tasks-staging/`. `load_tasks()` excludes staging by default, so reports,
coverage, the lens and the mirror stay on the 56 live tasks;
`load_tasks(include_staging=True)` is used where a task is named explicitly —
`harness run --tasks <id>` (which now also takes a comma-separated list; the
roadmap's calibration command never worked as a single glob), the /run page
(◇ staging, unticked by default, a glob never sweeps them in), the probes, and
rescore. Results a calibration run leaves under `runs/` for a staging id are
dropped at load time until the task is `git mv`-ed into `tasks/`, at which
point they start counting — the same as the earlier frontier tasks'
calibration runs did. The abandoned rs-014 draft that shared its id with the
live task was removed from staging.

### An expired CLI login is a refusal, not a zero
`claude -p` answered "Failed to authenticate: OAuth session expired and could
not be refreshed" and the adapter called it a retryable `api` error, so the
cell retried twice and was scored **0.0** — two such zeros landed on fable-5
(run 2026-08-22_193612) the moment the operator tried the new frontier tasks.
Both CLI adapters now recognise the auth wordings (`_is_auth_failure`) and
raise `kind="auth"`, which the runner already drops unscored and stops the
model on, with the message saying to re-login. The two cells were converted
to what the fixed harness writes (no `score.json`, `dropped_unscored: auth`);
the transcripts stay.

### codex-cli: the ChatGPT subscription as a provider
A second subscription avenue beside `claude-cli`: `provider: codex-cli` runs
`codex exec --json` (the Codex CLI bundled with the desktop app, found on PATH,
via `CODEX_EXE`, or under the app's `bin/`; login is the app's ChatGPT login).
Three models registered — `codex-cli-gpt-5.6-sol` / `-terra` / `-luna` — with
`compare_key` pairing each to its OpenRouter twin so the avenue comparison and
the API-equivalent cost work as they do for Claude. Every `claude-cli` special
case in the harness became `Model.is_cli` (subscription: not billed, no
balance to read, agentic path through the CLI, sampling not settable, effort
settable with per-provider levels — Codex takes minimal/low/medium/high/xhigh).

The text-only lane is locked down, because Codex is an agent with a shell:
`--ignore-user-config` (the operator's config carries live web search,
plugins and MCP servers), an empty `--sandbox read-only` cwd,
`shell_environment_policy.inherit="none"`, `web_search="disabled"`, and the
browser / computer-use / apps / multi-agent / memories / goals / hooks features
disabled. Measured: asked to run `python -c "print(7*191)"`, Codex tried
PowerShell and then cmd, the Windows sandbox rejected both ("blocked by
policy"), and it answered from arithmetic. The sandbox is not trusted alone —
**if a command execution completes in the text-only lane the attempt fails**
(`AdapterError kind=tool_use`, non-retryable), the same way `claude -p` runs
with every tool disallowed. Tier-2 tasks use `chat_agentic` with
`--sandbox workspace-write` in the task workspace, like the Claude CLI path.

Accounting mirrors the Claude adapter: output budget enforced post-hoc (the CLI
takes no cap), `reasoning_output_tokens` recorded, cached input tokens split
out, usage-limit wordings mapped to the pause-and-resume path (best-effort
list, extend `_CODEX_LIMIT_PHRASES` when a real one differs). `effort_used`
reads `inherited` when unset — with the user config ignored that is the Codex
binary's default, not `~/.codex/config.toml`. Measured scaffold: a one-line
prompt costs ~10.3k input tokens (22k with the user config loaded), so the CLI
overhead model applies to it exactly as to `claude -p`.

### Two frontier candidates, built and reference-verified, awaiting calibration
The frontier lens is empty: the top-8 cohort averages > 0.75 on every task
(ctx-013 misses by 0.004). Two tasks of the shape that still works — answers
known by construction, expensive to derive, trivially checked — are in `tasks/`
and count toward nothing until the calibration run admits them (σ(top-8) ≥ 0.15
and top-8 mean < 0.75; command in `docs/PUBLIC-FEEDBACK-ROADMAP.md`).

- **ctx-014-cascade-ledger-128k** (long-context, response lane, 213k chars):
  ctx-013's ledger with cascades — VOID/RESTORE, SETTLE (kills the "ignore
  pending" shortcut), TRANSFER between accounts, VOID-ALL of an account's
  holdings *at that moment*, and 12 quoted aliases declared mid-document that
  later lines use in place of the id. 1,250 instructions, narrative decoys that
  mention transactions but change nothing. Six answers. Measured with an
  independent resolver: ignoring SETTLE gets 0/6 right, TRANSFER 1/6, RESTORE
  2/6, VOID-ALL 3/6; without alias resolution the ledger does not parse.
- **rs-015-graph-rewrite-trace** (reasoning, response lane, 7k chars): a
  directed graph built by 190 operations — ADD/DEL edges, MERGE x INTO y,
  RENAME (the old name becomes free again), and UNDO, which cancels the most
  recent uncancelled non-UNDO operation *including ignored ones*. The final
  graph is the replay of every never-cancelled operation; 27 are cancelled.
  Seven answers (counts, reachability, shortest path, max out-degree, cycle).
  Ignoring UNDO gets 3/7 right.

Both: generator with a `SEED` (mirror re-seedable), `good.txt`/`bad.txt`
(1.000 / 0.000 / 0.000), and a second resolver written independently from the
prompt text alone that reproduces every answer — the question is real, not the
generator's private opinion. Not versioned: admission, or a hardening loop if
the cohort aces them, happens after the operator's calibration run.

## 0.7.14 — two frontier tasks admitted, and the cohorts stop overlapping

### ctx-014 and rs-015 are live (58 tasks)
Both candidates move from `tasks-staging/` into the suite on the operator's
call, as a **patch** — same dataset, no archive, following the 0.6.13
precedent for adding tasks mid-baseline. The 28 calibration cells already in
`runs/` were run against exactly this content (every `task_hash` matches, 0
mismatches), so admitting the tasks is all it takes for them to start
counting; nothing was rescored or re-attributed by hand.

Round-2 spread across 11 models — `ctx-014` mean 0.379 / sd 0.409,
`rs-015` mean 0.312 / sd 0.326, both spanning 0 to 1.0:
opus-5 takes both (1.0/1.0), kimi-k3 and grok-4.6 solve the ledger, sol takes
the graph trace, and the qwens burn their whole budget reasoning on both.
Models that have not run them show as not-run until topped up:
`harness run --tasks ctx-014-cascade-ledger-128k,rs-015-graph-rewrite-trace`.

### /run gets a derived "◯ Gaps" selector
43 of 54 models have not run the two new tasks, and the only one-click
selectors were hardcoded lists. `NEW_TASKS` was the obvious place to put the
new ids, but that tuple *means* the five v0.6.13 capability lanes and three
tests assert it holds exactly ten — so it stays as it is.

Instead: tick the models, press **◯ Gaps**, and the task list selects exactly
what those models have never run. It reads the per-model `missing` array the
page already receives, so it is derived rather than curated and cannot go
stale the next time a task is added — the same rule the coverage badges and
the fit advisor follow.

### The top and bottom cohorts were the same eight models
Admitting two tasks dropped every model that had not run them below full
coverage, leaving **8** models complete — and `TOP_COHORT` is 8, so
`ranked[:8]` and `ranked[-8:]` were the *same set*. Every "top-to-bottom gap"
on every task page read exactly +0.00, `floor-gate` (gap > 0.3) could never
fire, and `dead` (|gap| < 0.06 and mean > 0.9) fired on the arithmetic rather
than on evidence. This was not new — any fleet with fewer than 16 fully
covered models hit it, and a unit test had been asserting the fake zero.
`k` is now `min(8, len(ranked) // 2)`, so the cohorts are disjoint by
construction and the badge names the size it actually used ("top-4 mean"
while coverage is thin, widening back toward top-8 as models are topped up).

A task the top cohort has solved (top mean ≥ 0.95) but that is not
fleet-saturated used to reach no lens button at all — `web-005-expense` was
sitting in that hole. It now falls to `ceiling` as a last resort, after every
other branch, so the lenses still partition the suite.

## 0.7.13 — web-003-sand stops flipping a coin

### An orphaned checker, a clean re-measure, and three racy tests
A post-release process check found a `pytest test_checker.py` whose venv
launcher shim had died at 07:46 while the real interpreter kept spinning —
the "fan that won't stop" orphan from the gotchas list — 175 minutes at 100%
of one core (10,487 CPU-seconds), spanning the entire 0.7.11 rescore. Rule 2
says timing-scored tasks never share the CPU, so after killing it the
timing-sensitive tasks were rescored on a clean machine: ag-006, web-002-maze,
web-003-sand, web-009-physics — 238 cells. **ag-006 and web-009 did not move
at all**, so the orphan had not corrupted them. web-003-sand flipped six cells
±0.1 again, in both directions, including cells flipping straight back —
randomness in the tests, not the CPU.

Running two saved sand apps six times each named the tests: three were
sampling the spec's own randomness once.
- **acid**: the spec says acid *moves like water*, so acid placed on an open
  wall slid sideways off it before it dissolved anything — a coin flip
  against a correct app. The acid is now pocketed (wall below and on both
  sides) so eroding is the only thing it can do; best of three 200-tick
  trials, any wall gone.
- **water spread**: best of five trials with a longer settle instead of one.
- **liquid elevator**: the eruption is intermittent in a buggy app, so one
  trial caught it ~40% of the time; now the *worst* of five trials — a bug
  that shows up in any trial fails the test.

Reference: 6/6 at 1.0. opus-5's app: 6/6 at 1.0 (was 4/5 to 1/6 depending
on the day). haiku-4-5's app still reads 0.7–0.9 across runs — its elevator
bug fires at random and its water barely spreads; that is the app, and the
mean-over-runs aggregation is the suite's answer to it. All 56 sand cells
rescored under the final checker: 9 moved — 6 up (acid-on-open-wall victims:
opus-5, glm-5.2, opus-4-8, sonnet-4-6 ×2, laguna-xs-2.1, agents-a1), 3 down
(elevator now caught: haiku-4-5, api-sonnet-4-6, qwen3-32b).

## 0.7.12 — a hung app fails its own test, not the lane

### Bounded Playwright calls in every webapp checker
0.7.11 left one item on the table: a model app whose JS spins forever inside a
function the checker calls hung `page.evaluate` (Playwright puts no timeout on
it), the whole pytest was tree-killed at the lane cap, and the cell was
recorded 0 with empty detail — including the tests that had already passed.
`pytest-timeout` cannot help on Windows (its only mechanism aborts the process
with `os._exit`, the same outcome), so the bound lives on the Playwright side.

All 13 `web-*` checkers now share a small preamble: `_ev(page, expr, arg)`
replaces every `page.evaluate` (85 call sites) with `page.wait_for_function`
under a 15 s driver-side deadline — measured: a `while(true){}` in the page
raises `TimeoutError` after exactly 15 s, because the Node driver enforces it
regardless of the renderer's state. On a hang the page is closed (a
target-level command that works on a stuck renderer) and reopened fresh, so
later tests are judged on a reload rather than failing by inheritance. The
page proxy also sets `set_default_timeout(15000)`, so `click`/`fill`/locator
waits are bounded the same way instead of Playwright's 30 s default.

Verified: all 13 references still score their machine max (web-001…011 at 1.0,
web-012/013 at their 0.8 cap). A web-008 reference with `game.reset()`
replaced by an infinite loop now scores 2/9 in 109 s with a readable detail
("the app did not respond within 15s: …") — it was a lane timeout and a 0.
No non-hanging submission changes: the wrapper evaluates the same expression
once, and no checker measures Python-side wall time around it.

**The six cells recorded as "checker timed out" were all `web-006-spreadsheet`**
and none was an evaluate hang: two `locator.click()` calls waiting the default
30 s for a cell the broken app never rendered summed to exactly the 60 s lane
cap. Rescored in place under the bounded checker they read 0/11 to 2/11
(qwen3.5-9b 0, gemma-4-26b-a4b 0.091, gemma-3-4b 0, minicpm5-1b 0.091,
claude-api-haiku-4-5 0.182, agents-a1 0.182) — honest partial scores with
detail instead of an opaque zero. `web-006` and the other 60 s webapp lane move
to `checker_timeout_s: 240` like the rest, so 11 hung tests at 15 s each
cannot hit the cap either.

## 0.7.11 — the floors are gone, and the tally is the tally

### Scoring fixes, rescored in place
Everything 0.7.10 found and could not apply. These change scores, so this is
the patch that carries them: the whole live dataset was rescored under the new
checkers (`harness rescore`), on one machine with no run active, so every
model is measured the same way — the 142 human-graded cells are left alone.
The methodology did not change (same tasks, same prompts, same budgets); what
changed is that credit now only flows for doing the task.

**Harness (every pytest/webapp/response cell).**
- **The tally reads pytest's final summary line only.** `_first_int` used to
  take the FIRST "N passed" anywhere in the output, and the short-summary
  lines (`FAILED t - AssertionError: got '100 passed'`) print before it with
  model-controlled text in them — a reply quoting a test count scored 0.99.
  `_tally` now parses the last line matching pytest's summary shape.
- **The lane is isolated from the workspace.** Pytest was loading a
  model-written `conftest.py` / `pytest.ini` / `pyproject.toml` from the
  workspace (one saved run has a conftest already — benign, but a six-line
  hookwrapper flips every failure to passed; reproduced). The checker now runs
  `python -I -m pytest --noconftest -c <empty ini> --rootdir .` with
  `PYTEST_ADDOPTS` cleared, so nothing in the workspace configures the runner
  or shadows `pytest` itself. Verified on real saved workspaces from every
  lane (py/web/ag/hl/ext/rs): all 1.0 → 1.0.
- `extract_code_block` accepts ```` ```Python ```` / ```` ```python3 ```` /
  ```` ```py3 ```` (case-insensitive) and prefers the last fence that contains
  code (`def`/`class`/`import`) over a trailing example block.
- `ANSWER:` is case-insensitive and tolerates markdown (`**ANSWER:** 253`,
  `Answer: `253``), so those are scored instead of silently missing the line.
- `CONTROL_TOKEN_RE` strips Gemma's `<end_of_turn>`/`<eos>`/`<bos>` and
  DeepSeek's fullwidth-pipe terminator.

**Checkers (reference-verified: known-good 1.0, empty/no-op/trap 0).**
- **ag-004-data-pipeline**: an empty `output.json` scored 0.6 (three tests
  passed on zero rows). The row-count/shape guard is folded into every test —
  `[]`, a placeholder row, and a non-deduped 7-row output all score 0; correct
  1.0; partial (wrong order, string scores) keeps 0.8/0.6.
- **ag-006-perf-optimize**: `checker_timeout_s: 240`. Four 45 s per-test caps
  under the 60 s lane default killed the whole pytest whenever two functions
  were slow — a 2-of-4 workspace takes 67 s and was recorded as 0 with empty
  detail (six such zeros in the dataset); it now scores 0.5. Seed 0.0,
  reference 1.0. (`tasks-refs/ag-006-perf.py` was a second optimised copy, not
  the seed; renamed `ag-006-perf-optimized-alt.py`. The seed is
  `setup/perf.py`.)
- **py-003/004/005/007/008**: the "forbidden library not used" test passed on
  any source, and the "rejects malformed input" tests passed on a stub that
  returns None — refusal stubs scored 0.20–0.33. The library check is now a
  collection-time gate (a violation is 0 for the task; a tokenizer-based scan
  so a docstring saying "without eval()" does not trip it), and each negative
  test requires one positive parse. Stubs 0.0; known-good 1.0; every saved
  partial keeps its real credit minus the free test.
- **hl-001/hl-002**: answering `NOT STATED` to everything earned 0.25 / 0.43.
  Abstain tests are gated on at least one correct positive answer — blanket
  abstention 0.0, a correct response 1.0, a hallucination on one unanswerable
  still 0.75 / 0.857. Numbered answers are read from the LAST match like
  ctx-013/rs-013, so a numbered preamble no longer poisons the parse
  (0.43 → 1.0 on such a reply). All 102 recorded hl cells were 1.0 and stay 1.0.
- **web-011-sort**: the prompt forbids a one-shot `Array.sort()`, but the
  checker only looped `sortStep()` until sorted — two gemma-3-4b runs that sort
  the whole array in one call scored 1.0. Every test now first asserts the core
  contract (reaches sorted via steps, first step does not finish, ≥ n−1 steps,
  ≤ 3 elements moved per step); 7 tests. Reference 1.0; empty / no-op /
  one-shot / pass-per-step traps 0.0. Fleet scan of 56 workspaces: all 36
  legitimate 1.0s unchanged; 16 submissions that never sort (kept 0.17–0.83 on
  layout tests) go to 0. Traps + `verify.py` in `tasks-refs/web-011-sort/`.

**Rescore result (2026-08-22, 3,120 cells, 142 human-graded left alone):
89 moved.** py-004/005/007/008: 59 cells, every one down — the free test left
each denominator and submissions whose only passing tests were the free ones
went to 0. web-011: 18 cells, 16 to 0 (never sorted, or sorted in one call),
two legitimate steppers up a point on re-weighting. hl-001/002 and ag-004: no
recorded cell moved (all were already 0 or 1). Twelve cells on UNTOUCHED
checkers moved ±0.1 in both directions — web-003-sand (8), web-002-maze (3),
web-009-physics (1): run-to-run nondeterminism in those physics/maze tests,
reported as-is rather than reverted. Largest per-model effect: gemma-3-4b
−4.08 task-points over 19 cells; no other model moved more than 1.13.

**Not applied: a per-test timeout for the webapp lane.** A hanging
`page.evaluate` still zeros the whole lane. `pytest-timeout`'s only Windows
mechanism aborts the entire process with `os._exit` — the same "no summary →
0" we have — so it cannot deliver a per-test budget here; that needs a
Playwright-side guard in the shared checker preamble.

## 0.7.10 — a harness fault is not a model result

### Hardening pass (no task or scoring change)
A five-lens review of the harness, the server, the reports and the studio.
Everything below is run-engine / server / presentation — a patch, not a
dataset change; the scoring-methodology items it surfaced are listed at the
end as *not applied* because they would change scores and belong to the next
minor bump.

**Runner.** A harness exception inside a task used to be written as a *scored*
`0.0` ("harness exception: …"), so a runner bug lowered the model's public mean
while the info page promised the opposite. It is now `status: crash` with no
`score.json`, recorded in `run.json` `dropped_unscored` like every other
unscored drop. `SpendExceeded` was caught by that same catch-all, so the spend
ceiling could never stop a run — and the task that crossed it was overwritten
with a 0 after it had scored; it now propagates. A crash *outside* the per-task
loop (load failure, GPU probe, warm-up) left `run.json` with `finished: null`,
which made `active_run()` refuse every future run until the directory was
deleted by hand; the manifest is now finalised in a `finally` and carries
`stopped_reason: crash`. Workspace reset uses `robust_rmtree` (a locked file on
Windows was another path into the catch-all). `run.json` read-modify-writes are
serialised under a lock and `write_json` uses a per-writer temp name, so
parallel-mode threads cannot lose `dropped_unscored` entries. A 429 now waits
the provider's `retry_after` before the next task instead of burning the
three-strike streak in seconds. The machine hostname is no longer recorded in
the env fingerprint (runs/ is published; the GPU/OS/Python are the
comparability axes).

**Adapters.** The Anthropic stream had no total-duration deadline (httpx's
timeout is per-read, so a steadily streaming 64k answer ran ~35 min against a
180 s budget), no repetition guard and no degenerate check — it now has the
same three as the OpenAI stream. Anthropic's `max_tokens` stop reason is
normalised to `length` so runaway detection and the budget matrix see it.
Non-JSON 200s and odd block shapes raise `AdapterError` instead of escaping the
retry loop. The non-streaming OpenAI path now records `reasoning_tokens`
(agentic cells never had it). A 429 or 5xx whose body mentions "billing" is no
longer promoted to a non-retryable infra failure that drops the model. A
provider error mid-stream no longer matches the "streaming unsupported"
fallback that silently re-sent the whole request.

**Server (`/`, :8765).** Every route now refuses cross-site requests (Host /
Origin / Sec-Fetch-Site must be this machine) — the server binds loopback, but
any open tab could POST to `/api/delete-run`, `/api/interface-key` or
`/api/run` without a preflight. `do_POST` requires `application/json`, caps
the body at 1 MB, and turns bad input into a 400 instead of a dropped
connection. Path containment uses `is_relative_to`, not a string prefix, on
every file route, and the `/private-data` and `/data` directory listings escape
names (a crafted URL reflected script). `/api/unload`, the delete routes and
`/api/delete-model` now also respect a run started from the CLI. Family names,
colours, `sampling_source` and `.env` key values are validated before they are
spliced into yaml / `.env` (a newline used to inject lines). `/api/review`
applies the same identifier rule as the delete routes. `report.generate_all`
runs under a lock (three thread classes called it concurrently and fought over
module globals).

**Mirror.** The build log printed `seed A -> B` for every variant, which is the
offset — and the `/mirror` page rendered that log. It now prints neither seed,
a refused variant's reason no longer quotes the private answer, and the client
can no longer supply a `seed_offset`. `settings.local.json` is never minted
over: if the file exists but cannot be parsed, `mirror_seed_offset()` and
`save_setting()` refuse rather than replace it (the old behaviour would have
lost the offset that reconstructs the held-out set).

**Reports.** Model reply text reached the flagged-task table unescaped
(`answered '<img onerror=…>'` → script on the public model page); OpenRouter
host/quant strings likewise. Both escaped. The run-delete button and its script
no longer ship in the public export. A cell whose newest run crashed but whose
older runs scored reports the status of a scored run, so the assessor stops
classifying it as infra and excluding it. `apicost.api_equivalent` returns
`None` for an unpriced model instead of pricing it at $0, and the CLI-overhead
cache is no longer overwritten by a partial-row call.

**Elsewhere.** `discover.resolve_claude_alias` used `subprocess.run(timeout=)`
on `claude -p` (the banned orphan pattern) — now `run_capped`. `gguf.read_meta`
bounds string/array lengths against the file size. `tools._resolve`,
`rescore`, and the studio guard use path containment and the shared
`runner.active_run()` (the copies only watched `runs/`). The export guard also
refuses `private/`, `settings.local.json`, `*.local.json` and `mirror.json`.
`studio publish-auth` writes the YouTube credentials straight into the
gitignored secrets file instead of printing the refresh token; the YouTube
adapter fails when the upload returns no id; the Instagram adapter no longer
publishes after its status poll times out; `studio.ps1` propagates the exit
code; `rename_model` refuses when a target already exists instead of skipping
half the rename.

**Found, NOT applied — these change scores and wait for the next minor bump:**
`scoring._first_int` parses the *first* "N passed" in pytest output (a failing
assertion message containing "100 passed" scores 0.99); the pytest lane loads a
model-written `conftest.py`/`pytest.ini` from the workspace (a hookwrapper can
flip every test to passed — add `--noconftest -p no:cacheprovider` and strip
ini files); ag-004 scores 0.6 for an empty `output.json`; the "forbidden
library" tests in py-003/004/005/007/008 are free credit on a refusal stub
(0.2–0.33); blanket `NOT STATED` earns 0.43 on hl-002 / 0.25 on hl-001; ag-006's
four 45 s per-test caps exceed the 60 s lane timeout so partial credit is
wiped; web-011 cannot detect the forbidden one-shot `Array.sort()`;
`extract_code_block` rejects ```` ```Python ```` / ```` ```python3 ```` and
prefers the last fence; `ANSWER:` is case-sensitive with no FORMAT-MISS flag
for `Answer:`; `CONTROL_TOKEN_RE` misses Gemma `<end_of_turn>` and DeepSeek's
fullwidth-pipe terminator; a hanging `page.evaluate` zeros a whole webapp lane
(needs a per-test timeout).

---

## 0.7.9 — hard is now visible on the page it describes

### Task and model pages show the measured difficulty
The lens counts (Hard 23, Frontier 2, Easy 31) were correct everywhere they
were shown, but that was only index.html and discriminate.html. MODEL_TEMPLATE
mentioned hard, frontier and discriminator zero times, and a task page showed
only its agentic tier out of meta.yaml — nothing about measured difficulty.

Task pages now carry a badge beside the category that states its own evidence
rather than asserting a label: ctx-012-aggregate-reversals-32k reads
"hard — spread 0.48 across 46 models, top-8 mean 1.00, top-to-bottom gap
+1.00. Classified discriminator." All 56 pages are labelled, reconciling with
the lens counts.

Model pages gain a score split by lens, because one mean hides where a model
loses it. minicpm5-1b's headline is 0.234; split by lens it is easy 0.368,
hard 0.017, frontier 0.000 — a model that has essentially no capability
past the easy third of the suite, which the single figure does not say.
gpt-5.6-sol reads 1.000 / 0.999 / 0.948 by contrast.

Both read from one discrimination_stats pass shared across all task and model
pages, keyed off the same per-model cell index the lenses are built from, so
the two surfaces cannot disagree about what "hard" means. A model with no
cells in a subset gets no figure rather than an invented 0.000.

## 0.7.8 — the evidence links actually work

### The site links its evidence to GitHub, and now points at the right tree
Report pages carry 10,262 links to the raw transcripts, rewritten from the
operator's `/data/` routes to `github.com/tokenwaster/llm-testing-public`. The
rewrite hardcoded `runs/<id>`, but a run id lives in one of seven published
trees — `runs/` (55), `special/` (144) or `archive/v0.2..v0.6/runs/` (133). On a
400-link sample, **185 of 400 pointed at a path that does not exist**: every
archived and every probe run.

Links now resolve the run id against a built index of all 332 published runs.
Checked exhaustively rather than sampled: all 10,262 resolve. The export prints
a warning if any link names a run in no published tree, so this cannot rot
silently. An empty `/data/` link means the evidence root and is no longer
counted as a miss.

## 0.7.7 — the site is its own deploy root

### reports/ is a self-contained deploy root
The site is 606 files and 88 MB; the rest of the repo is 54,000 files of
evidence. Cloudflare Pages caps a deployment at 20,000 files, so a repo-root
deploy is rejected — but `_headers`, `_redirects`, `robots.txt`,
`sitemap.xml`, `llms.txt`, `favicon.svg` and `og.png` all sat at the repo root
and assumed exactly that deploy.

They now land in `reports/` beside `index.html`, and every URL drops its
`/reports/` prefix. Point a Pages or Netlify project at the `reports`
directory and it serves: 606 files, headers applied, pretty URLs working.
`/reports/* -> /:splat` keeps the URLs 0.7.6 published resolving.

Two traps came with the move. `NO_CRAWL` disallowed `/runs/`, `/models/`,
`/special/` and `/tasks-refs/` to keep crawlers out of the raw evidence — but
with `reports/` as the root those paths are the run, model and probe *report*
pages, so the list would have deindexed most of the site. It is empty now,
because nothing outside `reports/` is served at all. Same for the `_headers`
`X-Robots-Tag: noindex` rules on `/runs/*` and `/archive/*`.

### The cost-basis link 404'd on 583 published pages
`cost_note()` emitted `href="info.html#costbasis"` with no depth prefix, so it
resolved correctly only from `reports/*.html`. Every model, task, run and
dataset page — 583 of them, live on the site since 0.7.5 — pointed at a file
beside itself that does not exist. It now takes a prefix, nested builders pass
`../`, and the memoised note keeps a placeholder so one cached string still
serves both depths. A test reads the AST and asserts each builder passes the
prefix its output depth requires.

## 0.7.6 — hard tasks exist again

### Hard was unreachable, and 17 tasks belonged to no lens
The suite reported zero hard tasks. Not because nothing is hard — because of the
order of the classification ladder. There are two ways to earn `discriminator`:
a low top-cohort mean, or a wide spread across the fleet. The spread test sat
*below* `floor-gate`, and a task with real spread almost always has a wide
top-to-bottom gap too, so `floor-gate` claimed it first and the spread rule
never fired.

The tasks it was swallowing are the ones carrying the discrimination:
`ctx-012-aggregate-reversals-32k` at sd 0.48, `rs-006` 0.47, `rs-010` 0.46,
`ag-007` 0.45, `web-006` 0.42. The two highest-sigma tasks at the top eight were
filed as floor gates and hidden.

Second fault: the lenses did not cover the suite. `discriminator` mapped to
hard, `ceiling`/`dead` to easy, `frontier` to its own flag, and `floor-gate`
and `mixed` to a "mid" bucket with no button. Hard + Frontier + Easy came to 39
of 56, leaving 17 tasks selectable from nothing.

Fixed three ways: the spread test runs before `floor-gate`; `floor-gate` counts
as hard, because a task that splits the fleet is what a reader means by hard,
while `frontier` stays the strict "even the top struggles" lens; and the top
cohort is the top **8** rather than a third of the fleet, which with 46 models
reached rank fifteen and made `top_spread` meaningless.

hard 0 → **23**, frontier 2, easy 31, unbucketed **0**, summing to 56. Top-8
spread reads 0.031. **`hardened` is hard ∪ frontier and drives
`--tasks hardened`** — it held 2 tasks while hard was unreachable, so the repeat
set was measuring almost nothing. It now holds 25.

### rs-014: a ledger that fights scanning, after a dead first attempt
The first rs-014 was a canonical chameleon-colony puzzle. It went 10 for 10 at
1.0 — models recalled the mod-3 invariant rather than deriving it. Deleted with
all 13 of its recorded cells. Checked whether the frame could be twisted into
something hard by asking for the minimum number of meetings instead: brute
force over all 300 solvable starts says the minimum is exactly the larger of
the two non-target counts, so every question about that system collapses to a
formula. Frame abandoned.

The replacement uses the one mechanism here with proven discrimination that is
not a memorisable insight — ctx-012's exhaustive aggregation. An append-only
ledger of `POST`, `AMEND`, `VOID`, `RESTORE` over 93 lines; 28 entries belong to
the target account and 15 count. An entry counts only if the last `VOID` or
`RESTORE` affecting it is a `RESTORE`, with whatever amount the last `AMEND`
set.

The generator refuses any instance a shortcut solves: four shortcuts are
computed per candidate and it is rejected unless all four miss and at least
three miss differently (shipped seed: 409, 564, 792, 944 against 1115). The key
is cross-checked by a second resolver that parses the rendered text rather than
the generator's own structures, because writing the key once is how the
chameleon version shipped broken. 40 seeds give 40 distinct keys; re-seedable
tasks 6 → 7.

Vetted on the operator's rule — run the weakest models first. 46 models: 33
pass, 13 fail, including `minicpm5-1b` and `gemma-3-4b`. Honest limit: all eight
top models score 1.0, so it discriminates through the middle of the fleet, not
at the frontier. Suite is 56 tasks.

### The review page stops embedding submissions
Each app opens in its own tab behind a link; nothing model-written renders
inside the review document, in either the full card or the compare grid. The
freeze was architectural, not one bad file — measured in the browser, a child
busy-loop blocks the parent 97% of the time, an `alert()` 95%, and neither
`sandbox="allow-scripts"` nor a separate origin changes that, because all
frames share one process. Compare mode was putting 132 model-written apps in
one document; the worst task is 415 frames and 6.3 MB.

One submission is worse than slow. `agents-a1 / web-013-billiards` contains
`while(r < 4)` with `r` never incremented — the model left a dead-but-running
loop above working code. Its `score.json` already recorded
`Page.goto: Timeout 30000ms exceeded` and 0 of 16 tests: Playwright could not
load it either. Items now carry a `hangs` flag read from that evidence, and a
flagged submission offers its source on a `/raw/` route served as `text/plain`
so nothing can execute. The live page stays reachable behind a confirm that
explains why one tab froze another. Healthy cards gain a source link too. One
cell of 3,506 is affected.

Also fixed: the compare grid's header arrow had no `rel="noopener"` and linked
the live app unconditionally, bypassing the guard.

### The forecast is kept, so it can be checked against the bill
`run.json` recorded nothing about cost; the estimate the confirmation dialog
computed was logged as text and discarded. That made the check impossible after
the fact for any model with history, because the data the estimate came from had
already moved.

Every run now writes `cost_forecast`: billable total split into known and
projected, unpriced cell count, ceiling, preflight objections, provider balances
at start, and a per-model row with basis and how many cells were measured rather
than projected. `report.forecast_accuracy()` pairs it against the summed
recorded cost and marks whether the provider returned a receipt or we did the
arithmetic. Shown on `/backend` under the ceiling. An interrupted run is listed
but excluded from the median, since it spent a fraction of what was forecast
for the whole thing.

Two data points so far, both conservative. deepseek-v4-flash over 55 tasks with
no prior history: forecast $0.1402 against $0.1197 billed, −14.6% — but per task
the median was −31% with a range of −97% to +505%, so the aggregate is partly
cancellation. A three-model run over 3 tasks each: −43%, and uptime does not
explain it (kimi-k2.7-code sits at 97.5% and still missed by 69%). All three
used their own measured history on those exact tasks. The lesson is that
forecast error is a function of how many cells you average over, not of whether
the basis is your own: trust the dialog on a full sweep, not on a handful.

### Cohort selector on the overview matrix
All / Local ⚡ / API·CLI beside the task lens, each with its own count. The two
axes are independent, so Local + Frontier is a valid view. Ranking runs over the
filtered rows rather than all 46 with some hidden, and the fleet-average row
recomputes for the cohort and renames itself — `ag-003-fix-package` is 0.83
across all 46, 0.65 local, 0.94 API/CLI. Verified by recomputing all 165 figures
(55 tasks × 3 cohorts) from `runs/` and comparing against what the page shows.

### An unrecognized argument names the cause
`--models minicpm5-1b,gemma-3-4b` failed with "unrecognized arguments:
gemma-3-4b". `harness.ps1` forwards with `@args`, and PowerShell parses an
unquoted `a,b` as an array, so the splat delivers two arguments — 6 argv entries
unquoted, 5 quoted. The error now explains the quoting and `--models` says
QUOTED in its help. The working form is `--models "minicpm5-1b,gemma-3-4b"`.

## 0.7.5 — whose fault was the zero

### Uptime: a zero now says whose fault it was
A score of 0 meant two different things and the site showed them the same way:
the model answered wrong, or the endpoint never let it answer. Both still count
against the model — one you cannot get an answer out of is a worse one to buy —
but they are now told apart.

Every attempt is classified from what came back. Charged to the endpoint:
`rate_limit` (429), `connect` (DNS, reset, dropped), `transport` (empty body
with no tokens and no stop reason), and provider refusals matched on their own
wording — capacity exhaustion, 5xx, "no instances available". Charged to the
model: `runaway`, `format`, `timeout`, `repetition_loop`, a rejection for
exceeding its own context window, and the CLI running out of turns. An
unrecognised phrase falls to the model, which never invents an excuse for one.

36 of 43 models sit at 100%. The seven that do not: laguna-s-2.1 **79.2%**
(32 of 154 attempts, 28 of them 429s), nemotron-3-ultra-550b-a55b-free
**92.4%** (13 of 170, twelve of them one endpoint admitting it was
oversubscribed — once by a factor of three, "94/32"), then kimi-k2.7-code
97.4%, gpt-5.6-terra 98.3%, minimax-m3 98.4%, ling-3.0-flash-free 99.3%,
gemini-3.6-flash 99.4%.

A leaderboard **Uptime** column, amber below 100%, hovering to the failing
tasks and kinds; an *Endpoint availability* row on every model page naming
them; and `#availability` on the info page stating the split, both lists, and
that the wording match is best-effort.

### A cell that never reached the provider is not a measurement
One condition: if every attempt failed with `connect` and no tokens moved in
either direction, no request was delivered, so nothing about the model was
measured. No score, and the cell re-runs. Everything that made contact still
earns what it earned — a full endpoint, an empty body, a runaway at the
ceiling, a timeout, a 400 for exceeding the context window.

It dropped exactly one recorded cell out of 3,623: gpt-5.6-terra on
web-013-billiards, two attempts, connection reset then `getaddrinfo failed`
against openrouter.ai — a resolver hiccup on the operator's machine, not a
provider with a blocked hostname. It had published at 0.0 with the summary
"run failed (all attempts errored)". That task now reads 0.975 from four
scored runs of five, and the badge says "×4/5 — 1 unscored, left out" and
names the run. metrics.json and the transcript stay, so the drop is visible
rather than silent. Four runs at 0.96–0.98 do not dilute a zero at n=5: it was
costing 0.195 on a frontier task.

### Startup 42s → 11s, and the slowest part was getting slower every week
Measured with cProfile, then before and after in fresh processes against the
same warm data.

The LM Studio log reader was quadratic: for every request marker it sliced the
whole remaining file and `splitlines()` the slice. 9,982 requests now parse in
4.5s instead of 119s, output identical field by field. That cost grew with the
size of the server logs, which only accumulate — which is why startup had
drifted back up on its own.

`load_models` re-parsed all 52 yamls per call, and one `generate_all` called it
60 times plus `get_model` 43 — 3,898 `yaml.safe_load`. Parsed fields now cache
per file on `(mtime_ns, size)` and deep-copy out, so a backend-page edit is
picked up on the next read and no caller can poison the cache. Within one
generation `load_all_runs` ran 7 times, `load_tasks` 14 and
`collect_task_data` 54; they now share one snapshot, keyed by directory and
released in a `finally`. Templates were recompiled per page: 147 jinja
compilations, now once each.

Proof it changed nothing: the whole site rendered with caches on and off in one
process — 148 files, every SHA-256 identical, 14.3s against 6.0s.

### Pick which avenues the cost probe runs
The direct API cost compare ran cli, api and gateway on every ticked cell every
time. An avenue picker now sits beside the trials box. Unknown names are
refused by name; none ticked never leaves the page.

Two things had to follow. The shortfall was avenue-blind — `results()` reports
a cell's trials as the minimum across every avenue it expects, and 0 whenever
one is missing, so after the CLI purge every cell read "short" and a top-up
would have re-run and re-billed the api and gateway legs that were already
done. Counting is now per (compare_key, task, avenue) and a leg at target is
skipped even when its cell is not, so ticking all three is cheaper than it was.
The done badge read the same blind number and now counts only ticked avenues.

Also scoped the apicost selectors to `input[data-am]`: the shared done-bar
injects its own "include completed" checkbox into the same box, so "Select all"
was ticking it as a cell and the selection posted a key of `"undefined"`.

### do_GET and do_POST become route tables
598 lines and 29 branches down to 8, then 292 lines and 33 branches down to 17.
Each `elif self.path == …` became a `_post_*` / `_get_*` method; 30 of the GET
branches matched a constant or a tuple of aliases, so `/info`, `/info/` and
`/info.html` now share one handler instead of three near-identical branches.
Three GET branches are prefixes and stay explicit after the lookup — safe only
because no exact route lives under any of them, which the rewrite proved and a
test keeps true, since a dict has no line order to settle it.

Verified structurally: every extracted body was asserted AST-identical to its
branch before the file was written, then all 49 exact paths exercised against a
live server. Two answer 404 without a `?name=`, exactly as before, and `/` and
`/index.html` hash identically. The body is still read before the 404 path
returns — skipping that leaves it queued on a keep-alive connection and the
next request on the socket misparses.

`review.Handler` and `viewer.Handler` also carried byte-identical
`log_message`, `_send`, `_json`, `_send_run_data` and `CTYPES`; review now
inherits them and overrides only `_send_file`. No duplicate function bodies
remain in the tree. A reported nesting depth of 34 in `do_GET` was an artifact
of counting `elif` as nesting — real depth was 5, and is now 2.

## 0.7.4 — the run tells you what it will cost

### Local models stop reloading once per trial
`--repeat N` wrapped the whole suite, so a local model with B context buckets
paid B×N loads in the cycle ctx1,ctx2,…,ctx1,ctx2,… `run_model_cycles` inverts
it: load a bucket once, then run that bucket's whole task list N times, writing
cycle *i* into the *i*th run dir. Measured on ornith-1.0-9b over two buckets at
`--repeat 2`: 2 loads instead of 4.

The N run dirs are pre-created and filled interleaved. That is forced by storage
— `runs/<id>/<model>/<task>/` has no per-attempt level, so N attempts of a cell
need N dirs — and it keeps aggregation, coverage, reports and the mirror
untouched. Manifests carry `cycle`/`cycles`/`cycle_group`; `run.log` is written
to every cycle's dir; the three abandon paths mark all N manifests.

`repeat=1` and every cloud/CLI model keep the old path exactly, so the change
cannot affect a normal sweep.

**A cycle reuses the previous cycle's KV cache.** Measured on
ctx-008-recall-128k: cycle 1 took 288.7s and 22,055 output tokens, cycle 2 took
18.0s and 1,381, on byte-identical input. Repeat variance now measures model
nondeterminism *plus* cache warmth rather than load-to-load variance, and
wall-time is not comparable across cycles of one load. Timing-scored tasks
should not be repeat-run this way until that is resolved.

### The run banner reports the plan instead of promising one
It printed "will cycle Nx per context load" before the load plan existed, which
says nothing about how many loads there will be — the number that matters. It now
prints, per model, the count from `load_plan` and every context in it:
`2 model load(s), each running all 2 cycles — was 4 loads. 81,920 max (1 task) +
212,992 auto (1 task)`. A test asserts the count comes from `len(load_plan(…))`,
and another fails if either caller prints its own promise again.

### CLI `harness run` crashed at report generation
A redundant function-local `from . import report` inside the `hardened` branch
made `report` local to all of `cmd_run`, so `report.generate_all()` raised
`UnboundLocalError` for every `--tasks` value except `hardened`. Run data was
always saved; only the report step died. Runs started from the web control panel
go through a different code path and were never affected, which is why it
survived unnoticed. An AST test now fails on any function-local import of a
module-level name in that file.

### One definition of the hardened predicate
`("hard", "frontier")` appeared in four places: `hardened_ids`, a set-comprehension
in the `/run` handler, a per-task boolean beside it, and a subset union in
`report`. All four now go through `HARDENED_TIERS` / `is_hardened` /
`hardened_from_stats`, and a test greps `harness/` to assert the tuple appears
exactly once. The visible effect is that `hard_todo` is sorted rather than
set-ordered, so the "finish sweep #N+1" list is stable between requests.

### The public export is now serveable on a domain
It had no `robots.txt`, `sitemap.xml`, `llms.txt`, favicon, meta description,
canonical, or social card, and `/` had nothing to serve. `tools/seo.py` generates
all of it on every publish, so it cannot drift from the site it describes: the
sitemap is built by walking the rendered pages, and `llms.txt` quotes the model,
task and run counts read back out of the export.

Crawling is scoped to `/reports/`. The evidence trees are `Disallow`ed and carry
`X-Robots-Tag: noindex` — `runs/` alone is 121 MB of JSON, which would burn the
crawl budget that the 124 pages worth indexing need. Retrieval crawlers that cite
(OAI-SearchBot, Claude-User, PerplexityBot, Googlebot, Bingbot and peers) are
allowed; the training-corpus crawlers (GPTBot, ClaudeBot, CCBot,
Google-Extended, Applebot-Extended and peers) are disallowed outright.

Archived dataset pages and per-run pages are `noindex,follow` — they are near
duplicates of the live pages and would dilute them.

### 9,304 links that would have 404'd in public
Every `/data/…` link is an operator-server route, and the export had no rewrite
for them, so 219 published pages pointed at a browser that only exists on
localhost. They now resolve to the same run directory in the public repo, where
GitHub renders the JSON — the evidence is still one click from the score.

### A dead nav link on every archived dataset page
`special.html` and `links.html` are only written for the live dataset, but the nav
emitted them unconditionally: 476 guaranteed 404s across the five archived
datasets. `_nav` now drops any page the current dataset does not render, and a
test asserts `_LIVE_ONLY` against what `generate_all` actually writes, so adding a
live-only page cannot re-open this.

### The Claude API becomes a measured avenue of its own
Twelve `claude-api-*` twins now run the full suite as scored entries beside the
CLI ones, so the same model is measured two ways. `/special`'s direct API cost
compare probes one model across all three avenues; the cheapest-ten selector
picks the tasks that cost least to re-measure. The Anthropic key is entered on
the backend page like every other key, never by hand in a file.

Claude's CLI cells carry no dollar figure. The estimate that would convert one
avenue to the other was refuted by measurement: `claude -p` is a different
agent, not a wrapper — 565,830 input tokens over 14 turns against 30,239 over
12 through the API, sixteen times as much per turn. The leaderboard reports the
CLI as-run and states that a subscription price is not a per-token price.

### The API key was billing runs that a subscription had already paid for
Adding `ANTHROPIC_API_KEY` to `.env` put it in the harness's environment, and
`Popen` handed that environment to `claude -p`, which prefers a key over the
logged-in subscription. 432 cells billed a real balance, about $35. The credit
then ran out and 345 further attempts came back "Credit balance is too low" and
were scored 0.00 — publishing `claude-cli-sonnet-5` at 0.4806 when its real
figure is 0.9447. Every poisoned cell has been purged from `runs/` and
`special/`; those legs are free to re-run on the subscription.

Three fixes, because one was not enough. No credential reaches a child process:
`util.child_env()` scrubs anything matching a secret prefix, suffix or exact
name, and it is now the default environment for `run_capped` and for the
checker that executes model-written code. A billing failure is classified
`infra` and is not retryable, so it drops the model unscored instead of scoring
a zero once per task. And a run that cannot be paid for does not start.

### Check the balance before the run, and stop at a ceiling
`run_suite` estimates the billable cost from what each model·task pair has cost
before, asks each provider what is left, and refuses if the money is not there;
`--force` still overrides. OpenRouter reports both a credit balance and a
per-key period limit, and the smaller one is what actually stops a run, so that
is the number used — $120 granted against $93.78 used still leaves only $9.49
for the week, and the balance alone would have greenlit a run that dies partway.

The second guard is a hard ceiling. Realised cost feeds a tracker as tasks
complete; passing the ceiling aborts the run and keeps everything recorded so
far. It is opt-in, set on the backend page beside the keys, and overridden by
`MAX_SPEND_USD` in the environment. Anthropic exposes no balance on a standard
key and a subscription has none at all — both say so rather than reading as
unlimited.

### Run asks before it spends, but only when it would
Clicking Run opens a confirmation only when the selection contains an API
model; local-only and subscription-only runs start as before, because a dialog
on a run that spends nothing is a click that trains you to dismiss the one that
matters. The dialog is built from the same preflight that guards the run, so
the two cannot disagree.

It splits the total into what the selected pairs have cost before and what is
projected for pairs never run, and shows how many of each model's pairs have
actually been measured. A projection prices peer token counts at that model's
own rate rather than averaging its provider's dollars: opus and haiku are
fifteen times apart, and the dollar average quoted opus at $10.44 against an
honest $26.34. Cells with no comparable data at all count as $0 and the dialog
says the real bill will be higher. Balance objections appear in the dialog and
the button reads "Run anyway".

### One HTTP transport, and a nesting depth that was not real
`review.Handler` and `viewer.Handler` carried byte-identical `log_message`,
`_send`, `_json`, `_send_run_data` and `CTYPES`. `review.Handler` now inherits
them and overrides only `_send_file`, the one that differs. No duplicate
function bodies remain in the tree.

A reported nesting depth of 34 in `do_GET` was an artifact of counting `elif` as
nesting; the real depth is 5 over a 33-branch flat dispatch. Seven functions in
the whole tree reach depth 4 and none exceed 5.

## 0.7.3 — a links page, and every comment out of the tree

### tokenwaster.ai/links
The five accounts now have a shareable landing page in the public export, built
from live run data rather than a static file, so the model and task counts it
quotes cannot drift from the site beside it. The same link block went into both
READMEs — the public one above "About this repo", where a first-time visitor
reaches it before the methodology.

### Every comment removed, private and public
826 across 64 files: 570 in yaml, 243 CSS/JS lines in the two page modules, the
rest `#` and docstrings. Each class of file was verified by the property that
actually matters rather than by eye — yaml by `safe_load` returning identical
data, ordinary modules by an AST identical apart from docstrings, and the two
page modules by rendering all 17 pages before and after and comparing with
comments normalised out of both sides. That last check is the only sound one for
those files: a CSS comment inside a page string is part of the string's value, so
AST equality can never hold across its removal.

`tasks/` and `tasks-refs/` are excluded, and stay excluded — those files are
content-hashed, so editing one changes the task's identity and invalidates every
result recorded against it.

`requirements-studio.txt` is deleted. Stripped of comments it was empty: it
declared no packages and nothing referenced it — studio adds no Python
dependencies, Playwright is already a harness dependency, and ffmpeg is an
external binary.

## 0.7.2 — social rail, tie disclosure, cohort filters

### A floating social rail, on every public page
Five accounts with official simple-icons path data (CC0) inlined — an
approximated X or Octocat reads as wrong at 17px. Placement is arithmetic:
content is capped at 1480px and centred, so the gutter is `(100vw - 1480)/2` and
a 42px rail plus air needs ~64px of it, which exists only above ~1610px. Above
that it parks in the gutter and never touches text; below it docks bottom-right
rather than sitting on the reading column. Injected once at the page-write hook,
since a `position:fixed` element only needs to be in the body.

### A tie in the task-fit table lists every model
`(21 tied)` named one model and hid twenty. It is now a disclosure listing all of
them, alphabetically so no order is implied, each a link. It opens in flow rather
than absolutely positioned, because the fit table's card scrolls horizontally and
would clip a positioned popup, and it scrolls past 280px — the largest tie is 40
models across 24 ties on the overview.

### Cohort filters where they were missing
The leaderboard podium, the cross-version rankings and the Value section had no
All / Local / API-CLI control. The podium needed renumbering, not just filtering:
medals and #N come from the server-rendered order over every model, so hiding
cards would leave the rest claiming positions they do not hold. A partial model
stays unranked in every cohort.

Version rankings now re-rank **inside** the cohort rather than filtering
positions — gemma-4-31b is rank 16 among all models in 0.7 and #1 among local.
Value gained one control above both charts; the cost chart has no local variant
on purpose, because a local model's cost is electricity, not API spend, so that
cohort shows one chart and says why.

### One header and one measure, finished
Follows 0.7.1's header work: operator pages carried a separate stylesheet and
never imported BASE_CSS, so `HEADER_CSS` is now the single declaration for both
sides, covering the page shell as well — 1480px and 30px padding everywhere,
against widths previously set in ten places. The suite carries the **Token
Waster** brand as an inlined 32px SVG using `currentColor`.


## 0.7.1 — probes, partial-row honesty, and one page shell

### Thinking-off probe: what does reasoning buy, and what does it cost?
Most of the fleet reasons by default and nothing in a scored run controlled that.
The probe runs **both legs in one job** — reasoning on, then off — so the pair is
matched on sampling and task content, into `special/`, counting toward nothing. A
task id is the aggregation key, so two conditions under one model name would
blend into one mean; this is why it is a probe and not a config.

Candidates are the nine mechanical tasks (extraction, format compliance, tool
selection, grounded lookup, needle recall). Derivation tasks are excluded because
reasoning *is* the task there — measured: both gpt-5.6 variants honoured the flag
on a three-step money problem, saved ~80% of output, and answered **$32 instead
of $25.60**, an even split.

**First result, 36 paired cells at n=3 across 6 models:** 19 *free saving*, 8
*thinking required*, 6 *not applied*, 3 *nothing to disable*, and 79.1% of cost
saved on the cells that held their score. `if-002-constraint-stack` needs
reasoning for 4 of 6 models and `ext-002-nested-normalize` for 4 — reasoning is
load-bearing on constraint tracking and structural work, and paid for and unused
on format compliance and grounded lookup.

**Support is measured, never read off a capability list.** Five models advertise
`reasoning` in `supported_parameters` and answer *HTTP 400 "reasoning is
mandatory for this endpoint"*; kimi-k3 accepts the flag, returns 200, and applies
about 40% of it. A refusing provider is skipped with nothing written, never
scored 0, and the verdict is now remembered so the picker greys it out instead of
rediscovering the refusal every run. Local models are excluded on evidence: LM
Studio left reasoning byte-identical under `enable_thinking=false`, treated
`/no_think` as prose, and returns 200 for a parameter that does not exist.

`not applied` was originally covering two different things — a provider that kept
reasoning, and a baseline that barely reasoned so compliance cannot be read from
the tokens at all. The second blamed the provider for our blind spot; it now
reads **nothing to disable**.

### A partial model earns no inferred outcome, anywhere
Sorting partial rows last was not enough. Surveyed every aggregate with a 3-of-55
model as the probe and found six surfaces presenting its mean as comparable: it
ranked **#1 in both v0.6 and v0.7** cross-version standings, was named **top and
value pick for agentic** on 3 of 8 tasks, plotted on the efficiency frontier, led
its family, showed a **"Cost / run" 100× too cheap** beside real full-suite
costs, and was offered on the compare page, which declares a winner on
whole-suite score, cost and speed.

`covered_models()` is now the single rule: an aggregate over a set of tasks is
only comparable between models that ran **that whole set**. Coverage is judged
against the set being aggregated, not always the suite — so task fit requires the
complete category, and a model that finished all 8 agentic tasks still ranks
there. Measurements are untouched: the standings and matrix still show partial
rows, last and unranked, and the per-task pages still show real scores for tasks
the model did run.

Related: the client-side lens re-sort ignored partial rows entirely, so clicking
**any** lens — including *All* — put a 3-cell model at #1, gave it the leader
highlight, and made every gap on the board measure from it. Hard and Frontier
only *looked* correct because that model had no data for those subsets.

### Every probe on one page, and Run tops up instead of piling on
`/special` is four self-contained groups — window, turns, token budget, thinking
— each collapsed, 519px against 10,535 expanded. Each cell carries an
`n/target` badge and greys out at target, a whole model row greys when all of its
cells are done, and *Select remaining* ticks exactly what is short. Target is
each probe's own trials input, so raising it to 5 reopens cells finished at 3.

**Run now tops up.** Pass *i* re-runs only tasks still needing more than *i*
trials, so a cell at target costs nothing and pressing Run twice is a no-op
rather than silently doubling the trial count. The count comes from one function
that both the page and the job read, so what is greyed cannot drift from what
runs.

### One header and one measure, on every page
The two sides of the site never matched because operator pages carry a
**completely separate stylesheet** and never imported `BASE_CSS`. Measured: bar
heights 33/97/115px with the nav sitting up to **85px lower** on some pages, and
public model pages at 96px because a long sub-line wrapped and pushed the nav
onto a second row. Widths were set in ten places — 980, 1100×5, 1200×2, 1480 —
with `_OP_CHROME` forcing 1200 over all of them, which is why Run was narrower
than the overview.

`HEADER_CSS` is now the one declaration for both, injected into the operator
pages after their own `<style>`. The header is brand + title + nav at a fixed
56px and nothing else: sub-lines, three dataset pickers and the Stop-run button
(which was nested *inside* an `<h1>`) moved to `.pagebar` below. Measured after,
17 page types × 4 widths: one geometry, one measure, no controls in any header,
no hidden nav links.

The suite now carries the **Token Waster** brand — an inlined SVG on a square
32px footprint using `currentColor`, so it themes both ways and needs no
per-page path from `models/` or `tasks/`.

### The special page's output is public, with the evidence behind it
`special.html` rendered only the window probe; the turns and budget summaries
were already in the public module and simply never drawn. All four probes now
publish there, controls excluded. `special/` leaves the export deny-list, so
every probe run ships with the same per-cell `metrics.json`, `score.json` and
transcript as a scored run — the numbers can be checked against the calls that
produced them. `thinking.py` becomes public for the same reason `mirror.py` is.

### laguna-s-2.1 moved to LM Studio; laguna-s-2.1 is throttled out
`laguna-xs-2.1` now serves from LM Studio. The name is unchanged so the hosted
history still links through the version-over-version table, and nothing blends:
all 87 hosted cells are frozen in the 0.5/0.6 archives. `context_length` stays
unset — copying the peers' 96000 ceiling looked right and truncates the 64k task.
`supports_tools` stays true although LM Studio omits `tool_use` from this model's
capabilities, because it emits a well-formed tool call when asked and 8 agentic
tasks ride on that flag.

Separately, `laguna-s-2.1` (a different model) is **49% rate-limited** — 24 of 49
calls across every dataset. It has one endpoint, Poolside itself, so there is no
host to route around; `is_byok: false` means the shared OpenRouter quota is the
ceiling. Every 429 arrives with no `Retry-After`, so the backoff is blind. It has
never reached a non-agentic task, because `ag-*` sorts first and three
consecutive refusals abandon the model — 4 cells completed, all 1.0.

### The private held-out mirror is reachable, and refuses a variant it cannot grade
The mirror measures contamination instead of asserting immunity: the public set
stays fully open (a correct reply in `runs/` *is* the answer key, so hiding tasks
would only cost auditability) and a private variant of the same task, regenerated
at a different seed, is held back. A model that scores markedly higher on the
published instance memorised *that instance*.

It had a working core and no way to reach it. Now `/mirror` builds the variants at
a seed offset, runs them into `private/runs/`, and shows the public-vs-private
delta; `/private-data/…` browses the private transcripts, because reading one is
the only way to act on a delta. The **measurement** is public even though the
controls are not — info page `#mirror` carries the coverage fraction and the
per-model table, and each model page gains a *Held-out mirror* row with its
per-task pairs.

**Building it found the core shipping a variant that could not be scored.**
ctx-013's generator wrote `prompt.md` and *printed* its five answers for a human
to paste into `checker.py`. Re-seeded, the mirrored copy therefore carried the
**public** key against a ledger it had never seen: every model would have scored
0, and a 0 on the private instance beside a pass on the public one is exactly the
shape of a contamination finding. The frontier long-context task would have
accused the whole fleet.

- The generator now **emits `checker.py`** from the values it computed —
  byte-identical to the shipped file at the shipped seed, since the task is
  content-hashed over raw bytes and 26 recorded results carry that hash.
- `build_mirror` **refuses** any variant whose answer key the generator did not
  rewrite, or rewrote to identical bytes, and grades every admitted one against
  itself (correct → 1.0, empty → 0.0) before letting it count — rule #5 applied to
  generated content no human read. A refused variant is *removed*, not flagged, so
  a run cannot pick it up. Reasons land in `private/mirror.json` and on the page.
- Coverage is stated against the whole suite: **6 of 55** tasks are re-seedable, so
  every surface says what the check is silent about rather than reading as full
  coverage. With no private runs yet, all of them say **no claim is made in either
  direction**.
- `active_run()` watches `private/runs/` — a mirror run uses the same GPU and CLI,
  so it holds the one-run-at-a-time lock. The delta is frozen while a run executes
  rather than recomputed on every poll.

**A full sweep is one action: `/run` with "then mirror" ticked.** The public suite
runs, then a **second leg** of the re-seeded variants into `private/runs/`. It is
deliberately a second leg and not extra tasks in the public run, because a variant
carries the **same task id** as its public counterpart — a private result in
`runs/` would be indistinguishable from a public one and would merge into that
cell's mean, quietly averaging a held-out score into the published number. Two
trees is the invariant, not a convenience, which is also why the private variants
are absent from `/run`'s task list.

- Scoped to the selected tasks that have a built variant, and the hint beside the
  checkbox says how many that is: a hardened-only or `✦ New` run has no public
  score for the others, so running them would buy a private number with nothing
  beside it.
- The mirror leg runs **after** the public one, so every cell the delta pairs has
  a public score; a stopped run does not start it.
- Private run ids are suffixed `-mirror`. Ids are second-resolution, so a fast
  sweep started both legs in the same second and named them identically in two
  trees — a log line naming one did not say which.
- The progress header names the running leg, since the run report shows the public
  leg's results and not the private ones.

### Decided: a model that reasons past its budget keeps its 0
A cell where the model spent its whole output allowance in the think channel and
emitted nothing readable **scores 0, the same as a wrong answer**. Settled
deliberately rather than left as an inherited default, and now stated as a caveat
on the info page instead of being discoverable only by reading `metrics.json`.

The reasoning, in the open: the budget is uniform, so a model that cannot fit its
reasoning inside it did not complete the task under the conditions everyone else
faced. The cost is stated alongside — that 0 does not distinguish *could not do it*
from *was not given room to say so*, and the same model may answer correctly at a
larger budget. The token-budget probe below exists so that question is answerable
rather than assumed, and its results stay in `special/`, counted toward nothing.

### Token-budget probe: was our ceiling doing the measuring?
Some zeros are not capability. A thinking model can spend its whole output budget
in the **think channel** and emit almost nothing a checker can read — measured on
agents-a1 across a 3×6 sweep: **32,766–32,768 of 32,768 tokens reasoning, 0–2
tokens of answer, eleven of eighteen attempts**. Those cells are marked
`status: "scored", score: 0.0`, so they are in the mean, and the number records
"cannot do the task" when what was observed is "was not given room to say so".

`/special` gains a third probe beside the window and turn-budget ones: re-run the
affected cells with `max_tokens` raised, into `special/`, which counts toward
nothing. The verdict separates outcomes the single 0.0 was merging — **converted**
(our ceiling was the measurement), **spoke, still wrong** (the zero was right for
the wrong reason), **still mute** (no budget makes it converge). Time is raised in
proportion to the budget, since a doubled allowance on the original deadline would
be cut off by the clock instead and answer a different question.

Qualification is strict, and every rule came from a false positive on live data:

- **Missing token accounting is not evidence.** Coercing a null `tokens_out` to
  zero visible tokens admitted 20 cells across 9 models on nothing at all.
- **`stop_reason == "length"` is not enough.** qwen3-32b stopped at "length" after
  1,799 of 32,768 tokens because prompt + output filled its loaded *context
  window*; a bigger budget cannot fix that. A cell must reach ≥90% of its own
  configured budget, so the threshold is relative to the model.
- **A runaway that answered does not qualify** — that is a loop or a clipped
  reply, and more budget feeds the loop.

33 candidate cells become **7 across 2 models** once all three rules apply.

**A run-launching bug found by testing this.** `want = selection or matrix` treated
an explicitly empty selection as "unspecified" and fell back to *every* qualifying
cell — so posting `{"selection": {}}` started a real GPU run across the whole
board, which it did, here, before being stopped and cleaned up. Absent now means
all; present-but-empty means nothing. The window and turn probes carried the same
conflation and are fixed with it, as is the handler that collapsed `{}` to `None`
before the job ever saw it.

### Subset standings now require the whole subset, like every other page
The discriminate page ranked a model on Hard / Easy / Frontier if it had scored
**half** the subset. The leaderboard and the overview matrix have always done the
opposite — a model that has not attempted the whole set sinks below every complete
one, because the mean of a partial row is not comparable to a full one — so the
same model was ranked by one rule on one page and another rule on the next.

It was not hypothetical. On the live data, **`glm-5.2` sat at #1 on the Hard
subset with a perfect 1.000 from 2 of its 5 tasks**, displacing
`claude-cli-fable-5`, which had scored all five at 0.988. Skipping the three tasks
you might lose is not a way to win a subset.

Now only models that scored every task in a subset are ranked. Partial models are
still listed — below every ranked row, most coverage first, with a badge saying
what they actually completed — because "not measured here" is information, and
dropping them would hide it. An unranked row reports no rank *move* either: a shift
measured against a rank it never held is a number about nothing.

The sort was the other half of the hole. Every standings table is sortable, so one
click on "score" floated a partial row back to the top — including on the
leaderboard, where a model with 1 of 55 tasks could lead. The shared sort now keeps
partial rows last on every column and in both directions.

### The mirror's method ships; its key does not
Three things had to change before the public export could carry the contamination
measurement, all found by simulating the public build rather than reading the
allowlist.

- **`harness/mirror.py` shipped nowhere.** It was in neither `PUBLIC_HARNESS` nor
  `PRIVATE_HARNESS`, and `report.py` imports it inside a `try/except` — so in a
  public clone the import failed and the whole Contamination → held-out-mirror
  section *silently vanished*, along with the per-model row. Verified by rendering
  the public build with the module hidden. It is now on the allowlist.
- **The seed offset was a constant in the code.** `tasks-refs/` is published and
  the generators are deterministic in `SEED`, so a published offset is a complete
  recipe for regenerating the held-out variants. `config.mirror_seed_offset()` now
  reads it from `MIRROR_SEED_OFFSET` or gitignored `settings.local.json`, minting
  one per operator if absent. **Publish the method, keep the key.**
- **The offset and the private seeds are no longer rendered in any page.** These
  screens get recorded for the video series, and either value reconstructs the
  held-out set. They stay in `private/mirror.json` and `MIRROR.txt` on disk. A test
  asserts they do not come back out through the page payload.
- **Two new test files would have broken a fresh public clone**: `test_mirror_leg`
  imports `harness.jobs` (explicitly private), and `test_mirror` exercises
  `private/` and reads `tools/export_public.py`, none of which ship. Both held back.

**A build is now refused while any run is executing.** A build `rmtree`s and
rewrites `private/tasks/<task>` — the exact path a run reads its prompt from — so a
rebuild mid-run swaps the paper out from under the exam and the recorded result
belongs to neither variant. The guard was only in the web handler; the test suite
calls `build_mirror` directly and **did rebuild the live variants 16 seconds into a
real mirror run**. No harm done that time (same pinned offset, deterministic
generators — verified all 13 variant files byte-identical to a fresh build), which
is luck, not a safety property. The guard now lives in `build_mirror` itself, the
endpoint turns it into a 409, and the mirror tests build into a sandboxed private
tree so they can never touch the operator's variants.

`active_run()` watching the private tree also exposed a test-isolation gap:
`test_studio` redirected only `RUNS_DIR` while asserting "nothing is running", so a
live mirror run failed it. It now isolates every tree that shares the GPU/CLI.

### The contamination verdict is sized by task count, not a fixed cutoff
The delta was coloured red at `≥ 0.15`. With 6 paired tasks one task flipping
1.0→0.0 moves the mean by `1/6 = 0.167`, so a **single** differing task tripped
"investigate" — at one trial per cell, well inside noise. `mirror.delta_band` now
returns `flat` / `watch` / `suspect` in units of *tasks' worth of difference* (one,
two, beyond), and the operator page, the info table and the model row all read it
so they cannot disagree. Re-seeding is not difficulty-neutral, so `flat` is the
expected result and is stated as such.

First real measurement, from two frontier models across all six variants:
`claude-cli-fable-5` scored **1.000 public / 1.000 private** (delta `+0.000`) and
`claude-cli-opus-5` **1.000 / 0.967** (`+0.033`, one checkpoint of ctx-013) — both
flat. Solving unpublished instances as well as published ones is the *learned the
skill* outcome, measured rather than argued.

### Sampling is now CONFIRMED RECEIVED, not just declared
`sampling_used` on a cell records what the harness *intended* to send. That is a
different claim from "the provider got it", and **every configuration bug this
suite has shipped lived in that gap** — a value written in a yaml that never
reached the model, found by accident after it had already affected results.

LM Studio logs each request's full body, so for local models the gap is closable
from the server's own account. `lmstudio.received_requests()` parses the log
(`~/.lmstudio/server-logs/`), and `confirm_sampling()` joins each attempt's
`t_start` to the request the server logged for that model, comparing every value
including `max_tokens`. Local model pages gain a **Sampling confirmed received**
row beside the sampling it verifies.

It catches four distinct shapes, each covered by a test that proves the detector
*fires* (a check that can only say "fine" is the same free credit these tests exist
to prevent in task checkers): a value that changed in flight, a value that never
arrived, a value **we never sent** that arrived anyway (an app-side preset
injecting one would move results invisibly), and a `max_tokens` that did not apply
— which is exactly how the Claude models ran uncapped for a whole dataset. JSON
renders `1.0` as `1`, so comparison is numeric, not by type. A cell with no logged
request is `unlogged`, not failed: the logs rotate and predate the check, so
absence of a record is not a finding. Cloud models are not checked at all rather
than claim a confirmation nobody earned.

First result: `agents-a1`, **20 of 20 requests confirmed identical** — all six of
the creator's published values plus the 32,768 budget arrived exactly as sent. What
the log cannot prove is that the sampler *honoured* `repetition_penalty` under that
name; receipt is confirmed, application is not. (Also settled while looking: LM
Studio exposes no *load-time* sampling state to poll, because on the OpenAI-compat
endpoint sampling is per-request — `/api/v0/models` reports load state only. And
`~/.lmstudio/config-presets/` is empty, so an unset knob really does fall through
to llama.cpp's own default rather than a hidden app preset.)

### Sampling: a creator's published preset can be entered as a whole
Creators publish sampling **per use case, as a set of knobs chosen together** —
Qwen's thinking preset is temperature + top_p + top_k + min_p at once. The
`/manage` editor exposed one temperature column per profile, so a real preset
could not be entered at all and the yamls were being hand-edited. Replaced by a
per-model summary plus an expandable grid: every profile × every sampling key,
with the task categories each profile governs shown beside it. The backend already
accepted full profiles; this was only ever a UI limit.

Two adjacent defects, both found by round-tripping a real preset through the
endpoint rather than reading the code:

- A POST carrying **only** profiles answered `{"ok": true}` and wrote **nothing** —
  the profile block sat inside a guard that never tested for it, so its validation
  never ran either and a bad profile name passed silently.
- `set_yaml_key` replaced the whole line, **destroying that line's own trailing
  comment**. Every save rewrites `max_tokens`, so any save silently deleted
  *"uniform thinking budget across all local models (fairness)"* — the value kept,
  the reason gone. It now carries across, and a `#` with no preceding whitespace (a
  URL fragment in `sampling_source`) is correctly not treated as a comment.
  `set_yaml_key` had no tests despite writing the operator's config; it has six.

`load_tasks()` resolves its default per call — binding `config.TASKS_DIR` at def
time froze the real `tasks/` into every no-arg caller, so nothing could redirect
them.

### CHANGELOG repair
Cutting 0.6.18 renamed the *first* `## Unreleased` in the file — which was the one
quoted inside the layout note above — so the note lost its second half, the
version heading ended up mid-paragraph, and a duplicate `## Unreleased` was left
stranded 150 lines down. `_changelog_for_version` could not find `## 0.6.18` at a
line start, so the info page's "this dataset's changelog" was serving the whole
file, preamble included. Note restored, heading back on its own line, stranded
section folded in — the same repair fb6cf1b6 made once before, so when cutting a
version match the heading at a line start.

### Three frontier tasks built + reference-verified (not yet in a version)
Targeting the top-8 tied cohort, each on a lane that already discriminates and
each multi-checkpoint so partial credit spreads: `web-013-billiards` (webapp; a
`window.sim` physics API graded on reflection/friction/elastic
collisions/pockets/determinism, 13 checks), `ctx-013-ledger-supersede-64k`
(123k-char settled-balance aggregation under void/amend noise, response lane,
5 answers), `rs-013-statemachine-trace` (40-op adversarial stack-machine trace,
response lane, 5 answers). All 1.0-good / 0.0-empty; traps 0.15 / 0.20 / 0.00.
**Awaiting the top-8 calibration run and a version decision** — admit only if
σ(top-8) ≥ 0.15. Nothing here bumps SUITE_VERSION or archives yet. Generators and
reference apps in `tasks-refs/`; see `docs/PUBLIC-FEEDBACK-ROADMAP.md`.

---

## 0.6.18 — the fairness budget applies to Claude too

### The token budget was never enforced on the Claude CLI
Rule #3 grants every **non-claude** model `max_tokens: 32768`. Claude was exempt
— not by choice but by transport: `claude -p` takes no max-tokens flag, so
nothing bounded its output. That produced a real double standard on exactly the
tasks that decide the board:

| ctx-013 | tokens | score |
|---|---|---|
| hy3 | capped at 32,768, cut off mid-thought | **0.0** |
| claude-cli-sonnet-4-6 | uncapped, **64,465** (2× the cap) | **1.0** |

The claude yamls also declared `max_tokens: 16384` — half the fleet's — which
was fiction, since it was never applied. Now 32768, and enforced.

- **Enforced post-hoc** in `ClaudeCLIAdapter._parse_result`: output past the cap
  is dropped from the END of the visible text (a model thinks first and answers
  last), `stop_reason` becomes `length`, and the raw count is kept as
  `over_cap_tokens`. Proportional truncation was tried and is wrong whenever
  reasoning dominates — sonnet-4-6 spent 64,465 tokens on ctx-013 yet emitted
  105 chars, because the CLI keeps reasoning out of `result`.
- **Rescored all six over-budget cells** by rebuilding each artifact from the
  capped reply and re-running the same checker. Every one loses its closing
  artifact to the budget (`</html>`, or the ANSWER lines): sonnet-4-6 ctx-013
  1.0→0, sonnet-5 ctx-013 0.6→0, sonnet-4-6 web-013 0.5→0, and the two
  human-graded web-012 cells (fable 1.0, opus-4-8 0.9467) →0 — craft cannot
  rescue a submission the budget forbade. Prior grades kept as
  `voided_human_score`.
- `over-budget` is a new assess category attributed to the **harness**, checked
  before the pass short-circuit precisely because these are usually passes.

### Silence is not a spiral
The claude no-output guard is retired. It killed anything silent for 300s, but
the window probe measured those same models answering correctly after 800–1160s
— they were thinking, not looping. A **real** spiral is a detected repetition
loop (`_LoopGuard`, streaming models only); silence is a `timeout`, meaning the
window is too tight. Removed the 28 claude silence-zeros so a re-run scores them
honestly.

### Refused requests stop being scored as failures
A provider 4xx means the model never saw the prompt. `request_rejected` /`auth`
now drop the task **unscored** and skip the model (deterministic — the next task
would be refused identically), instead of writing a wall of zeros: kimi-k3 took
55 of them because Moonshot rejects `temperature: 0.2`. Context-overflow 400s are
explicitly excluded — that is a real limit and must keep scoring 0.

### Scoring and ranking corrections
- `web-001-desktop` was failing working file browsers: the nav tests
  double-clicked the label inside each entry, which a correct app may set
  `pointer-events: none` on. Now targets the entry. fable-5 and sonnet-4-6 were
  understated; rescored.
- Trap attribution is numeric-aware, so `40 seconds` records as the trap it is.
- Aggregate verdicts describe a run that actually **lost** points, instead of
  labelling a cell by its newest (possibly passing) run — which branded a
  correct `185/3` "incorrect".
- **Tied models share a rank** (competition/1224 ranking) on the standings and
  the discriminate subsets. Ten models score exactly 1.0000 on Easy; they were
  numbered 1..10 with the later ones shown as having *dropped*.
- Matrix rows follow the leaderboard rule: a model that has not attempted the
  whole suite ranks **below** every complete one (a 1-of-55 row was sitting at
  the top).

### Cost
- The openai-compatible adapters now capture `prompt_tokens_details.cached_tokens`,
  and cache multipliers are per-provider (`cache_read_mult` / `cache_write_mult`),
  defaulting to Anthropic's 0.10×/1.25× only for Anthropic and **1.0× elsewhere** —
  no discount is ever invented. `cache_read_per_mtok` takes an absolute rate;
  kimi-k3 is set to Moonshot's published $3.00 / $0.30 cached / $15.00.

### Operator
- `/manage` sets model prices by hand (for providers that publish no catalog).
- `/backend` manages interface keys per row with a live **Test**, and flags a
  key **shared** between two interfaces — which is how a Moonshot key silently
  overwrote `OPENROUTER_API_KEY` and 401'd every OpenRouter model.
- `/run` gains Hard / Frontier / Easy / Hardened selectors with five distinct
  marker colours, all derived live from the discrimination tiers; the discriminate
  page gains the **Frontier** lens.
- Runs persist their narration to `runs/<id>/run.log`, and tasks dropped without
  a score are recorded in the manifest's `dropped_unscored`.

---

## 0.6.16 — compare page, contamination & sample-size honesty, freshness

Four roadmap items (`docs/PUBLIC-FEEDBACK-ROADMAP.md`), all working in the
operator and public builds:

- **Head-to-head compare (D3).** New `/compare` page: two model dropdowns in the
  header, a side-by-side metric table with per-metric winners and deltas, and a
  per-task matrix grouped by category with a swatch + delta per task. All numbers
  are embedded once as JSON and rendered client-side, so it works on a static
  host with no server. Linked in the nav; routed in both servers.
- **Contamination & memorization (G3).** New `info.html#contamination` section
  stating the guards — original (non-public) tasks, twisted-classics that score
  memorized answers zero, behaviour-graded apps, freshly-assembled long-context
  payloads, content-hashing — and what is *not* claimed.
- **Sample-size honesty (G5).** New `info.html#samplesize` section with the real
  counts (runs, models, scored cells, total graded trials, % of cells with
  repeats) and how the 95% band is computed, all derived from the data.
- **Freshness (G6).** The overview shows "data as of <newest run date>" and links
  an Atom `feed.xml` of models entering the benchmark. Both derive from run
  dates, not the wall clock, so the shipped `reports/` stay byte-stable between
  publishes.

## 0.6.15 — confidence bands + public-site fixes

**Headline confidence (G2).** Every model's score now carries its 95% band
(±1.96·SE across the task set), shown on the overview matrix, the leaderboard
podium, and the model-page raw-score tile. On the matrix, a model is marked ≈
when its band overlaps the leader's — i.e. it is not statistically
distinguishable from #1 on this suite. On the current data that flags the top 8
as one tied cohort, the honest reading of the frontier compression the
discriminate page already reports. Computed from scores already on hand — no new
runs. Presentation only, but bundled here under a patch tag.

**Cost is one pass, by design (confirmed, not changed).** Cost and total time
aggregate as the MEAN per model·task (`cost_usd` is in `_aggregate`'s
`_MEAN_FIELDS`), summed across tasks — i.e. the cost of one full pass, not
inflated by how many times a model was re-tested. Uniform across the tile,
podium, and leaderboard.

**Public-site fixes** shipped this cycle: model pages link out to Hugging
Face / OpenRouter without needing the private model yaml; the `/data` browser
resolves archived-dataset runs (was 404ing ~2600 links); the info-page catalog
and run-report grid no longer emit dead task links; the public build defaults to
port 9001; the rendered `reports/` site now ships in the public repo. A stale
call convention that crashed the operator `/backend` endpoint was fixed.

## 0.6.14 — price refresh + free-tier honesty

`harness prices` re-reads gateway list prices into the model yamls and stamps
`pricing_asof:`, so a frozen snapshot stops quietly turning into a lie. Dry-run
by default, `--apply` writes. LOCAL models are excluded: they are served over the
same openai-compatible provider and their ids often match a catalog entry
verbatim (`qwen/qwen3-32b`), but they cost measured electricity, not the
gateway's rate — the first dry run caught exactly that and would have stamped
cloud prices on six local models.

The first real refresh found the drift this exists for: **four free tiers had
already ended** (gemini-3.5-flash 0 -> 1.5/9.0, kimi-k3 0 -> 3.0/15.0,
kimi-k2.7-code, gpt-oss-120b) and glm-5.2 had nearly doubled (0.42/1.32 ->
0.819/2.574).

It never rewrites history: `cost_usd` is computed per result at RUN time, so
refreshed prices apply to future runs and to anything that displays list price —
already-recorded costs stay as they were (and for gateway models those were the
actual billed amount anyway).

Task fit also stopped letting a promotional `:free` price win "cheapest that
works" — free-tier is derived from OpenRouter's `:free` id, promos are shown
apart as "free now" with a ⏳ label, and the pick now names durable costs (local
electricity or a genuinely paid API).

## 0.6.13 — five public-capability lanes

The suite was developer-heavy (code, logic puzzles, long-context, one-shot apps)
and blind to what the general public actually uses LLMs for. Added five new
categories, each with a **discriminator** (broad separator) and a **frontier**
(top separator) task — 10 tasks, 42 → 52:

- **instruction-following** (if-001 exact-format, if-002 stacked self-referential
  constraints) — does the model obey precise output rules.
- **hallucination** / abstention (hl-001, hl-002) — grounded-passage QA where some
  questions are unanswerable-from-text; correct = abstain, not fabricate.
- **math** (math-001 money multi-step, math-002 multi-phase pipe rates) — practical
  numeric word problems, distinct from the reasoning lane's logic puzzles.
- **extraction** (ext-001 fields→JSON, ext-002 nested/normalized with null-not-guess).
- **tool-use** (tool-001 select+fill, tool-002 refuse-to-fabricate-missing-args) —
  **prompt-based JSON** call generation, so the Claude CLI flagship and non-tool
  locals all participate (no native tools API required).

New **`response` scoring lane**: the model's raw reply is saved as `response.txt`
and a `checker.py` runs against it (same pytest machinery as the code lane, no
forced format instruction). Math uses the existing numeric answer lane. All 10
reference-verified — known-good → 1.0, empty → 0.0 — via
`tasks-refs/_verify_response.py` and `_verify.py`.

Added **mid-baseline as a patch** (no archive, same 0.6 bucket): existing models
show the new tasks as "not run" until topped up. Select them with the **✦ New**
quick-select on /run or `harness run --tasks new` (`config.NEW_TASKS`). Engine
touch-ups: `rescore.py` handles the response lane; the /info lane guide lists it.
tests/test_new_lanes.py; the hardened "every lane represented" invariant now
scopes to established lanes (new lanes start unhardened by design).

## 0.6.12 — coalesce fitting buckets into one load

Per-context bucketing reloaded a model once per distinct context even when every
bucket fit VRAM — gemma-4-e4b (5.3GB, needs only 14.6GB even at its 205k context)
was doing 5 loads for nothing. load_plan() now coalesces all buckets that fit
('--gpu max') into a SINGLE load at the largest fitting context, and keeps only
genuine overflow buckets separate (each on '--gpu auto' at its own context, so an
oversized task isn't loaded at a needlessly larger window). Result: e4b and
gemma-4-12b load ONCE (all 42 tasks); gemma-4-31b loads 3x (40 tasks --gpu max @
82k, then the two overflow tasks on auto) instead of 5. Score-neutral (a task run
at a larger-but-fitting window produces the same output). tests/test_context_load.py.
Patch, no archive.


## 0.6.11 — 'auto' means omit the flag (fix 0.6.10)

0.6.10 passed `--gpu auto` for overflow buckets, but lms only accepts `off`,
`max`, or a 0..1 number — it rejects `auto` ("not a number"). So the overflow
loads FAILED and fell back to a JIT load at the model's native context, i.e.
straight back to the spill-freeze. Auto is lms's default when `--gpu` is omitted,
so load_model now omits the flag for "auto" (only passes `--gpu` for "max"/"off"/
ratio). tests/test_context_load.py covers it. Patch, no archive.


## 0.6.10 — VRAM-aware GPU offload (fix 0.6.9's spill-freeze)

0.6.9 forced `--gpu max` on every local load. Great when the model fits (8 -> 57
tok/s), catastrophic when a context is too big: `--gpu max` puts ALL layers on
the GPU regardless of fit, so an oversized bucket (gemma-4-31b's 128k task, ~38GB
working set on a 32GB card) spilled into Windows shared system RAM at ~0.03 tok/s,
the 300s warm-up timed out, the model was skipped, AND it was left resident —
pinning 32GB of VRAM and freezing the whole desktop.

Now the offload ratio is decided per bucket from the GGUF footprint + the card's
VRAM (`_bucket_offload`):
- fits VRAM (with 10% headroom) -> `--gpu max` (full GPU, fast).
- would overflow -> `--gpu auto` (LM Studio parks the excess on the CPU; the task
  runs slow ~5 tok/s but COMPLETES, VRAM keeps headroom, no freeze). Verified:
  gemma-4-31b @ 205k with auto = 2.1GB VRAM used / 30GB free, 4.8 tok/s, vs
  `--gpu max` 32.1GB pinned / 0.03 tok/s / hang.
- can't measure (no nvidia-smi or GGUF header) -> `auto` (never risk a spill).

And a local model is now UNLOADED on every exit path (run_model's finally: done,
warm-up fail, rate limit, crash), so a finished or aborted load never sits pinning
VRAM. That was the second half of the freeze.

tests/test_context_load.py covers the max/auto/unknown decision. No archive
(patch). 

## 0.6.9 — local models actually use the GPU

### Full GPU offload + batch-sized context

Local models crawled at ~8 tok/s on a 32GB card with VRAM to spare. Two causes,
found by measuring GPU utilisation during generation (17%, not offload-looking),
not by theory:

1. **`lms load` defaulted to "auto" GPU offload**, which left transformer layers
   on the CPU even with 11GB VRAM free — GPU sat at 17%, one CPU core pinned.
   Forcing **`--gpu max`** puts every fitting layer on the GPU: gemma-4-31b went
   **8 → 57 tok/s (17% → 82% GPU)**, verified through the harness's own loader.
2. **The run loaded ONE window sized to the largest task.** One 128k-context task
   (ctx-008) forced a ~205k window (~37GB > card), so even `--gpu max` couldn't
   fit it and the *whole run* spilled to shared system RAM. Now
   `context_buckets()` groups tasks by the window they need and loads ascending:
   the ~40 short-context tasks load in a ~49k window (~28GB, fully on GPU, fast)
   and only the genuine long-context task loads oversized and stays slow.

Both were needed: `--gpu max` alone still crawls if the window doesn't fit (a
single load at 205k timed out); bucketing alone doesn't help if auto-offload
leaves layers on the CPU.

Scores are unchanged (same prompt/budget/weights → same output); only speed
moves. So local-model speed metrics step up on this date and are **not comparable
to earlier runs** — the /info page says so, and each run stamps its load plan
(`load_strategy`, `context_groups`) into `model_meta.json`. No `SUITE_VERSION`
bump: run-engine behaviour, nothing tested or scored changed. Removed the now
dead `needed_context`. Tests: `tests/test_context_load.py`.

## 0.6.8 — test it again and the number gets better

**Patch bump — the aggregation basis changed, and no existing number moved.**
Proven, not asserted: rendering the whole site with the previous code and diffing
gives **630 of 630 score chips identical**. Every model·task in the dataset has
been measured exactly once, and the mean of one value is that value. The change
only takes effect the first time something is actually re-tested — so v0.6 stays
live and keeps its baseline rather than being archived behind a new minor.

### What changed

Aggregation was **latest result per model·task**. It is now **the mean of every
run of that model·task in the dataset**. Testing something again fleshes the
number out instead of replacing it.

Latest-wins had never once had to disambiguate anything: not in live v0.6 (7
runs, 630 pairs) and not in the v0.5 archive (22 runs, 1,365 pairs). Zero pairs
were ever measured twice. The rule was untested and, for repeat trials, wrong —
simulating `--repeat 3` with trials of 1.0/0.5/0.0 reported a headline of
**0.0**, the last trial, worst purely by run order, while the σ column reported
±0.408 for three samples the headline had thrown away.

### The rules

- **Mean of every scored run.** Order cannot matter; a 4th run moves it again.
- **Unscored runs stay out of the mean** (crash, spiral, DNF) — `_summarize`
  counts only `status=="scored"` toward a model's average, so a failed trial must
  not silently become a 0 here when it isn't one there. The run still counts as
  having happened (`n_runs`), and history keeps everything.
- **Cost, wall and tokens mean rather than accumulate.** They describe ONE pass,
  so re-testing must not make a model look slower or more expensive.
- **A rescore still supersedes** — it re-grades the same run in place rather
  than adding one. A genuinely botched run is deleted on /manage
  (`/api/delete-result`, run·model·task granularity) rather than averaged in.

### Honesty in the UI

A mean of several runs must never render as a lone measurement: a score built
from more than one run now carries `±σ` and an `×N` badge naming the runs, and
the files link says it opens the newest of N. Every heading that claimed "latest
result per task" now says what it does. `info["latest"]` is renamed
`info["agg"]` across report.py and assess.py — a key called "latest" holding a
mean is exactly the kind of lie that bites later.

/info documents the new basis, including that a rescore supersedes but a re-run
averages.

Tests: `tests/test_aggregate_repeats.py` (16) covers the mean, order-independence,
the 4th-run case, unscored exclusion, all-unscored, and the cost/wall means.

### σ is now per task, and it names the culprit (no bump — presentation)

The consistency column was the spread of a model's whole-**suite** average
between runs. It answered nothing. It read `—` for **all 15 models**, because
each has exactly one run — and the moment it *did* have data it would have been
wrong: a partial re-run of 5 hard tasks gets compared against a 42-task pass and
the gap reported as "inconsistency". Spread only means anything against the
**same** task.

- **`σ per task`** on the overview — the mean of the per-task σ over the tasks
  actually re-run, with a sub-label saying how many were (`2 tasks re-run`), and
  a tooltip listing the worst offenders. When nothing has been repeated it says
  so and names the command that would fix that, instead of a dead dash.
- **`Least stable`** column — the single task whose score moved most. This is
  the question the old column couldn't answer.
- **A σ column on each model page's per-task table**, which is where "which task
  is flaky" actually gets read.

Three states that used to look identical are now distinct: run once (`—`), run
3× and never moved (`±0.000`), run 3× and wobbled (`±0.471 ×3`).

Verified by forcing repeats against live data — grok-4.5 re-run on
rs-011 (0.0/1.0) and web-007-life (1.0/1.0) renders `±0.236 · 2 tasks re-run`
with `Least stable: rs-011-gear-axle-train ±0.471`, while its steady task shows
`±0.000 ×3`. Tests: `tests/test_consistency.py` (9). 160 passing.

Also quoted the model page's `/data` links (they interpolated the raw model name
into a URL).

## 0.6.7 — the fan that wouldn't stop, again

**Patch bump — process hygiene in the grading lanes.** No test changed its
verdict: `ag-002`/`ag-006` were re-scored against real saved workspaces and
returned exactly what they returned before (glm-5.2 1.0 → 1.0, qwen3.5-9b
0.0 → 0.0). `ag-002` and `ag-006` do get new `content_hash` values, since their
checker source changed; that is provenance, not invalidation — no recorded score
moves, and `task_hash` has never gated aggregation.

### The bug

After a finished run the fans stayed at full. A `python.exe` was burning
**19,202s of CPU — 5.3 hours** on 11 MB of RAM, its parent long gone. It was
computing:

```
assert perf.fib(300) == 222232244629420445529739893461909967206666939096499764990979600
```

qwen3.5-9b never memoised `fib`, so its naive exponential recursion was never
going to finish. Its checker had timed out, scored it 0.0, and moved on **45
seconds in** — the process just never died with it.

### Why the timeout didn't kill it

`subprocess.run(timeout=)` reaps only the **direct** child, and on Windows a
venv's `python.exe` is a launcher shim. So the deadline killed the shim and left
the real interpreter running. `taskkill /T` walks the *live* parent→child
snapshot, which means it has to run **while the top process is still alive**;
once the parent exits, the orphans keep a stale PPID and `/T` can no longer find
them. This is the exact trap already documented for `claude -p`'s worker fork
(`adapters._terminate_tree`) — the fix had simply never been applied to the
grading side.

The real culprit was one layer up from the checkers: **`scoring.run_pytest_checker`**,
which every pytest and webapp task in the suite goes through. When *its* deadline
fired it orphaned the whole subtree beneath it — pytest itself, ag-006's timed
workloads, and Playwright's node+Chromium (the same leak that once left 11
Chromiums running). Fixing only the checkers was not enough: the outer kill
pre-empted the inner one, so the careful tree-kill never got to run.

### This corrupts scores, not just the fans

ag-006 and the webapp lane calibrate their budgets against the CPU **as it is
right now**. An orphan spinning a core is exactly the contention that once scored
a correct 0.3s submission 0.0. A leak here silently damages the tasks that run
*later*.

### The fix

- `util.terminate_tree` — hoisted out of `adapters.py` (the checker lane should
  not import the model adapters to get a kill), same behaviour, now shared.
- `util.run_capped` — `subprocess.run(timeout=)` with the tree reaped: Popen +
  communicate + `terminate_tree`, returning `timed_out` so a killed process is
  distinguishable from one that merely exited non-zero.
- Applied at every deadline that fires on a process which spawns others:
  `scoring.run_pytest_checker` (all pytest + webapp grading), `tools.run_script`
  (**model-authored** code — the likeliest thing here to loop forever),
  `lmstudio` load/unload (`lms` is node behind a shim), and defensively inside
  the `ag-002`/`ag-006` checkers, which are self-contained by design and cannot
  import the harness.
- `nvidia-smi` (`runner`, `telemetry`) deliberately left alone: a leaf binary
  that forks nothing.

### Tests

`tests/test_checker_tree_kill.py` — spawns a parent whose grandchild never
exits, and fails if the grandchild survives the deadline. Also asserts the
scoring lane still routes through `run_capped`, so this cannot silently regress.
122 passing.

## 0.6.6 — the coin's last 0.2 belongs to a human

**Patch bump — scoring model for `web-012-coin`.** No task prompt changed; no
archive. `harness rescore --tasks web-012-coin` applied.

The render lane keeps proving it can verify **mechanics** and cannot judge
**craft**: gpt-5.6-sol passed every mechanical check with **mirrored lettering**,
because relief, specular and rotation are all perfect when the words read
backwards. Four separate pixel heuristics have each been fooled by a different
model's decoration. So stop pretending the machine can award the whole thing.

**New split.** `meta.yaml` declares `automated_max: 0.8` (honoured generically by
`scoring.run_pytest_checker`, so any task may cap what the machine alone can
give). A coin nobody has looked at now tops out at **0.8**, by design.

The last **0.2** is craft, granted on `/review`:

    score = (factors ticked / 15) x 0.8   +   animation/100   +   coin/100

Everything ticked at 10/10 is exactly 1.0 and nothing else reaches it. **Nobody
types a score** - it is computed from what the reviewer ticked and slid, so the
number always arrives with its reasons attached, and unticking one box (say
"lettering reads correctly") visibly moves it. Clear restores the machine's
verdict; its number is never destroyed, it moves to `machine_score`.

Rescored to the new ceiling: luna / terra / grok **1.0 -> 0.8**, deepseek and sol
0.923 -> 0.739, hy3 -> 0.677, laguna -> 0.185. The four dead renders stay 0.0.
Rule #5 rebased and re-verified: reference **0.800** (machine max), empty 0.000,
flat disc 0.061.

**This is a deliberate trade.** The coin's headline number is now partly
subjective, which the rest of the suite refuses to be. That is the honest answer
for a task whose whole point is how something *looks*: the machine certifies it
is a real metallic turning struck coin, and a person says whether it is any good.
Every other task stays fully reproducible.

## 0.6.5 — attribution stops blaming us for traps; the coin stops failing good work

**Patch bump — scoring/classification fixes within v0.6.** No task content
changed; no archive. `harness rescore --tasks web-012-coin` applied.

### Falling for a trap was being credited as OUR bug

`rs-010-ants-rod` fired as `suspect-answer-key [harness]` because two strong
models both answered **'40'** — the *registered trap*. That verdict is attributed
to us, so it was **excluded from their attributed score**: claude-cli-opus-4-8
read raw 0.947 but **attributed 0.970** for falling into a trap the task exists
to catch. Meanwhile **six other models answered it correctly**, which proves the
key was fine all along.

Two fixes: `classify()` now checks registered traps **before** the suspect-key
heuristic (a trap answer is the expected wrong answer — it can never be evidence
of a bad key), and `suspect_answers()` stands down entirely when **anybody
scored above zero** on a task. The heuristic still fires where it should: an
unsolved task where strong models converge on one answer.

### "code ran but failed the checker's tests" — for an empty workspace

Adapters raise `kind="rumination_spiral"` for thinking with no output; assess
only matched `"runaway"`, so it fell through to `checker-fail`. opus's coin —
**300s of thinking, nothing emitted, empty workspace** — was reported as code
that ran and failed. Both spellings are matched now.

### The coin was failing good coins, again

- **`about_section` grepped for the word "about".** gpt-5.6-terra headed its
  brand story *"Made for the terminally online"*, sol likewise — both wrote
  exactly what was asked and both failed a test that was really demanding our
  noun. It now checks for a real prose block, which is the honest machine-check.
- **The margin assertion is gone.** The prompt asks the coin not to touch the
  canvas edge and that does make measuring easier, but it is OUR convenience,
  not a property of a good coin: terra and deepseek drew large, plainly-turning
  coins that fill the frame and lost a point for it. If a coin were clipped
  beyond measuring, the aspect spread flattens and fails on its own.

Rescored: **terra 0.846 → 1.000**, sol 0.846 → 0.923, hy3 0.769 → 0.846.
Reference and traps unchanged (1.000 / 0.000 / 0.077 / 1.000).

### Known-bad: the render lane is not reproducible for WebGL submissions

deepseek-v4-pro's coin scored **0.846 during its run and 0.077 on rescore — same
file**. Its page's WebGL context comes back `isContextLost() == true`
(`CONTEXT_LOST_WEBGL`), though nothing in its source calls `loseContext` and the
headless WebGL probe is healthy (ANGLE/SwiftShader, reads pixels). Chromium is
dropping the context, and whether it survives decides the score. **deepseek's
0.077 should not be trusted; re-RUN that one task rather than rescore it** —
a rescore replays in a different environment than the run measured.

Four separate heuristics for "which pixels are the coin" have now each been
fooled by a different model's decoration (luna's glow, sol's in-canvas caption,
terra's full-bleed, deepseek's context loss). The lane measures a dead render
correctly; its verdicts on *live* renders need a contract the model can't
decorate around — a v0.7 prompt change (expose the coin's geometry, require
`preserveDrawingBuffer`), since changing the prompt now would invalidate 11
models.

## 0.6.4 — web-012-coin was failing good coins; rescored

**Patch bump — scoring fix within v0.6.** No task content changed; no archive.
`harness rescore --tasks web-012-coin` applied.

The render lane's first real result was a **false negative**, and a big one:
gpt-5.6-luna built a coin that turns, carries a raking specular and a reeded
edge — a genuine **1.0** — and the checker scored it **0.3077**.

Two calibration errors, both from tuning against a single reference:

- **Silhouette detection bounded the backdrop, not the coin.** Thresholding
  colour-distance from a corner pixel looks obvious and is wrong: luna painted a
  soft glow behind the hero, the mask swallowed it, and the "silhouette" became
  the glow — whose aspect never changes. A coin that visibly foreshortens
  measured a spread of **0.009** instead of **0.337**, so `test_rotates_in_3d`
  failed, `_alive()` gated everything, and 9 of 13 tests fell over. Now the box
  bounds **strong-gradient** pixels: a coin has hard edges, a glow by
  construction does not. Robust to whatever a model paints behind, and it asks
  nothing extra of the prompt.
- **The relief bar sat inside the legitimate range.** Measured: blank is
  **0.00** (the flat trap), struck spans **5.6** (a subtle emboss) to **24.4**
  (a hard-struck one). The 6.0 threshold — picked off our own aggressively
  embossed reference — failed a real coin for being tastefully understated.
  Now 2.5, which is what actually separates struck from blank.

Reference and all three traps are unchanged (1.000 / 0.000 / 0.077 / 1.000), so
the gate did not loosen — the flat disc is still caught at 1/13.

**The lesson, recorded:** a threshold calibrated against one reference asserts
that every model will build like ours does. Reference-verification proves a task
can be passed and can be failed; it cannot prove the bar is in the right place.
Only real models do that, so the first results on a new task get eyeballed, not
trusted.

glm-5.2's 0.0 stands: it emitted no `app.html` at all (rumination-spiral).

### Content hashes were hashing bytecode (no bump — nothing tested or scored changed)

Chasing "glm passed web-002-maze in v0.5, why does it fail now?" turned up a
second thing: **the task content hash was never stable.** `hash_dir` walked
`rglob("*")`, so `__pycache__/*.pyc` counted as task content — merely *running* a
checker (python compiles it) changed the task's recorded identity. **33 of v0.5's
39 tasks recorded two or three different hashes for content that never moved**,
which makes `/info`'s "every result records a hash of the task" useless for
spotting real drift: you cannot separate a genuine task edit from a bytecode
cache. Caches are now skipped, and the hash is stable across a compile.

Repaired the 19 polluted hashes recorded in the live v0.6 dataset (18 in
glm-5.2's run, 1 in luna's) to the true content hash. Twelve of those were also
64 chars instead of 16: `tools/rename_tasks_v07.py` recomputed with `hash_dir(t)`
and missed the `[:16]` the runner applies — fixed there too. `archive/` is left
exactly as recorded; it is closed history, not a live claim.

*(The maze itself was not a regression: glm-5.2 blew the 32,768 ceiling on its
FIRST attempt in v0.5 too and only passed because the retry landed in ~18k. This
time both attempts ruminated through. Same budget, same two attempts, different
luck — the model sits right on the ceiling for that task.)*

## 0.6.3 — a provider rate limit is not a model failure

**Patch bump — scoring fix within v0.6.** No task changed; no archive.

kimi-k3's first run scored a raw **0.25**. It had scored **1.0 on every task it
actually reached** — ag-001, ag-002, py-003, all perfect. The other seven were
HTTP 429s: OpenRouter routes Moonshot through a shared key pool (`is_byok:
false`), and a model that shipped days ago is contended. Every one of those was
recorded as `score: 0.0, "run failed (all attempts errored)"`.

That is the no-op-floors-at-zero rule inverted: a **capability failure written
against a model that never got a turn.** The attribution engine caught it
(`rate-limit [infra]`, attributed score 1.0, 6 of 8 excluded) — but raw score is
what the matrix, standings and leaderboard read, so the headline number lied.

**A 429 now takes the same path a Claude usage cap already took**: drop the task,
write **no** `score.json`, let a re-run fill it in (aggregation is
latest-per-model·task). Three fixes:

- **`rate_limit` is its own error kind**, distinct from a 5xx blip, carrying the
  provider's `Retry-After` (header in seconds or HTTP-date, or a reset epoch
  parsed out of the 429 body).
- **The backoff was a joke.** `min(2 ** n, 15)` on the *retry counter* meant 2s,
  then 4s, then give up — ag-005 burned its entire budget in **16 seconds**
  against an upstream that said "retry shortly". Now it honours `Retry-After`,
  falling back to `10 * 2^(n-1)` capped at 60s.
- **A throttled provider stops the model, not the run.** After
  `RATE_LIMIT_STREAK` (3) consecutive drops, the model's remaining tasks are
  skipped and `run.json` is annotated `stopped_reason: rate_limit` — grinding on
  just drops the rest one at a time over hours, which is exactly what happened.

Nothing is scored as failure, so a re-run after adding your own provider key
fills only the gaps.

`tests/test_rate_limit.py` (9 tests) covers classification, `Retry-After`
parsing, the unwind, and that a plain 5xx still fails normally. Two bugs the
tests caught pre-ship: `time` was never imported in `adapters.py` (the body-epoch
path would have `NameError`d on the very 429 it exists to read), and
`RATE_LIMIT_STREAK` was referenced but never defined — it would have blown up on
the third consecutive 429.

Removed the killed kimi-k3 run: 7 of its 10 results were these fabricated zeros,
all 10 had 429 backoff inside `wall_ms` (so the timing was polluted too), and its
missing `finished` stamp was blocking every new run via `active_run()`.

## 0.6.2 — the render lane: a model's pixels get graded, not its shader source

**Patch bump. This is still v0.6** — 42 tasks, one added before the dataset had
ever been measured.

*This shipped as 0.7.0 first, and that was wrong.* Rule #4 bumps minor when the
test set changes, and web-coin took it 41 → 42, so the letter of the rule said
0.7.0. But the rule exists to stop results from two different task sets being
mixed — it protects **existing data**, and v0.6 had **zero runs**. Nothing had
ever been measured under the 41-task definition, so adding a task before any
baseline changed a dataset nobody could compare against. What the bump *did*
produce was a permanent hole: `archive/` holds v0.2, v0.3, v0.4, v0.5 and then
v0.6 would never exist at all, with the dataset everyone calls v0.6 filed under
0.7. Corrected to 0.6.2 (`tools/rename_tasks_v07.py`, which also restamps any
run manifest carrying 0.7.0). Lineage stays contiguous: **v0.5 → v0.6**.

### Task ids renamed onto the suite convention

The 11 v0.6 additions and web-coin ignored the `<prefix>-NNN-<name>` convention
every other task follows. Renamed, with the recorded results migrated in place
(the id is the aggregation key, so a naive rename would have orphaned them):

`ag-008-collections-fix` · `ctx-010-decoy-recall-32k` · `ctx-011-multihop-deep-32k`
· `ctx-012-aggregate-reversals-32k` · `rs-011-gear-axle-train` ·
`rs-012-permutation-track` · `web-007-life` · `web-008-snake` · `web-009-physics`
· `web-010-2048` · `web-011-sort` · `web-012-coin`

Retired numbers are not reused — the suite already skips ctx-001/002,
rs-001..005/007, py-001/002.

### New task — `web-012-coin` (one-shot-apps)

A one-shot WastedToken Mint site whose hero is a procedurally rendered challenge
coin: 3D turn, two struck faces, a reeded edge, and a metallic specular that has
to actually rake across the surface. Closes a real gap — all 11 existing
one-shot-apps are logic/state simulations (life, snake, physics, 2048, sort,
maze, sand, kanban, spreadsheet, expense, desktop). **Not one tested procedural
rendering, materials, or animation.** It also separates models that all "pass":
a gorgeous coin and a flat grey disc can otherwise score identically.

**Graded from pixels, never from source.** The checker pauses the model's loop,
steps a required `window.demo.setTime(t)` across it, screenshots the hero canvas
and measures the silhouette, the faces, the highlight and the rim. Plausible
shader code that renders a dead disc scores zero on every render test.

**The coin's liveness gates the whole task.** A first cut scored a flat grey
disc wrapped in a perfect site at **0.625** — the easy DOM scaffolding (four
tiles, a badge, an About paragraph) carried 10 of 16 equally-weighted points,
which inverts a task whose entire point is the render. So `_alive()` (the coin
turns in 3D *and* carries a metallic sheen — the doc's two most model-separating
criteria) now guards the gates and the site tests, the same way the agentic tasks
use `_guards_intact()`. A dead hero means the deliverable does not exist and
nothing else pays out.

Reference-verified (`python tasks-refs/web-012-coin/verify.py`):

| submission | score | |
|---|---|---|
| reference | **1.000** | 13/13 |
| empty | **0.000** | 0/13 — a no-op earns nothing |
| flat disc, perfect site | **0.077** | 1/13 — keeps only `test_demo_api`, which it genuinely satisfies |

**Honest limits, recorded so nobody re-litigates them:**

- *Whether the two faces show different motifs is not decidable from pixels.* A
  coin turned 180° transforms its motif as much as a different motif would —
  measured, a same-motif control differed from its own front by 17.2 mean luma
  vs the two-real-faces reference's 15.0. No threshold survives that. So
  `test_both_faces_are_struck` verifies each face carries real relief (high-pass
  energy of the face *interior*, so a plain disc can't score off its own
  outline), and claims nothing more.
- *Framerate is not scored.* Headless Chromium renders through SwiftShader
  (software), so a 60fps assertion would measure the rasteriser, not the model.
- WebGL/Three.js is fine: SwiftShader renders it, and being software it is
  deterministic — the same pixels every replay, which is what makes both this
  checker and archival video replay reproducible.

Two traps and a control ship in `tasks-refs/web-012-coin/traps/` so the verification
is reproducible, not a claim.

### Harness

- `pillow` added to requirements — the render lane decodes captured frames.
- Chromium in `.pw-browsers` is **149.0.7827.55**; renderer ANGLE/SwiftShader.
  Worth pinning: a stored `app.html` replayed on a future build could render
  differently.
- **Task titles are coerced to `str` at load.** `web-010-2048`'s meta said
  `title: 2048`, which YAML types as an int, and `html.escape()` on it threw —
  so the first report of any run containing that task died. Latent since the v0.6
  build: task report pages are only rendered for tasks *with results*, and
  `runs/` was empty until the first baseline. Fixed in the loader rather than by
  quoting the yaml, because a task's meta is content-hashed and editing it would
  invalidate results already recorded against it.

## 0.6.1 — the report stops looking like every other dashboard

**Patch bump — presentation only.** The task set and the scoring are untouched,
so 0.6.0 and 0.6.1 results aggregate into the same v0.6 dataset and nothing is
archived. Re-render with `harness report`; the operator panels need a server
restart + a tab reload to pick up the CSS.

### Overview rebuilt around the model·task matrix

The overview opened with the same vocabulary every LLM site ships: rounded stat
tiles, a ranked list, a stock scatter. It now opens with the object the data
actually *is* — the model×task grid. Cell fill ramps with the score; cell
**colour is the failure type**, read from the same `assess.classify` the model
pages use, so the two views can't disagree (amber = fell-for-trap, orange =
retrieval-miss, red = gave-up/DNF, hollow = excluded or not-run). The ranked rail
on the left is visibly just a *sorting* of the grid (rank · model · mean ·
gap-to-leader), and the footer row is the fleet average per task, so the hardest
columns read as dark gaps. Almost every leaderboard throws this matrix away; ours
is the honest shape of "latest result per model·task". Empty `runs/` degrades to
a "no runs yet" masthead with the grid hidden.

### One identity across every page

Rather than skin pages one at a time, the shared layer moved:

- Tokens promoted into `BASE_CSS` (`--hair`, `--rule`, `--mono`, `--miss`,
  `--cell-rgb`) so every page speaks one vocabulary.
- Hero stat tiles → an **editorial stat-line** (flex, hairline dividers, under a
  2px rule). Model / task / run pages followed with no markup change.
- Tables: mono uppercase headers on a `--rule` underline, `--hair` row rules,
  tabular figures; `.card` lightened to a hairline 6px.
- Section `h2` moved off sans small-caps — the generic-dashboard tell — onto the
  mono micro-label texture.
- Leaderboard podium flattened: hairline card, medal as a left-edge stripe.
- Operator panels (`/run`, `/backend`, `/manage`, `/datasets`) get the same
  treatment injected once via `_OP_CHROME`, which wins on source order.

### Score cells adopt the matrix swatch

Both score renderers (`_score_cell` for category averages, `score_chip` for
per-result cells) now route through one `_heat_swatch`: the same score-ramped
square the hero uses, followed by the number. State never rides on colour alone —
the number is tinted good/warn/crit and pending renders hollow. The category
table, per-task tables, run score grid and model comparison all read like the
hero. Verified on the v0.5 archive: 175 / 44 / 70 / 40 cells converted, zero old
chips left, click-to-sort still reorders.

### Output hygiene

Generated HTML no longer ships CSS/JS comments. Every surface (reports, operator
control pages, `studio` chart segments) passes through `strip_output_comments`,
which removes `/* */` and whitespace-preceded `//` while preserving `<!-- -->`
(our only ones are the functional navlinks/NAV injection markers) and any `//`
that follows non-space, so URLs survive.

### Failure attribution

Registered the `rs-gear-axle-train` trap in `directives.yaml`: meshing the shared
shaft instead of copying its rpm yields **108** (correct is 72). That miss now
classifies as `fell-for-trap` rather than a generic `wrong-answer`. The rest of
the attribution engine needed nothing — it derives from task category/lane, so
retiring and adding tasks can't make it stale.

## 0.6.0 — v0.5 archived; suite overhauled for differentiation

**Minor bump — the test set changed, so this is a new dataset.** v0.5 (35 models
× 39 tasks, all complete, dataset verified clean: 0.15% non-model results, 0
suspect answers) is archived immutably under `archive/v0.5/` — view it with
`harness report --dataset 0.5`. See docs/V0.6-PLAN.md for the full rationale.

**Retired 9 saturated tasks** (dead or near-dead — ≥ 33/35 models aced them, so
they carried little signal): ctx-001, ctx-002, rs-001, rs-002, rs-003, rs-004,
rs-005, py-001, py-002.

**Added 11 reference-verified tasks** (each: a known-good solution scores 1.0, a
no-op/empty scores ~0, before it counts) aimed squarely at the v0.5 weaknesses:
- **long-context** (was 88% aced — windows ace plain recall): `ctx-decoy-recall`
  (two-constraint match under near-duplicate decoys + supersession),
  `ctx-multihop-deep` (4-hop chain trace), `ctx-aggregate-reversals` (settled-only
  balance under pending/reversed noise). All ~32k tokens, generated so the key is
  correct by construction.
- **reasoning** (was 87% — memorized puzzles): `rs-gear-axle-train` (shared-shaft
  trap), `rs-permutation-track` (track one ball through swaps/rotations). Novel
  generated instances, program-computed answers.
- **one-shot-apps** (the discriminator — expanded from 6 to **11**): `web-life`
  (Conway's; trap = simultaneous update), `web-snake` (growth + wall/self
  collision + reverse-prevention), `web-physics` (gravity + bounce, stays in
  bounds), `web-2048` (slide/merge, one merge per tile), `web-sort` (incremental
  sort via a step API, not `Array.sort`). Behavioral Playwright checkers, each
  with a reference app.html that passes it.
- **agentic** (hardening via a new task on the ag-007 pattern): `ag-collections-fix`
  — 3 planted bugs (order-losing dedup, swapped partition, off-by-one windows),
  each target test guards all load-bearing behaviors so a no-op scores 0.

Suite is now **41 tasks** (agentic 8, coding-python 6, long-context 10,
one-shot-apps 11, reasoning 6). Guarded `tools/flip_v06.py` performed the
retire/add swap (refuses while any live run exists); the extra webapp + agentic
tasks were added directly, pre-baseline. **Pending: re-baseline the 35 models on
v0.6** (model runs = the operator's). Still open for follow-up
(docs/V0.6-PLAN.md): more in-place agentic hardening, and repeat-consistency
(`--repeat` on the hard set to populate the σ column).

### Cleanup: remove the orphaned time-chart code

Rolled up here: deleted the now-unused `timeline_chart` + `_short_run_label`,
simplified the overview model loop to build just the legend, dropped the dead
`.tl` CSS. (Zero output change; the charts were removed in 0.5.21.)

## 0.5.26 — the rank lens now shows the metric it sorts on

Presentation only. **No test or scoring change**, nothing archived.

The rank lenses (0.5.22) re-sorted the standings and renumbered `#`, but the
metric driving the order was **invisible** — only Pure (Score) and Value
(Score/$) lined up with a column; Speed, Efficiency, Hard and First-try sorted on
numbers shown nowhere, so the reorder looked arbitrary. Added a dynamic
**"Ranked by" column** (tinted, right after the model name) whose header and
values follow the active lens:

| Lens | Column header | Shows |
|---|---|---|
| Pure | Score | `0.997` |
| Value | Score / $ | `8,792.2` |
| Speed | Score / min | `5.57` |
| Efficiency | Efficiency | `frontier` / `dominated` |
| Hard tasks | Hard score | `1.000` (grok/glm on the discriminators) |
| First-try | First-try | `97%` |

The values are derived from the same `data-*` numbers the sort already used, so
there's one source of truth and no extra per-row data. The order now visibly
descends the tinted column. Verified all six lenses relabel + refill correctly,
`#` renumbers, no overflow.

## 0.5.25 — every score is 3 decimals, uniformly

Presentation only. **No test or scoring change**, nothing archived. Follows
0.5.24: rather than the 2/3-decimal hybrid (which left a ragged column and
disagreed with the standings' existing 3dp), **every score on the site now shows
3 decimals** — podium, standings (Score + Low), category chips, per-task score
grid, model/task/run tiles, family spans, bump-chart labels, scatter tooltips. A
true perfect reads `1.000`; a near-miss reads `0.997`; and two models clustered
at the saturated top (0.984 vs 0.976) stay distinguishable instead of both
collapsing to `0.98`. `_fmt_score` is now simply `{:.3f}`. Chart *axis* ticks
stay 2dp (they're scale labels, not scores). Verified no 2-decimal score display
remains.

## 0.5.24 — a 0.997 no longer reads as a perfect "1.00" + a "Low" column

Presentation only. **No test or scoring change** — the mean was always correct;
this stops the *display* from lying about it. Nothing archived.

A model with one 0.89 among 38 perfect tasks has a mean of **0.9972**, which a
two-decimal display rounded up to **"1.00"** — reading as a flawless sweep it
never earned. That rounded-up 1.00 is exactly the kind of number this project
exists to catch, and it was on the podium and the category chips.

- **Scores never round up to a fake perfect.** New `_fmt_score`: a genuine 1.0
  (every task perfect) shows `1.00`; anything below that which would round to
  1.00 shows **three decimals** (`0.997`) so it reads as the near-miss it is.
  Applied to the podium, the score chips, and per-task cells. (The standings
  Score column already showed three decimals, so it was already honest.)
- **New "Low" column** on the standings: each model's **worst single-task
  score**, with the task on hover — so a mean near 1.0 can't hide whether the
  one miss was a near-perfect 0.89 or a total 0.0. gpt-5.6-luna now reads
  score 0.997, **Low 0.89 (web-002-maze)**; gpt-5.6-sol reads 0.972, Low 0.00.
  Sortable, so you can find the models with a hidden zero.

### Speed & cost table: stop the unit columns wrapping

Energy ("222.83 Wh"), Peak VRAM ("26,352 MB"), Avg power ("304 W") and Cold
start cells could break between the number and its unit on a narrow column.
Added `nowrap` to those four (Tokens/Cost/Power-cost already had it).

## 0.5.23 — Tasks table: replace the saturated "Best" column with Aced / Spread

Presentation only. **No test or scoring change**, nothing archived.

The overview Tasks table's **Best** column listed every model tied at the top
score — a wall of names, since so many models ace so many tasks, and it said
nothing. Replaced it with two sortable numbers that instead *measure* that
saturation:

- **Aced** — models that scored a perfect 1.0, out of tested (e.g. `34/34`).
- **Spread** — `max − min` across models (`0.00` = everyone landed the same).

The table is now **sortable**, so it doubles as task triage: sort Aced ascending
and the real discriminators surface (`web-003-sand` 6/34, `web-002-maze` 7/34);
sort descending / spread 0.00 and the fully-saturated retire-or-harden
candidates surface (`ctx-002-recall-8k` 34/34, `rs-001`/`rs-002` 33/33). Verified
the values and the in-browser sort; no overflow.

## 0.5.22 — leaderboard rank lenses (Pure / Value / Speed / Efficiency / Hard / First-try)

Presentation only. **No test or scoring change**, nothing archived.

The standings table ranked on raw score alone, which saturates at the top. Added
a **"Rank by" lens** control that restacks the table AND renumbers the `#`
column, on metrics already computed:

- **Pure** — raw suite score (default, unchanged).
- **Value** — score per dollar (a local model's dollar is measured GPU
  electricity, so filter to one class to compare like-for-like).
- **Speed** — score per minute (quality per wall-clock time to reach it, not raw
  tok/s — that stays a sortable column).
- **Efficiency** — Pareto frontier first: a model not beaten on score AND cost
  AND tok/s leads; dominated ones sink. The leaderboard twin of the new scatters.
- **Hard tasks** — score on the discriminating subset (reuses the Discriminate
  page's computation), cutting through the ~0.99 top-end pile-up.
- **First-try** — share of tasks nailed 1.0 with zero retries.

The lens composes with the existing Local/Remote filter (e.g. Value+Remote ranks
API models by score-per-$), a caption explains the active lens, and blank metrics
sort last. Verified all six restack + renumber correctly and compose with the
filter. Numeric `first_try_val` / `score_per_min_val` / `score_per_dollar_val`
added to the summary for the sort keys.

## 0.5.21 — overview: kill the dead time charts, add value (cost/speed) frontiers

Presentation only. **No test or scoring change**, nothing archived.

The two "over time" charts were dead: with **one run per model** (32 of 33) they
were scattered dots, not a trend, and "hover to trace" traced nothing. Removed
both (the cross-version bump chart is the real longitudinal view). In their slot,
**value scatters** that answer "is a model worth its cost/speed":

- **Score vs cost** (API dollars to run the full suite; API/CLI only — a local
  model's dollar is just electricity, a different scale) and **score vs speed**
  (tok/s, with an All / Local / Remote toggle).
- Each draws the **Pareto frontier** and **dims dominated models** — one that's
  beaten on score *and* cost/speed by another. This surfaces what raw-score
  ranking hides: e.g. `claude-cli-opus-4-8` (0.969, $45) is dominated by
  `gpt-5.6-luna` (0.997, $0.79) — higher score, ~57x cheaper — yet raw score
  parks them a few ranks apart. The saturated top (best few within ~2-3%) is
  separated by cost and speed, not quality, and now the page shows that.
- Reuses the family page's aggregating-hover scatter; that hover JS is now **one
  shared handler** (`_SCATTER_HOVER_JS`) driving every `.szchart` on both pages,
  and the tooltip/legend CSS moved into `BASE_CSS` — no more per-page copies.

Verified: Pareto/dominated logic correct, cohort toggle filters, aggregating
tooltip fires on every scatter, family page still works, no mobile overflow.

## 0.5.20 — model page: the "why" sits next to the attribution

Presentation only. **No test or scoring change**, nothing archived.

On the model page's **Failure & retry assessment** table the "What happened"
explanation was the last column — after Attribution, Score and Retries — so on a
normal-width window the table's total width pushed it past the right edge into
the card's horizontal scroll, and you saw the attribution badge with **no
reason next to it**. Moved the detail to sit **immediately after Attribution**
(`Task · Category · Attribution · Why — what happened · Score · Retries`), so the
reason is adjacent and stays visible down to a ~900 px window (verified at 1280 /
1100 / 900). The far-right columns are now the short numeric ones, which is what
should clip if anything does.

## 0.5.19 — model page inline Why + operator chrome + serve --port default

Presentation + server. **No test or scoring change** — the Why column is derived
from existing results, the rest is server/CLI; nothing archived.

### Model page: inline Why (attribution) on the per-task table

The model page already had a "Failure & retry assessment" section with
attribution, but the main **per-task table** — where you scan each task's score —
had no Why column, unlike the task and run pages. So a failed row (e.g.
`web-002-maze 0.00`) didn't explain itself; you had to cross-reference the
separate section. Added a **Why** column driven by the same `diagnose` /
`why_cell` helper the task and run pages use (attribution badge + category, full
detail on hover), so the wording can't diverge. Verified on the latest run
(ornith-1.0-9b): all 13 non-passing rows now show their attribution inline
(rumination-spiral, retrieval-miss, partial, …).

### Operator pages: one canonical chrome (nav no longer wraps)

Server/UI only — **no bump**. The five operator control pages (Run, Watch,
Backend, Manage, Organize) each carried their own hand-maintained CSS block, and
those had **drifted**: body `max-width` was 980 / 1100 / 1200 across pages, `h1`
was 21 px on four and 22 px on Watch, and Watch's topbar used a different
alignment. On pages with a long sub-title (Watch), the `space-between` topbar
starved the nav of width and its links **wrapped to two lines**.

Fixed at the root, not per page: `_nav_page` — the single function every control
page passes through — now injects **one canonical chrome stylesheet last** (after
each page's own `<style>`, so it wins). It's the operator equivalent of
`report.BASE_CSS`: unified width, `h1`, and a nav that's a right-aligned flex row
which drops to its own full-width line *as a unit* when the title is wide (never
mid-nav wrap). Verified on all five pages at 1280 / 768 / 375 px: identical
chrome, single-line nav on desktop, **zero horizontal overflow at every width**
(also caught and fixed the Run page's flex `<h2>` toolbar overflowing on mobile).
Change the operator chrome once, here, and every panel follows.

### serve: `--port` remembers itself (`--save`)

Server/CLI only — **no bump** (no test, scoring, or report change). `harness
serve` / `review` already accepted `--port`; now `--port N --save` persists N as
the default so plain `harness serve` reuses it. Resolution: an explicit `--port`
wins for that run (one-off unless `--save`d); otherwise the saved default, else
the built-in 8765. The saved value lives in `settings.local.json` — gitignored,
per-machine, never in the public export. Documented in the README.

Made it discoverable from `harness --help` too: the `serve` line now flags
`--port / --save`, the typical-loop epilog shows the save form, and a new line
points to `harness <command> --help` for each subcommand's own flags (argparse
lists a subcommand's options only under that subcommand). Also dropped the
non-ASCII chars (em-dash, `×`) from CLI help and run output — they rendered as
`�` on Windows/cp1252 consoles.

## 0.5.18 — Capability-vs-VRAM chart: frontier legend + aggregated hover

Presentation only. **No test or scoring change**, nothing archived.

Two fixes to the Families page scatter, both from a confused reading of the
chart:

- **The dashed line now has a legend.** It's the **Pareto frontier** (best score
  reachable at each VRAM budget) — it only *looked* like a "Gemma line" because
  the Gemma models happen to sit on the frontier. There was prose about it below
  the chart but no visible key, so it read as an unexplained line tied to one
  family. Added an on-chart legend above the plot: a dot swatch ("a local
  model") and a dashed swatch ("Pareto frontier — best score per VRAM").
- **Hover now lists every dot under the cursor.** Overlapping dots (e.g.
  gemma-4-31b and ornith-1.0-35b sit ~17 px apart) previously hid each other —
  an SVG `<title>` only shows the topmost element's. Replaced the per-dot
  `<title>` with a proximity handler: on mousemove it maps the cursor to chart
  space and lists **all** dots within 16 px, nearest first, in one tooltip.
  Verified: isolated dot → 1 line, the overlapping pair → both, hides on leave,
  no console errors.

## 0.5.17 — Families page follows Organize (No-family models excluded)

Presentation only. **No test or scoring change**, nothing archived.

The Families page now mirrors the **Organize** page: a model appears only if it
belongs to a family. Previously a model set to **No-family** (`family: none`,
which resolves to an empty family name) fell through a `... or model_name`
fallback and showed up as its own **singleton family** — so the No-family
models (agents-a1, north-mini-code, hy3-free, laguna-xs-2.1, minicpm5-1b,
nemotron) littered the page as one-member lineages. `family_stats` now skips any
model whose resolved family is empty, so it's dropped from the champions table,
the within-family cards, and the Capability-vs-VRAM scatter at once. Assign a
family on Organize and it reappears; move it to No-family and it's gone. Intro
copy updated to say so. (Models with an *unset* family still infer from the name
as before — only the explicit No-family sentinel is excluded.)

## 0.5.16 — live operator nav on every page + mobile/tablet responsive

Presentation + server only. **No test or scoring change**, nothing archived.

**Operator nav no longer drifts.** Control pages (`/run`, `/backend`…) inject
their menu live per request; report pages (Overview, Discriminate, Family,
model/task/run) were served as static files carrying whatever nav was *baked
in*, so the two could diverge — Overview could show a stale/short menu while Run
showed the full one. Now the operator server **re-injects the live nav** into
report pages too (marker-wrapped `<!--navlinks-->…`, prefix computed from the
page's depth), so every operator page reaches every destination and the menus
are always identical. Static files keep a self-contained baked nav for
public / GitHub-Pages hosting (archived-dataset pages are left as baked — their
nav is intentionally scoped to their own directory).

**Mobile / tablet / iPad.** Verified empirically (real computed layout at 360 /
375 / 768 px, both themes) that pages no longer overflow sideways:
- **Every table becomes its own horizontal scroller** on ≤760 px
  (`display:block; overflow-x:auto` — the grid stays intact via anonymous table
  boxes), so even a table not wrapped in a `.card` can't blow out the page. This
  fixed the Family "within each family" tables and the Info glossary tables
  (was 305 px / 89 px of overflow at 375 px → 0).
- **The header stacks and the nav wraps** on narrow screens — the nav was a flex
  item sizing to its one-line max-content (≈413 px), so its links never wrapped;
  now the topbar goes vertical and the nav is a wrapping flex row.
- Tighter phone gutters (30 px → 15 px). Same responsive rules injected into the
  operator control pages via `_nav_page`, so panels behave identically.

**Cross-browser.** Audited the CSS for fragile modern features — none found
(no `:has()`, `color-mix`, `clamp`, `@container`…). Only broadly-supported
primitives (custom properties, flexbox/grid, `prefers-color-scheme`, SVG
`viewBox`, flex `gap`), so current and reasonably-old Chrome / Firefox / Safari /
Edge, plus iOS and Android, all render correctly in both light and dark.

## 0.5.15 — site-wide table centring (every page, operator + public)

Patch bump. **No test or scoring-methodology change** — presentation only, the
"0.5" measurement is unchanged and nothing is archived. 0.5.14 centred the
family/champions tables; this finishes the job everywhere, driven by an
automated per-column audit (compare each header's computed `text-align` to its
first data cell across every table, on every rendered page, in an iframe with
real CSS applied — not a source grep).

- **The root-cause CSS bug.** The base rule left-aligned `td.nowrap`, which
  *came after* `td.num` in the stylesheet — so any numeric cell that was also
  nowrap (`class="num nowrap"`: the Tokens / Cost / Power-cost columns, per-task
  Score chips, the discriminating-tasks leaderboard) lost its centring to the
  later, equally-specific `.nowrap` rule. Name cells are left by default anyway,
  so `td.nowrap` was both redundant and harmful; dropped it. Now `.num` wins for
  every numeric cell regardless of nowrap.
- **Remaining ragged columns fixed** found by the audit: the standings VRAM/fit
  cell (no `.num`), the model page's per-task Score chip, the task page's
  per-model Score chip, and the redundant-task-cluster `r` header (a bare `<th>`
  centring `1.000` cells beneath a left header). All now align header-to-cell.
- **Verified on every page type** — overview, discriminate, family, info, model,
  task, run — with **zero** header/cell mismatches, and re-verified on the
  **public export** (same templates, read-only nav, GitHub-Pages-relative links).
  Operator control panels (Run / Backend / Manage / Organize) are uniformly
  left-aligned status tables by construction — no numeric columns to misalign.

## 0.5.14 — model details, family/VRAM polish, public-export correctness

Patch bump tagging the batch below. **No test or scoring-methodology change** —
the "0.5" measurement is unchanged and nothing is archived. Highlights: per-model
**details card** (quant / context / VRAM / links); real **VRAM-to-run**
(weights + KV cache) on the family chart, family table, model page and standings;
**family colour** manager + slighter member shades; one **unified header** on
every page (report AND operator); the **public export** now regenerates pages
with the read-only menu (no dead control links); and `harness --help` / README
polish for the public release.

### model details card + HF/OpenRouter links + harness --help + README

- **Model details on the model page.** A "what we tested" card: model id, quant,
  max context, architecture, publisher, weights + VRAM-to-run, the generation
  budget (max tokens · temperature) it ran under, list price / gateway host for
  hosted models — plus **reference links** to Hugging Face (local weights) and
  OpenRouter / Anthropic (hosted), direct when the id is a clean repo path, a
  search otherwise so a link is never dead.
- **`harness --help`** now has a real description, a typical-loop epilog, and a
  note that operator commands appear only with the private layer — and it's
  automatically public-vs-operator aware (the public build omits them).
- **README**: a "Viewing & sharing the results" section (run the read-only
  viewer, or host `reports/` as static files on any web server / GitHub Pages)
  and a "Public vs operator" section (the public export is the full runnable
  harness incl. `harness.ps1`; the control panel stays private).

### family page polish + real VRAM (weights + KV cache) on the charts

Fixes and an upgrade on the public Families page:

- **Black axis text fixed.** `--ink-dim` was never defined, so SVG
  `fill:var(--ink-dim)` fell back to black. Defined it (dimmed ink) in the base
  CSS — fixes the chart axis label and every `.note` that used it.
- **Hover tooltips on the scatter.** Each dot now has a large transparent
  hit-target with a `<title>`, so mousing over reliably shows the model name and
  its VRAM/score breakdown (the tiny r=6 dot was hard to hit).
- **Centred data columns.** The family + champions tables had numbers
  right-aligned under left-aligned headers (ragged). Data columns (members,
  score, VRAM, tok/s, best) are now centred; names stay left.
- **Real VRAM, not just weights.** The "Capability vs VRAM" x-axis and the
  per-model **VRAM @32k** column now show the VRAM to actually RUN a model =
  weights (from the quant) **+ KV cache** at 32k context (`gguf.footprint`),
  with the weights/KV/quant breakdown on hover. That's the "what card do I
  need" number. (The standings GPU-fit gate already computes this live.)

### public export: regenerate pages with the public nav

The export was *copying* the operator-generated `reports/`, so the shipped pages
carried the operator nav — dead control links (`/run`, `/watch`, …) that 404 on
static hosting. `tools/export_public.py` now **regenerates** the whole site into
the export with `public_nav=True` (live dataset + every archived dataset via
`render_dataset(..., public_nav=True)`), so exported pages show only the
read-only menu (Overview · Families · Discriminate · Info). The one body
reference to the Run page in the overview foot is dropped in public builds too.
Verified: zero control links across overview / family / discriminate / info /
task / model / archived-dataset pages; the operator site keeps the full menu.

### family colours: tighter, slighter member shades

Members of a family now vary only *slightly* in lightness around the family
colour (a capped span centred on it) instead of spanning dark→pale — so a
2-model family like GPT reads as two close reds, not dark-red vs pink, and a
5-model family stays clearly one colour. A lone member is the exact family
colour.

## 0.5.13 — reporting & analysis overhaul (families, diagnosis, nav, palette)

Patch bump tagging the batch below. **No test or scoring-methodology change to
the live suite** — the "0.5" measurement is unchanged and nothing is archived.
What it packages (detail in the `###` sections): the model **families** page +
the operator **family manager** (kanban) + **family-hued palette**; the
**`/discriminate`** page and the "who's actually best" hard-subset board;
**local/remote + GPU-fit** drill-down; the task-page **Why** column with the
`assess` taxonomy fixes (0 unknown-errors); **runaway-generation** handling and
**reasoning-token** capture; one **shared nav** with a public-only menu; the
tier-aware **Tries / turns** label; and the **fastest/fewest-tokens** tiles now
counting only passes.

### family manager — a kanban to organise models + colours (operator)

New operator page **`/families-edit`** (nav: *Organize*) — a drag-and-drop board
to curate model families and their chart colours:

- Columns are families (auto-seeded from the inferred families) plus a **No
  family** column. Drag a model card between columns; **+ New family** adds a
  column; deleting a family drops its models into No family.
- Each family has a colour swatch — its colour governs all members (shades per
  member on the charts). A **No-family** model takes its own colour, or an auto
  hue from the palette (one not used by a family) if none is set.
- **Save** writes each model's `family:` / `color:` into its yaml and the family
  colours into `families.yaml`, then re-renders — presentation only, never
  touches a score or an in-flight run.

Plumbing: `registry` gains `load_families` / `save_families` /
`set_model_family` / `set_model_color` and a `family: none` sentinel for
explicit No-family; `_model_colors` now takes manual family colours (hex →
HSL, with member shades and a lone member = the exact colour) and falls back to
golden-angle auto-hues that steer clear of the manual ones. `families.yaml` is
on the public export allowlist so the shipped site shows the same colours.

### one shared nav on every page + public menu + family-hued colours

Three related fixes.

- **Consistent navigation.** Every page hardcoded its own nav subset, so the
  task/model/run pages showed only "Overview · Run · Info" while the overview
  had the full menu. There is now ONE nav (`report._nav`) rendered on every page
  — Overview · Families · Discriminate · Run · Watch · Backend · Manage · Info.
- **Public menu differs by build.** The read-only public build
  (`generate_all(public_nav=True)`, used by `viewer.serve`) drops the
  operator-only control links, leaving Overview · Families · Discriminate · Info.
  So a GitHub visitor gets a clean menu with no dead control pages; the operator
  server keeps the full set. (Static links are relative so they work on GitHub
  Pages / file://; control links are absolute server routes.)
- **Family-hued auto palette.** When a model has no manual `color:`, it is now
  coloured BY FAMILY — each lineage gets its own hue (golden-angle spread) and
  its members distinguishable shades, so "all the Gemmas" read as one colour
  group across every chart. A yaml colour override still wins. (Colours are
  HSL at mid-lightness; a manual override is still the way to pin an exact hue.)

### task-page "fastest / fewest tokens" now count only passes

The task page's **fastest** and **fewest tokens out** tiles were min'd over
EVERY model, so a model that errored in 4s or emitted 12 junk tokens took the
crown (e.g. ctx-009: "fastest" was qwen3-32b at 4.5s scoring 0.0; "fewest
tokens" was gemma-3-4b at 12 tokens scoring 0.0). They now consider only results
that PASSED (score >= the 0.8 site pass threshold), and are relabelled
**fastest (passed)** / **fewest tokens (passed)**. ctx-009 now reads minimax-m3
4.6s and sonnet-5 41 tokens, both 1.0. Checked the rest of the site: this
min-over-failures pattern existed nowhere else (the tps chart axis-max is just
scaling; the fit "value pick" already filters by threshold). Presentation only.

### deciphered failure reason on the task page + taxonomy fixes

**Task page gains a "Why" column** — for every non-passing model, the deciphered
reason (`assess.classify`): an attribution badge (model / harness / infra /
known-limit) + the category (rumination-spiral, fell-for-trap, retrieval-miss,
checker-fail, context-overflow, …) with the full hand-diagnosis on hover, and in
the "what each model produced" detail. Same taxonomy the model page already
uses, now shared via `report.diagnose` / `report.why_cell` so wording never
diverges. This complements the symptom badge (⟳ runaway / ⧖ timeout) with the
precise cause.

**Taxonomy fixes** (`assess.classify`) so nothing lands in the catch-all — the
suite had 13 `unknown-error` results, now **0**:
- **context-overflow** now matches the many ways providers word it ("context
  size", "exceeds the available/maximum context", …), not just "window/length".
  The 128k-task failures on small-window models are now correctly known-limit.
- **runaway** (our loop-guard / ceiling-hit-with-no-answer signal) is decoded
  explicitly as a model rumination-spiral, even when the run's summary was generic.
- an all-attempts **format** failure that errored out with a generic summary is
  recovered as `format-miss` (model) — but a ceiling-hit (`stop==length`) stays
  a rumination-spiral, not a format slip.

Side effect (a correctness gain): those 13 were formerly attributed to `infra`
and **excluded** from the attributed score, quietly inflating the affected
models. They now count (known-limit and model failures are real signal), so a
few attributed scores drop slightly to the honest value. Presentation/analysis
only — raw scores, the leaderboard, and the dataset are unchanged.

Also: the **model names on the task page are now links** to each model's page
(both the comparison table and the full-history table), matching every other
table on the site.

### model page: tier-aware "Tries / turns" label (presentation)

The model page's per-task **Tries** column read as a contradiction: an agentic
task could show "5 tries" next to "0 retries". The number was right — for a
tier-2 agentic task it's the count of **turns in the tool-use loop** (each turn
is a request, not a re-try) — but "Tries" made it look like failed attempts.
Now the column (`_effort_label`, renamed **Tries / turns**) is tier-aware: an
agentic task shows `5 turns`; a single-shot task shows `1` or `1 + 2 retries`.
Header tooltip and the page foot spell out the distinction; sorting still uses
the numeric value.

### capture reasoning-token counts (run-engine)

Records how many tokens a model spent in its think channel, so a runaway zero
can be read: a **high** reasoning count with empty content = the model ruminated
its whole budget away without concluding; a **low/zero** count with a full
`tokens_out` = it emitted empty/garbage content directly. This is the laguna-xs
question (small hosted model looping on the parsing tasks) made answerable.

`ChatResult` gains `reasoning_tokens`, taken from the provider's usage
(`completion_tokens_details.reasoning_tokens` or `reasoning_tokens`) and, when
the provider streams a think channel but doesn't count it, estimated from the
streamed chars (~4/token). Summed into `metrics.json`, kept per-attempt, and
logged on each transcript `response` event; the task pages show "· N think"
beside tok-out when present. Applies to future runs (a run already in flight
predates it — re-run a model to capture it, latest-per-task supersedes). Tests
in `tests/test_runaway.py`.

### model families page + score-vs-VRAM Pareto (presentation)

New **`/family` page** (nav link next to Overview) grouping models by lineage,
so a family's size↔capability ladder is legible and a small local model can be
read against its larger hosted sibling:

- **Within each family** — members sorted by score with a bar, where they run
  (local ⚡ / hosted), weight size (GB, from the GGUF), and tok/s. A
  "local + hosted" tag flags families you can compare across that line (e.g. GPT:
  `gpt-oss-20b` vs `gpt-5.6-terra`). The Gemma ladder immediately shows the
  quant-quality gap — the Q4_0 QAT build sits ~0.46 below the standard build at
  the *same* 17 GB.
- **Best of each family** — a champions table ranking lineages by their
  strongest member.
- **Slice 4 — Capability vs VRAM** — a scatter of local models (score vs weight
  GB) with the **Pareto frontier** drawn: the best score reachable at each VRAM
  budget. A dot below the line is beaten by something smaller.

Family is set by a yaml `family:` key, else inferred from the name
(`registry.infer_family`); an unrecognised model is its own family until a
`family:` is set. `/family` is served by both the operator server and the public
read-only viewer. Tests in `tests/test_discriminate.py`.

**`/discriminate` gains a "who's actually best" board** (the other half of Slice
4): models ranked on ONLY the genuinely-separating tasks (frontier-hard +
wide-spread discriminators — currently just 3: py-004, web-002, rs-010), with
each model's **move vs its global rank**. It reshuffles hard: qwen3-32b climbs
+15, qwen3.6-27b to #2, while fable-5 drops -11 and opus/sonnet-5 drop -7 —
they were riding the easy tasks. That it can only rank on 3 tasks is the honest,
vivid case for the v0.6 frontier-task work.

## 0.5.12 — run-engine, presentation & tooling roll-up

Patch bump tagging the batch below. **No test or scoring-methodology change to
the live suite** — the "0.5" measurement is unchanged and nothing is archived;
this version just marks a coherent release point. What it packages:

- **Run-engine:** the claude process-tree kill (fan bug), and runaway-generation
  handling (retry cap + mid-stream loop guard + `failure_mode` badges). Future
  runs are cheaper and their failures legible; past scores are untouched.
- **New views:** the `/discriminate` page, local/remote standings + task-fit
  drill-down, and the GPU-size fit gate; the bump chart now shows every model.
- **Archive honesty:** the v0.4 control-token re-score of north (a scoring-bug
  fix on frozen data, documented in `archive/v0.4/PROVENANCE.md`) + the pre-v0.5
  methodology caveat on archived pages.
- **Packaging:** public-release Phase 2 — the read-only `harness/viewer.py`.

Detail for each item is in the entries below.

### public release Phase 2: read-only viewer

`harness serve` now works in the public export without shipping the control
panel. New **`harness/viewer.py`** is a read-only results server: the static
site (overview, per-run/task/model pages, `/info`, `/discriminate`), the dataset
switcher (`/api/versions`), and read-only browsing of `runs/`. No control routes
and no POST — a publicly-deployed instance can't spend a subscription or mutate
data. Control-nav links (`/run`, `/watch`, `/backend`, `/manage`) resolve to a
short "operator-only" stub instead of a dead 404.

`serve` is defined once in the public `__main__`; when the private
`_control_cli` is present it **overrides the handler** with the full control
server (`review.serve`) and adds the `review` alias — so the operator's
`harness serve` is the control panel and the public one is the viewer, decided
purely by which files shipped. `viewer` is on the export allowlist and the
boundary test; it imports only `config`, `report`, `archive`. Verified: viewer
serves `/` and `/discriminate` (200), `/api/versions` (200), `/run` (stub),
`/api/models` (404), `POST /api/run` (405); export ships `viewer.py`, holds back
`review.py` + `_control_cli.py`, and passes the no-private-imports check.

### discrimination page + local/remote drill-down (presentation)

Making the numbers more useful, no dataset change.

- **New `/discriminate` page** (`report.build_discriminate_page`). A leaderboard
  says who won; this says *which tasks the answer depends on*. Per task: mean,
  spread (σ), %1.0 / %0, and the gap between the strongest and weakest cohort,
  with a verdict badge — dead / ceiling / floor-gate / discriminator /
  **frontier-hard** (even the best struggle). Headlines the frontier
  compression (top-8 within 0.04 → their order is mostly noise) and lists
  redundant task clusters (pairs that rank models identically, r > 0.985) as
  collapse candidates. Nav link on every page. All derived from live runs.
- **Standings table, filterable by where a model runs** (All / Local ⚡ /
  API-CLI). Local and API models are different constraint classes, so a combined
  mean is apples-to-oranges — the reader narrows to theirs. Includes a
  **score-per-dollar** value column (a local model's dollar is measured GPU
  electricity, marked ⚡).
- **Task-fit is cohort-aware** (All / Local only / API-CLI only). The picks are
  *recomputed* per cohort, not just hidden — so "best local model for reasoning"
  is a real answer, not the global winner with rows removed.

- **GPU-size fit gate on the Local standings.** Selecting **Local** reveals a
  "fits my GPU" control (VRAM size × context). Each local model's weights + KV
  footprint is read from its GGUF at report time (`gguf.footprint`, sharing the
  KV math with the fit advisor via a new `_kv_components`) and baked into the
  row, so the gate computes `weights + kv_fixed + kv_per_tok·ctx` client-side —
  showing the VRAM needed at your context and whether it fits, with an optional
  "hide models that don't fit". This is the honest basis (measured from the
  model file), unlike peak VRAM which is entangled with the run's loaded window.

Tests: `tests/test_discriminate.py`.

### runaway-generation handling (run-engine + presentation)

A bad quant (or a model ruminating forever) burns its full token ceiling and
emits no answer. The gemma-4-26b-a4b-QAT/Q4_0 run made this concrete: 20 of 39
tasks failed by generating 32,768 tokens of nothing — three times each, because
each no-answer attempt was retried like a formatting slip. Four fixes:

- **Retry cap on runaways.** `_chat_with_retries` now recognises a generation
  that hit the token ceiling (`stop_reason == "length"`) yet failed validation
  as a *runaway* and allows only ONE retry, not `task.max_retries`. Rare flukes
  still recover; the pathological case stops burning ~2/3 of the wall time for a
  guaranteed zero. A normal format miss (model stopped, formatted wrong) keeps
  the full retry budget.
- **Mid-stream loop guard.** The streaming adapter watches the combined
  content+reasoning stream and aborts when a short cycle repeats back-to-back
  (`adapters._LoopGuard`) — killing the loop before it reaches the ceiling.
  Tuned to fire only on strong evidence, so tables/boilerplate don't trip it.
- **`failure_mode` on every result** + a report badge (⟳ runaway / ⧖ timeout /
  ⇥ max-turns / ⚠ error) on the task pages, so a runaway reads differently from
  a wrong answer. Derived for older runs too; gated on a failing score so a
  truncated-but-graded answer is never mislabelled a runaway.
- **Fairness confirmed (with a test):** reasoning tokens are excluded from the
  graded answer — a model that spends its budget in the think channel yields an
  empty answer and scores 0 as "no answer", never has its reasoning graded.

Run-engine + presentation only; no dataset change. Tests: `tests/test_runaway.py`.

### v0.4 archive honesty pass (data correction + caveat)

Two things, both about being truthful across versions. No live-dataset change.

- **Corrected a scoring BUG frozen in the v0.4 archive.**
  `coherelabs.north-mini-code-1.0` had 13 answer-lane results scored `0.0` that
  are actually `1.0`: it emitted correct answers with a trailing control token
  (`<|END_OF_TURN_TOKEN|>`), and the v0.4-era `extract_answer` couldn't parse
  past it. v0.5.7 fixed the extractor (task-agnostic), so re-parsing the SAVED
  outputs is deterministic — the same operation `harness rescore` runs live.
  North's v0.4 suite mean rises **0.339 → 0.758** (rank ~22 → 20). It is the
  only model affected (sole control-token emitter; the correction tool aborts if
  any other model would change). This is a bug fix, not a rewrite of history —
  the task definitions were untouched. Tool: `tools/correct_v04_north.py`
  (dry-run by default). Documented in `archive/v0.4/PROVENANCE.md`.
- **Added a methodology caveat to pre-v0.5 archived pages.** The no-op-floor
  fixes (v0.5.5–0.5.6) and timing calibration (v0.5.9) were *task/checker
  redesigns*, so they can't be retro-applied to frozen datasets without
  pretending v0.4 used methods it didn't. Instead of rewriting, the archived
  overview pages (and the bump-chart note) now carry a banner: weak-model scores
  on agentic/timing tasks before v0.5 can be over-credited; ranks stay the
  honest cross-version comparison. Presentation only (`report._pre_v05_caveat`).

### bump chart shows every model (presentation, no bump)

The rank-across-versions bump chart used to hide any model that appeared in
fewer than two dataset versions, so a model with a single run vanished entirely.
Now **every model that ever ranked is drawn**, a single run showing as a lone
dot:

- A model **present in the latest version** is drawn exactly like the others —
  dot(s) plus a name label at the right edge.
- A model that lives **only in archived data** (not in the newest dataset) has
  no persistent label — it would float mid-chart pointing at a dead line —
  so its name comes up on **hover** instead.
- Every node also gains a native `<title>` tooltip, so hovering any dot names
  the model(s) sitting at that rank (helpful where tied models overlap).

### kill the whole claude process tree (fan bug)

Run-engine fix, no dataset change. **Symptom:** after a run finished, one CPU
core stayed pegged and the fan kept roaring; killing the `serve` process stopped
it *instantly*.

**Cause:** `claude -p` is a launcher — a single invocation forks a whole tree of
worker processes (a dozen-plus children under the top `claude`). When a task hit
the time budget or the rumination-spiral cutoff, the adapter's cleanup called
`proc.kill()`, which on Windows is `TerminateProcess` — it reaps **only the
direct child**. The worker subtree was orphaned, and a worker kept **busy-looping
a full core** for the rest of its would-be run. It only died when `serve` (its
console owner) was torn down, which is why killing serve stopped the fan at once.

Verified empirically: `proc.kill()` on a parent left its busy-loop grandchild
`STILL_ACTIVE`; `_terminate_tree` takes out the whole subtree.

**Fix:** `harness/adapters.py` gains `_terminate_tree(proc)`, called from
`_stream_claude_cli`'s `finally` instead of `proc.kill()`. On Windows it runs
`taskkill /F /T` (walks the live parent→child snapshot — so it must fire while
the top process is still alive, which it is on the timeout/spiral raise); on
POSIX the subprocess gets its own session (`start_new_session=True`) and the
whole group is `killpg`'d. Regression test spawns a real parent→grandchild busy
loop and asserts the grandchild is gone after `_terminate_tree`
(`tests/test_usage_limit.py`).

### pricing disclaimer

- **`/info` gains a Pricing section**, because the cost column was quietly
  overclaiming. The numbers are **derived from the live runs**, so they can't go
  stale:
  - **76% of cost figures (624 of 819) are computed from a list price captured
    when the model was registered** — a snapshot, not a live rate. Providers
    change prices; the site does not notice. Only the 24% where the gateway
    reported an actual billed amount (marked ✓) are authoritative.
  - **The same model is served by different providers at different prices.**
    OpenRouter routed this catalog to **23 different upstream hosts** (Novita,
    Nvidia, Baidu, Together, Fireworks, DeepInfra, …), which differ in price *and*
    quantization — so a model's cost, and its score, can move between runs without
    the model changing at all.
  - **Claude subscription runs report the API-equivalent price**, not what the
    subscription actually costs you.
  - **Local models are not free** — no money changes hands, but a run drew ~480
    Wh. Compare locals on *energy*, not on `$0.00`.
  - Bottom line: cost is sound for order-of-magnitude comparison *within* a
    dataset; it is not a budget, a vendor quote, or comparable across dates.

### pin the models, name the version

The suite content-hashes every TASK but pinned no MODELS. `claude-cli-sonnet`'s
yaml said `model: sonnet` — a moving alias that resolves to **claude-sonnet-4-6**.
Every "sonnet" result in the dataset is Sonnet **4.6**, not Sonnet 5. Anthropic
could repoint that alias tomorrow and the longitudinal charts would never notice:
the silent-version-swap problem, inside the suite that exists to catch it.

- **Registration now resolves and PINS.** `add claude sonnet` asks the CLI what
  the alias actually resolves to, pins the concrete id, and names the model after
  the version it really runs. The yamls are pinned:
  `claude-sonnet-4-6`, `claude-opus-4-8`, `claude-haiku-4-5-20251001`.
- **Sonnet 5 registered** (`claude-cli-sonnet-5` → `claude-sonnet-5`) — a model
  that had never been run. Any other version, new or old, can now be added the
  same way: `harness add claude <alias-or-full-id>`.
- **`harness rename-model old new`** — a model's NAME is its identity here
  (aggregation is latest-per-model·task), so a misleading name can't just be fixed
  in the yaml without orphaning its history. This moves the registry entry AND
  every `runs/<run>/<model>/` directory, rewriting the `model` field inside each
  metrics.json so the data is self-describing. Dry-run by default; **refuses while
  a run is executing** (renaming a directory mid-write loses measurements).
- **The version is displayed with the name** on every leaderboard placard — for
  Claude and everything else (`claude-sonnet-4-6`, `qwen/qwen3.6-27b`,
  `z-ai/glm-5.2`). A label is not a measurement.

Pending: bank the sonnet history as `claude-cli-sonnet-4-6` once the live run
finishes (39 results across 3 runs — the tool is guarded and dry-run verified).
Archived datasets (v0.2–v0.4) are deliberately NOT relabelled: those runs
predate this capture, so what their alias resolved to is genuinely unknown, and
asserting "4.6" would be inventing data.

### model watch UI + a cross-process run lock

- **Watch hides models you already run.** The poll built candidates purely from
  OpenRouter/HF and never checked your registry, so a model you'd already
  built — claude-sonnet-5 — kept showing up as NEW with a live Scout button.
  Now any candidate matching a registered model is dropped from the list (matched
  across id forms: OpenRouter's `anthropic/claude-sonnet-5` == your CLI's
  `claude-sonnet-5`, a `:free` suffix folds to its base). The header notes how
  many were hidden. Watch is a page of models to CONSIDER adding; a model you've
  built isn't a candidate.
- **Models now have a lifecycle: Build / Scout / Promote / Dismiss.** `/watch`
  candidates get two buttons — **+ Build** (register a model you're sure about; it
  joins the fleet enabled, and you launch runs yourself) and **Scout** (register it
  PARKED/disabled + run the 5-task screen). Both drop the model off the candidate
  list on refresh. A new **"Scouted — needs review"** panel shows each scout's
  verdict and per-task scores with **Promote** (enable it → fleet member) and
  **Dismiss** (park it, stop nagging); a re-Promote is available on dismissed ones.
  Decisions live in `scouts/decisions.json`, separate from the verdicts so they
  survive a re-scout. Nothing auto-*runs* — Build and Promote make a model
  available; you always launch runs from /run.

- **Scout is now triage, not a dataset entry.** It used to write straight into the
  versioned `runs/` pool tagged "scout" — so a 5-task screen leaked into the
  leaderboard and became "latest per model·task". Now scouts live in a separate
  **`scouts/`** tree (gitignored) that aggregation never reads: a scout can no
  longer touch the dataset. It still holds the one-run-at-a-time lock while it
  executes (it uses the same GPU/CLI), because `active_run()` watches `scouts/`
  too. Each scout produces a **verdict** from thresholds in `directives.yaml`:
  **PROMOTE** (≥0.6 mean — worth a full run), **BORDERLINE** (≥0.35), **SKIP**.
  `/watch` shows recent verdicts with a **Run full suite** button on promotes;
  `harness scout <model>` prints the verdict inline.

- **Scout now registers the model for you**, which is what it should have done
  all along — before, it 404'd unless you'd already added the model on the
  Backend page. A click now routes by access: a **Claude** model is registered
  via the CLI subscription (pinned to its concrete version); anything else served
  on **OpenRouter** is registered through your OpenRouter key, with pricing
  auto-filled from the catalog; then the scout run starts. A **local-only gem**
  (trending on HF, served by no API you have) can't be auto-registered — the card
  says so and points you to pull it in LM Studio. The UI reports how it was
  registered ("registered claude-cli-sonnet-5 via the Claude CLI · scouting…").


- **`/watch` page** — the discovery engine finally has an interface. Shows
  **SCOUT / GEM / NEW / FADING / LOCAL-FIT** with usage rank, 30-day token share,
  HF trend, and the VRAM verdict; a **Poll now** button (network-only, safe during
  a run); deep links to HF/OpenRouter; and a **Scout** button that screens a
  registered candidate on the discriminating subset. Live it surfaces
  `anthropic/claude-sonnet-5` (new *and* already carrying 1.6T tokens/30d) and 9
  gems nobody is serving.
- **The one-run-at-a-time lock was per-PROCESS, and that was a real bug.** Found
  by tripping it: a verify server on another port had its own `JobManager`, saw
  "idle", and started a scout run *while a run was executing on :8765* — the exact
  CPU contention that scored a correct 0.3s submission **0.0** in v0.5.9. It even
  wrote a result that would have silently superseded a real one as "latest".
  The lock now lives where every process can see it: `runner.active_run()` reads
  `runs/` for an unfinished manifest, and **`run_suite()` refuses** — the single
  choke point that the web panel, scout, and CLI all pass through. `--force`
  overrides.

### pricing & power

- **Local power cost.** The harness already sampled GPU energy every local run;
  it just never turned it into money, so a local model showed `$0.00` and the
  "local is free" assumption went unexamined. `directives.yaml` now takes a
  `power:` block (`cost_per_kwh`, `currency` — presentation, no version bump), and
  a **Power cost** column on the overview converts measured watt-hours at your
  rate. Live it spans **$0.004 (gpt-oss-20b, 25 Wh) to $0.13 (qwen3.6-27b, 851
  Wh)** for a full 39-task sweep — a 33x spread that was previously invisible.
  Stated honestly on /info: it is **GPU-only** (excludes CPU/system draw, PSU
  losses, cooling — a lower bound on the wall socket) and **marginal** (it ignores
  hardware amortisation entirely; the card dwarfs the electricity it will ever
  burn here). Use it to compare locals against each other — not to conclude
  "local wins", which omits the GPU's price tag.
- **A local model's cost IS its electricity now — everywhere.** The first cut
  added a Power-cost column but left `Cost / run` reading **$0** and `score/$`
  reading **"free"** on the leaderboard — i.e. it computed the honest number and
  then kept showing the dishonest one in the two places anyone actually looks.
  Local models now show their measured GPU electricity as their cost, marked ⚡,
  and are ranked on **score per dollar** instead of hiding behind "free".
  At $0.13/kWh: **gpt-oss-20b $0.0033 ⚡ → 8,792 score/$**, qwen3.6-27b $0.11 ⚡ →
  342, versus **claude-cli-opus $45.18 → 0.8**. That gap was completely invisible.
  Guardrail on /info: the comparison is **not symmetric** — a cloud price includes
  the provider's hardware and margin; the ⚡ figure includes none of yours (not the
  GPU, not the box). It is true as *marginal* cost and misleading as *total cost of
  ownership*. The local number is a floor; the cloud number is a price.
- **Set the electricity rate from the web UI** — an *Electricity rate* control on
  `/manage` (next to Rescore). It writes `directives.yaml` with targeted line
  edits so the file's comments survive, then re-renders the reports immediately.
  Presentation only: it never touches a score, so it's safe to change mid-run.

### harness only

- **Model watch (`harness watch`)** — polls the model world on demand and answers
  five questions without guessing: what's **NEW**, what's **HOT** (OpenRouter
  30-day token share — what people actually spend tokens on, not what got a press
  release), what's **FADING** (was carrying traffic, isn't now — this is how a
  model becomes irrelevant), what's **LOCAL-FIT** (a GGUF exists and it really
  fits the 32 GB card), and what's a **GEM** (trending on HuggingFace and *not
  served on OpenRouter at all* — hyped, unserved, untested).
  - HF's trending list is ~70% noise; we filter it on evidence, not name-guessing
    (`base_model:quantized/finetune` tags, `gguf` format repos, `pipeline_tag`,
    and a vendor-quant suffix backstop). Live: **100 raw → 28 original LLMs**.
  - VRAM fit uses the **real byte size** of the GGUF we'd load (shards summed)
    **plus the KV cache** — the half of the budget people forget. Ornith-1.0-9B is
    9.5 GB of weights and **4.3 GB of KV** at 32k. If config.json can't be read we
    report the fit as *unproven* rather than claiming it fits.
- **`harness scout <model>`** — screens a model on five deliberately
  discriminating tasks (chosen from the observed score spreads, covering all three
  lanes and both tiers) for ~1/8th the cost of a full run. The principle: never
  argue about a model from its spec sheet — **let the harness decide**.

## 0.5.11 — stop a model that thinks itself to death

`claude -p --output-format json` is **non-streaming**: it emits nothing until it
exits. So the harness was **blind** — it could not tell a model slowly but
genuinely producing an answer from one thinking itself to death, and paid the
**full budget either way, twice**, thanks to the retry.

claude-sonnet-4-6 sat on `web-002-maze` for **30+ minutes having emitted zero
assistant text**, while opus finished the same task in **208 seconds**. Under the
2400s budget that is **80 minutes of wall clock to produce a zero**.

- **The CLI now runs with `--output-format stream-json`** and the harness *watches
  it work*. A model emitting text gets its full budget. A model that has produced
  **nothing but thinking tokens** for `CLAUDE_SPIRAL_S` (default **300s**) is in a
  rumination spiral — a failure the suite already has a name for — and is stopped
  there, **non-retryable**, so it can't burn a second attempt.
  Verified live on the exact task that hung: **stopped at 301s instead of 30+
  minutes.** 80 min → 5 min.
- **All 34 task budgets CUT** (none raised), removing **~5 hours of worst-case wall
  time**. v0.5.10 had sized them on the pathological *maximum* — "the slowest run
  that happened to finish" — which is a rambler, not a requirement: web-002's
  median is **157s** and it had a **2400s** budget; ctx-008's median is 34s and it
  had 3600s. They are now sized to the slowest **genuine producer** (usually
  gemma-4-31b at 8 tok/s), which the spiral detector guarantees is the only thing
  that can consume them. web-002 2400→1500s, py-007 3600→1800s, ctx-008 3600→1800s.
  Verified: **no genuine success exceeds its tightened budget.**

### public-release scaffolding (Phase 1)

Groundwork for the staged open-source release: develop everything in this private
monorepo, publish an allowlisted PUBLIC SUBSET to a separate GitHub repo.

- **`tools/export_public.py`** — assembles the public tree from an explicit
  ALLOWLIST (a file is private unless named), then statically verifies the tree
  imports no private module before anything is pushed. Publishes the instrument
  (tasks, scoring, runner, report, the static site) + the run data as receipts;
  holds back the moat (watch), the operator control layer, studio/, and secrets.
- **Private CLI split** — the operator commands (watch / scout / rename-model /
  serve-control) moved to `harness/_control_cli.py`, loaded by `__main__.py` only
  when present. So the public `__main__` has no reference to a private module and
  the public CLI is exactly {add, list, run, report, rescore, archive, prune}.
- **`tests/test_boundary.py`** — fails if any public instrument module imports the
  operator layer. The seam was already clean; this keeps it that way.
- **`docs/PUBLIC-RELEASE.md`** — the boundary manifest and the release procedure.

Verified: export produces a verify-clean tree that imports and passes its 30
public tests standalone; the dev repo keeps all commands and 62/62 tests.
Phase 2 (next): extract a read-only `viewer` from review.py so `harness serve`
works in the public repo, plus a `public` nav mode with no dead control links.

## 0.5.10 — the time budget was only ever enforced on Claude

**A methodology change. Affected results must be re-run before they count.**

### The bug: `timeout_s` meant two different things

- **Streaming models (every local + API model):** the timeout was passed to
  `httpx.Timeout(timeout_s)`, which is a **per-read (inactivity)** timeout. While
  a model keeps emitting tokens it never fires — so a streaming model ran with
  **no total time limit at all.**
- **claude-cli:** `subprocess.run(timeout=timeout_s)` — a **hard total wall-clock
  kill.**

So the same number meant *"unbounded, as long as you keep talking"* for one group
and *"you die at T"* for the other. It is visible in the data:
**`gemma-4-31b` took 1125s on a 900s limit and scored 1.0**, while
**`claude-cli-sonnet` was killed at exactly 900s with zero output** on the same
task. Across the suite the limit was routinely blown by streaming models — a
`py-002` attempt ran **967s against a 180s limit**.

It is also why a Claude timeout yields *nothing*: the CLI returns its whole JSON
only at the end, so a kill discards 100% of the work.

**Fixed:** the streaming loop now enforces a **total-duration deadline**, so
`timeout_s` means the same thing for every provider.

### The budgets were never calibrated (because they were never enforced)

Since the limit never bound streaming models, the numbers in `meta.yaml` were
fiction. Enforcing them as-written would have retroactively failed models that
legitimately finished. So **28 task budgets were RAISED — none lowered** — sized
from the slowest *legitimate success* observed, with margin:

| | old | new |
|---|---|---|
| `py-007-regex-engine` | 300s | 3600s |
| `ctx-008-recall-128k` | 900s | 3600s |
| `py-004` / `py-005` | 300s | 2400s |
| `web-002-maze` | 900s | **2400s** |
| `web-006-spreadsheet` | 900s | 2400s |
| …24 more | | |

### The advisor didn't know about the clock

Enforcing the deadline created a **new failure mode**: until now, being slow was
free, so the /run advisor only predicted **VRAM and context** failures. It had no
concept of `timeout_s` — it would happily let you launch a run that burns hours to
produce a timeout.

`fit.timeout_risks()` now warns per model·task, grounded in the model's **own
slowest observed attempt** (real measurement, not a tok/s extrapolation — that
over-predicts badly, putting gemma-4-31b at 1850s on web-003 when it actually ran
well inside budget). It flags **before** the wall (>75% of budget) as well as at
it, and it covers **cloud models too** — the GGUF advisor only ever looked at
local ones, but a slow cloud model can now time out just the same.

Live, it catches exactly one: `glm-5.2` on `py-002-lru-cache`, whose slowest
attempt (967s) exceeds the new 600s budget. That attempt was a rumination spiral —
it hit the 32,768-token cap, emitted no code block, and failed on format, after
which attempt 2 succeeded in **12 seconds**. So enforcement *helps* here: it cuts
a doomed 16-minute ramble short without changing the score.

### The maze (v0.5's web-002 redesign) — the change that exposed all this

v0.5 replaced web-002 *"24 pathfinding bots"* with *"24 **EXPLORING** bots —
discovery, not omniscience"*: bots must explore, backtrack and remember dead
ends, and the checker states plainly that *"omniscient shortest-path walkers fail
here."* That is a substantially bigger program to write — **but its 900s budget
was never revisited.** Sonnet had already needed 421s / 36,207 tokens on the
*easier* v0.4 maze (vs opus 98s, haiku 136s); the harder task pushed it past the
wall, and it scored 0.0 having produced nothing. `hy3-free` blew it too.

Re-run required: results that hit the old ceiling — notably `claude-cli-sonnet`
and `hy3-free` on `web-002-maze` — are budget artifacts, not capability failures.

### coverage rule + content scaffolding

- **A model that hasn't attempted the whole suite is no longer ranked.** Found
  while wiring the content pipeline: `claude-cli-sonnet` sat at **#1 with 0.996
  over 25/39 tasks**, above a model scoring 0.969 over all 39 — because the 14
  tasks it never attempted (a subscription cap ate them) included ones it
  *demonstrably fails*. Its mean was inflated by its own absences, and the podium
  disclosed no task count at all. Incomplete models are now shown, labelled
  **partial**, and cannot take a podium place they haven't earned. Scores are
  unchanged; only the ranking and its disclosure.
- **`harness.report.leaderboard()`** is now the single canonical standings call,
  used by the overview page *and* the content pipeline. One aggregation, one
  ranking key — a video can never disagree with the site.
- **`studio/`** — the content pipeline, deliberately separate from the harness
  (own package, own CLI `python -m studio`, own launcher, own deps, gitignored
  `assets/`). It imports the harness read-only, never writes to `runs/`, never
  computes a score, and **refuses to do heavy work while a benchmark is
  executing** — because v0.5.9 proved CPU contention corrupts the very scores the
  run is measuring. Video capture is a separate pass over already-saved
  `app.html` files, so it can never influence a result.

## 0.5.9 — the timing budget was measuring the CPU, not the model

A full rescore of all 7 runs (796 results) changed only 9 — and those 9 exposed a
real methodology bug: **timing-sensitive checkers were load-dependent.**

The evidence was unambiguous. claude-haiku's saved `ag-006` workspace passes
**4/4 in 0.30 seconds** — three times running, a 6× margin inside the old 2s
budget. During the original run it scored **0.0**. Same code, same checker; the
only variable was machine load. Four models also silently lost `web-003-sand`
tests to the same cause (that checker is deterministic — 5/5 identical when idle).
An absolute wall-clock budget is an instrument calibrated to a machine, not to an
algorithm.

Worse, v0.5.6's no-op fix had *amplified* the blast radius: folding correctness
into each timing test (correctly, to kill the no-op floor) made correctness
**hostage to the clock** — haiku would have scored 0.5 under the old checker and
got 0.0 under the new one.

Fixes:
- **ag-006's budget is now calibrated.** Each timed subprocess first runs a fixed
  reference workload and measures how slow this box is *right now*, then scales
  its budget by that factor (capped). Under load the calibration and the workload
  slow down together, so the verdict is load-invariant. The base budget also
  widened 2s → 8s. Verified: the reference passes 4/4 even under 64 concurrent
  CPU hogs, while the naive O(n²) seed still fails every test. Discrimination is
  unchanged — rescoring moved no ag-006 score.
- **`harness rescore` now refuses to run while a run is executing.** Rescoring
  re-runs pytest timing budgets and headless Chromium; that contention steals the
  CPU those budgets are measured against. Skipping the in-flight run was not
  enough — the damage is to whatever the run is scoring *right now*. `--force` to
  override.

## 0.5.8 — info page, Claude cap handling, Windows-safe deletes

Presentation and run-engine only. **No test or scoring change**, so nothing was
archived and every `0.5.x` result stays directly comparable — results produced
under 0.5.7 and 0.5.8 are the same measurement.

- **New `/info` page** in the top nav — what the tests do, what the numbers mean,
  and this changelog. Categories, task counts, the 39-task catalog and the
  failure taxonomy all derive from the live task set and `assess.CATEGORIES`, so
  the page can't drift from the suite. Also documents run statuses, how to read
  each chart, the metrics glossary (wall *includes* retries; tries/pass;
  attributed score), the hardware fingerprint each run records — flagging when a
  dataset spans more than one rig, since speed figures then aren't comparable —
  where the raw data lives, and an honest **caveats** section (tier-2 Claude runs
  a different agent scaffold; OpenRouter host/quant drift; cost is an estimate;
  the answer lane is all-or-nothing; archived datasets predate the no-op-floor
  fixes).
- **Claude subscription caps handled cleanly.** Hitting a 5-hour / daily /
  weekly cap used to look like a generic retryable API error: the runner
  retried the wall, scored the task 0, and moved on to the next task — which
  hit the same cap — poisoning the leaderboard with fake zeros. The CLI adapter
  now detects the cap, drops the in-flight task **unscored** (a re-run after the
  reset fills the gap), skips that model's remaining tasks, and records the
  reset time. Non-Claude models queued in the same run keep going. The run is
  tagged **⏸ paused: usage limit** in the runs list.
- **Real cap wording detected.** The live message is
  `You've hit your session limit ∙ resets 2:50am (America/Chicago)` — the first
  cut only matched "usage limit reached" and missed it. Detection now covers
  "session limit" and carries Claude's human reset text through to the UI.
- **Deletion tolerates Windows file locks.** Deleting a run called a bare
  `shutil.rmtree`; a workspace still held by an exiting subprocess (`WinError
  32`) or a read-only file (`WinError 5`) crashed the HTTP handler thread and
  dumped a traceback to the console while the click did nothing. Now retries
  with backoff, clears read-only bits, and returns a clean "files are locked —
  try again in a moment" instead of crashing.
- **"files →" links restored in the run log.** The link's run id was scraped
  from the `run:` line, which scrolls out of the 200-line log window on any full
  run — so every completed task silently lost its link. The run id now comes
  from `/api/status`.
- **Serve banner prints the suite version.**

## 0.5.7 — answer-lane control-token fix

Cohere `north-mini-code` emitted **correct** answers with a trailing
`<|END_OF_TURN_TOKEN|>` that leaked into the response text. Neither the numeric
nor the exact matcher stripped it, so **15 genuinely-correct answers scored 0**
and the model's suite mean read **0.28 instead of 0.66**.

- `extract_answer` now strips chat-template control tokens (`<|…|>`, `</s>`,
  endoftext families) before matching. A suite-wide scan confirmed north was the
  only model leaking a token; rescoring the answer lane changed nothing else.
- **FORMAT-MISS guard** (future-proofing): any 0-scored answer whose expected
  value is present *inside the ANSWER line* is flagged
  `[FORMAT-MISS: …]`. It still scores 0 — we don't auto-parse unknown tokens —
  but it can no longer average in unnoticed. It inspects the ANSWER line only,
  so a value merely mentioned in reasoning is not a false positive.
- Regression tests: `tests/test_scoring.py`.

## 0.5.6 — ag-006 / ag-007 no-op floors removed

A suite-wide scan for models sharing an *identical partial score* found two more
"fix-it" tasks where an untouched seed collected free credit.

- **ag-007 (regression-hunt)** — 12 "load-bearing" guard tests passed on the
  seed, so a no-op floored at **12/15 = 0.80**, the worst floor in the suite (5
  models parked there). Redesigned to 3 tests, each asserting its target bug is
  fixed **and** all 12 guards are intact. No-op → 0.0, fix-2-of-3 → 0.667,
  breaking any guard → 0.0.
- **ag-006 (perf-optimize)** — 4 correctness tests passed on the correct-but-slow
  seed, flooring a no-op at **4/8 = 0.50**. Edge-case correctness folded into
  each timing test: one test per function, which must be **both correct and
  fast**. No-op → 0.0.
- **rescore bug fixed**: the `metrics.status == "ok"` gate silently skipped
  `max_turns` runs (whose workspaces were fully written and originally scored),
  leaving stale scores behind on *every* past rescore.

## 0.5.5 — ag-001 / ag-003 checker redesign

Both are "fix the bugs" tasks whose tests mostly exercised behavior that was
*already correct*, so a model that changed nothing near-passed: the untouched
seed scored **6/8 = 0.75** (ag-001) and **3/7 = 0.43** (ag-003). Redesigned so
nearly every test depends on a bug actually being fixed — no-op now scores 0.25
and 0.0, a real fix 1.0. Reference fixes live in `tasks-refs/`.

## 0.5.4 — retry loop honours `retryable`

The retry loop retried *every* error. Non-retryable ones (auth, HTTP 4xx,
context-window overflow, CLI misconfig) now fail fast instead of burning the
budget on backoff sleeps.

## 0.5.3 — web-002 maze autonomy + checker gaps

- **web-002** scored 1.0 on a *dead* maze — nothing verified the bots actually
  moved. Added an autonomy test.
- Hardened the forbidden-import bypass and added real DOM checks to **web-006**.

## 0.5.2 — rs-010 answer key fix

The ants-on-a-rod key was wrong (`75`; the correct value is `185/3 ≈ 61.67`).

## 0.5.1 — overview visual overhaul

Per-model summary pages, dots-only charts, clickable model names everywhere, a
wider layout, and total time / total tries on the leaderboard placards.
Presentation only — no scores changed.

## 0.5.0 — the v0.5 test suite

39 tasks (v0.4's 31, minus rs-007, plus 9 new). New rumination traps
(py-004/005/007/008), a 128k long-context task (ctx-008), agentic timing budgets
(ag-006), and a full exploration redesign of the web-002 maze. Every task
reference-verified: a known-good implementation must score 1.0 and an
empty/trap submission 0 before the task counts.

## 0.4.0 — initial

First tracked version of the benchmark suite: 31 tasks across five categories,
three scoring lanes, local (LM Studio) + cloud (Claude CLI, OpenRouter) models,
full timing/token/cost accounting, and regenerable HTML reports.
