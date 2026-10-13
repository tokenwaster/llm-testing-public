# Scorer corrections — 0.7.18

September 8, 2026. These are corrections to grading under unchanged task prompts and generation budgets, not new model runs or evidence that the models themselves improved.

135 delivered, automatically graded results were rechecked. 49 individual scores increased, 42 model aggregates rose, and none fell. All 169 human-reviewed records were compared with the baseline and preserved exactly. Checks that already passed and generation failures were retained; the correction pass targeted recorded failures in the repaired checks, plus available automatic coin/billiards grades. Some already-passing results were also replayed during initial validation.

## What changed

- Coin detection excludes the canvas border and background from silhouette and highlight measurements.
- Billiards mouse tests locate the rendered cue; momentum tests account for the friction required by the task.
- Desktop, kanban, expense and spreadsheet button checks compare content, not HTML length. Clear-filter actions receive an active filter first.
- Sand visibility allows the next paint frame. The acid fixture closes diagonal escape routes before measuring dissolution.
- The rescorer operates on copies and preserves prior scores and checkers in per-result audit histories. Original generation metadata and human grades remain intact.

Validation: 25 reference/trap/reported-failure cases met their expected scores; an additional 60 acid checks passed working examples 20/20 each and rejected a non-eroding control 20/20. The full regression suite passed 809 tests.

## Aggregate before and after

For each model, average all scored attempts within each task, then average those task means. These are raw aggregate percentages using the existing task coverage. Changes are percentage points. Human-review overrides are included. This is a correction table, not a ranking across unequal coverage.

| Model | Tasks | Before | After | Change (pp) | Changed results |
|---|---:|---:|---:|---:|---:|
| claude-api-opus-4-8 | 58 | 92.074% | 92.419% | +0.345 | 2 |
| claude-cli-fable-5-1 | 58 | 96.477% | 96.822% | +0.345 | 2 |
| claude-cli-sonnet-5 | 58 | 90.464% | 90.809% | +0.345 | 2 |
| gemma-4-26b-a4b-qat | 58 | 78.698% | 79.043% | +0.345 | 2 |
| gemma-4-31b | 58 | 91.728% | 92.072% | +0.345 | 2 |
| gpt-oss-120b | 58 | 80.909% | 81.254% | +0.345 | 2 |
| hy4-preview | 58 | 84.069% | 84.414% | +0.345 | 2 |
| qwen3-32b | 58 | 65.800% | 66.145% | +0.345 | 1 |
| claude-api-haiku-4-5 | 58 | 78.365% | 78.538% | +0.172 | 1 |
| claude-api-opus-5 | 58 | 89.483% | 89.655% | +0.172 | 1 |
| claude-api-sonnet-4-6 | 58 | 93.005% | 93.178% | +0.172 | 1 |
| claude-api-sonnet-5 | 58 | 94.738% | 94.911% | +0.172 | 1 |
| claude-cli-fable-5 | 58 | 96.903% | 97.075% | +0.172 | 1 |
| claude-cli-haiku-4-5 | 58 | 90.422% | 90.594% | +0.172 | 1 |
| claude-cli-opus-5 | 58 | 96.380% | 96.552% | +0.172 | 1 |
| claude-cli-sonnet-4-6 | 58 | 89.520% | 89.692% | +0.172 | 1 |
| deepseek-v4-flash | 58 | 83.056% | 83.228% | +0.172 | 1 |
| deepseek-v4-pro | 58 | 93.168% | 93.340% | +0.172 | 1 |
| gemini-3.7-flash | 58 | 94.006% | 94.178% | +0.172 | 1 |
| gemini-3.8-flash | 58 | 89.121% | 89.293% | +0.172 | 1 |
| gemma-4-26b-a4b | 58 | 81.719% | 81.892% | +0.172 | 1 |
| glm-5.2 | 58 | 92.672% | 92.845% | +0.172 | 1 |
| glm-5.3 | 58 | 80.862% | 81.034% | +0.172 | 1 |
| glm-5.3-flash | 58 | 79.483% | 79.655% | +0.172 | 1 |
| grok-4.5 | 58 | 93.898% | 94.071% | +0.172 | 1 |
| hy3 | 58 | 95.034% | 95.207% | +0.172 | 1 |
| kimi-k2.7-code | 58 | 93.458% | 93.630% | +0.172 | 1 |
| kimi-k3 | 58 | 95.998% | 96.171% | +0.172 | 1 |
| laguna-s-2.1 | 58 | 79.932% | 80.104% | +0.172 | 1 |
| ling-3.0-flash | 58 | 77.141% | 77.313% | +0.172 | 1 |
| mercury-2.5-preview | 58 | 78.735% | 78.907% | +0.172 | 1 |
| muse-glimmer | 58 | 81.140% | 81.312% | +0.172 | 1 |
| nemotron-3-ultra-550b-a55b-free | 58 | 82.147% | 82.320% | +0.172 | 1 |
| ornith-1.0-35b | 58 | 78.026% | 78.198% | +0.172 | 1 |
| ornith-1.5-35b-a3b | 58 | 77.082% | 77.254% | +0.172 | 1 |
| qwen3.5-9b | 58 | 45.615% | 45.787% | +0.172 | 1 |
| qwen3.7-plus | 58 | 93.677% | 93.850% | +0.172 | 1 |
| qwen3.8-max | 58 | 77.414% | 77.586% | +0.172 | 1 |
| codex-cli-gpt-5.6-sol | 58 | 97.391% | 97.478% | +0.086 | 1 |
| codex-cli-gpt-5.6-terra | 58 | 96.526% | 96.612% | +0.086 | 1 |
| agents-a1 | 58 | 58.803% | 58.846% | +0.043 | 1 |
| gemma-3-4b | 58 | 25.085% | 25.128% | +0.043 | 1 |
| claude-cli-opus-4-8 | 58 | 94.280% | 94.280% | +0.000 | 0 |
| codex-cli-gpt-5.6-luna | 58 | 88.247% | 88.247% | +0.000 | 0 |
| codex-cli-gpt-6-astra | 58 | 99.129% | 99.129% | +0.000 | 0 |
| gemini-3.5-flash | 58 | 90.673% | 90.673% | +0.000 | 0 |
| gemini-3.6-flash | 58 | 87.506% | 87.506% | +0.000 | 0 |
| gemma-4-12b | 58 | 79.190% | 79.190% | +0.000 | 0 |
| gemma-4-e4b | 58 | 59.726% | 59.726% | +0.000 | 0 |
| gpt-5.6-luna | 58 | 89.709% | 89.709% | +0.000 | 0 |
| gpt-5.6-sol | 58 | 98.682% | 98.682% | +0.000 | 0 |
| gpt-5.6-terra | 58 | 97.368% | 97.368% | +0.000 | 0 |
| gpt-oss-20b | 58 | 66.889% | 66.889% | +0.000 | 0 |
| grok-4.6 | 58 | 99.438% | 99.438% | +0.000 | 0 |
| laguna-xs-2.1 | 58 | 70.979% | 70.979% | +0.000 | 0 |
| minicpm5-1b | 58 | 20.176% | 20.176% | +0.000 | 0 |
| minimax-m3 | 58 | 79.917% | 79.917% | +0.000 | 0 |
| muse-spark-1.3-contributor | 58 | 97.793% | 97.793% | +0.000 | 0 |
| ornith-1.0-9b | 58 | 63.371% | 63.371% | +0.000 | 0 |
| qwen3-coder-next | 58 | 70.964% | 70.964% | +0.000 | 0 |
| qwen3.6-27b | 58 | 81.077% | 81.077% | +0.000 | 0 |
| qwen3.6-35b-a3b | 58 | 74.375% | 74.375% | +0.000 | 0 |

## Why Astra and Muse did not rise

Their reviewed app totals had already replaced the original low machine scores. Astra remains at 99.129% and Muse Spark 1.3 at 97.793%. The underlying grader defects were repaired, but this correction pass does not overwrite those human judgments. Fable 5.1 rises from 96.477% to 96.822% through its desktop and expense results; its two graph-rewrite zeros remain supported by the captured output.

## Per-result receipts

Each link contains the original and replacement scores, prior and current checker sources where available, and the scoring hash. No benchmark answer or human review was rewritten.

| Run | Model | Task | Before | After | Audit |
|---|---|---|---:|---:|---|
| 2026-07-27_004612 | claude-cli-opus-5 | web-005-expense | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-27_004612/claude-cli-opus-5/web-005-expense/grading-history/20260908T053021026536Z/) |
| 2026-07-27_085254 | claude-cli-fable-5 | web-005-expense | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-27_085254/claude-cli-fable-5/web-005-expense/grading-history/20260908T053021057538Z/) |
| 2026-07-27_123847 | glm-5.2 | web-005-expense | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-27_123847/glm-5.2/web-005-expense/grading-history/20260908T053021082056Z/) |
| 2026-07-27_162650 | kimi-k3 | web-005-expense | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-27_162650/kimi-k3/web-005-expense/grading-history/20260908T053021111375Z/) |
| 2026-07-27_225140 | qwen3.7-plus | web-001-desktop | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-27_225140/qwen3.7-plus/web-001-desktop/grading-history/20260908T053021132931Z/) |
| 2026-07-28_070553 | claude-cli-sonnet-5 | web-005-expense | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-28_070553/claude-cli-sonnet-5/web-005-expense/grading-history/20260908T053021135126Z/) |
| 2026-07-28_221425 | hy3 | web-001-desktop | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-28_221425/hy3/web-001-desktop/grading-history/20260908T053021141993Z/) |
| 2026-07-28_221425 | ling-3.0-flash | web-001-desktop | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-28_221425/ling-3.0-flash/web-001-desktop/grading-history/20260908T053021144141Z/) |
| 2026-07-29_070925 | gemma-3-4b | web-001-desktop | 0.4000 | 0.5000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-29_070925/gemma-3-4b/web-001-desktop/grading-history/20260908T053021148194Z/) |
| 2026-07-29_070925 | gpt-oss-120b | web-001-desktop | 0.7000 | 0.8000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-29_070925/gpt-oss-120b/web-001-desktop/grading-history/20260908T053021155122Z/) |
| 2026-07-29_070925 | gpt-oss-120b | web-003-sand | 0.8000 | 0.9000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-29_070925/gpt-oss-120b/web-003-sand/grading-history/20260908T053021157422Z/) |
| 2026-07-29_070925 | kimi-k2.7-code | web-001-desktop | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-29_070925/kimi-k2.7-code/web-001-desktop/grading-history/20260908T053021159678Z/) |
| 2026-07-29_173448 | gemma-4-26b-a4b-qat | web-001-desktop | 0.3000 | 0.4000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-29_173448/gemma-4-26b-a4b-qat/web-001-desktop/grading-history/20260908T053021164347Z/) |
| 2026-07-29_173448 | gemma-4-26b-a4b-qat | web-003-sand | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-29_173448/gemma-4-26b-a4b-qat/web-003-sand/grading-history/20260908T053021166699Z/) |
| 2026-07-29_173448 | gemma-4-31b | web-001-desktop | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-29_173448/gemma-4-31b/web-001-desktop/grading-history/20260908T053021168951Z/) |
| 2026-07-29_173448 | gemma-4-31b | web-003-sand | 0.8000 | 0.9000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-29_173448/gemma-4-31b/web-003-sand/grading-history/20260908T053021171334Z/) |
| 2026-07-30_002712 | qwen3-32b | web-003-sand | 0.5000 | 0.7000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-30_002712/qwen3-32b/web-003-sand/grading-history/20260908T053021203855Z/) |
| 2026-07-31_135919 | laguna-s-2.1 | web-005-expense | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-31_135919/laguna-s-2.1/web-005-expense/grading-history/20260908T053021210418Z/) |
| 2026-07-31_222935 | claude-api-haiku-4-5 | web-003-sand | 0.8000 | 0.9000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-31_222935/claude-api-haiku-4-5/web-003-sand/grading-history/20260908T053021212612Z/) |
| 2026-07-31_225039 | claude-api-sonnet-4-6 | web-003-sand | 0.8000 | 0.9000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-31_225039/claude-api-sonnet-4-6/web-003-sand/grading-history/20260908T053021215197Z/) |
| 2026-07-31_225039 | claude-api-sonnet-5 | web-005-expense | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-31_225039/claude-api-sonnet-5/web-005-expense/grading-history/20260908T053021217542Z/) |
| 2026-08-01_155941 | agents-a1 | web-005-expense | 0.8000 | 0.9000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-01_155941/agents-a1/web-005-expense/grading-history/20260908T053021224516Z/) |
| 2026-08-03_084444 | deepseek-v4-flash | web-001-desktop | 0.6000 | 0.7000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-03_084444/deepseek-v4-flash/web-001-desktop/grading-history/20260908T053021258768Z/) |
| 2026-08-03_125518 | claude-api-opus-5 | web-005-expense | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-03_125518/claude-api-opus-5/web-005-expense/grading-history/20260908T053021261153Z/) |
| 2026-08-03_155858 | claude-api-opus-4-8 | web-001-desktop | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-03_155858/claude-api-opus-4-8/web-001-desktop/grading-history/20260908T053021263217Z/) |
| 2026-08-03_155858 | claude-api-opus-4-8 | web-003-sand | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-03_155858/claude-api-opus-4-8/web-003-sand/grading-history/20260908T053021265479Z/) |
| 2026-08-03_200641 | claude-cli-haiku-4-5 | web-003-sand | 0.7000 | 0.9000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-03_200641/claude-cli-haiku-4-5/web-003-sand/grading-history/20260908T053021268100Z/) |
| 2026-08-16_224745 | qwen3.8-max | web-005-expense | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-16_224745/qwen3.8-max/web-005-expense/grading-history/20260908T053021270318Z/) |
| 2026-08-17_193216 | gemini-3.7-flash | web-001-desktop | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-17_193216/gemini-3.7-flash/web-001-desktop/grading-history/20260908T053021272769Z/) |
| 2026-08-22_152412 | ornith-1.5-35b-a3b | web-001-desktop | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-22_152412/ornith-1.5-35b-a3b/web-001-desktop/grading-history/20260908T053021275056Z/) |
| 2026-08-22_174956 | muse-glimmer | web-003-sand | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-22_174956/muse-glimmer/web-003-sand/grading-history/20260908T053021277431Z/) |
| 2026-08-24_211656 | glm-5.3-flash | web-005-expense | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-24_211656/glm-5.3-flash/web-005-expense/grading-history/20260908T053021281737Z/) |
| 2026-08-26_153152 | glm-5.3 | web-005-expense | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-26_153152/glm-5.3/web-005-expense/grading-history/20260908T053021288876Z/) |
| 2026-08-27_190108 | codex-cli-gpt-5.6-sol | web-001-desktop | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-27_190108/codex-cli-gpt-5.6-sol/web-001-desktop/grading-history/20260908T053021290877Z/) |
| 2026-08-27_190108 | codex-cli-gpt-5.6-terra | web-001-desktop | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-08-27_190108/codex-cli-gpt-5.6-terra/web-001-desktop/grading-history/20260908T053021292983Z/) |
| 2026-09-04_234259 | gemini-3.8-flash | web-001-desktop | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-09-04_234259/gemini-3.8-flash/web-001-desktop/grading-history/20260908T053021295165Z/) |
| 2026-09-04_234259 | mercury-2.5-preview | web-003-sand | 0.8000 | 0.9000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-09-04_234259/mercury-2.5-preview/web-003-sand/grading-history/20260908T053021299682Z/) |
| 2026-09-06_192105 | hy4-preview | web-001-desktop | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-09-06_192105/hy4-preview/web-001-desktop/grading-history/20260908T053021301775Z/) |
| 2026-09-06_192105 | hy4-preview | web-003-sand | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-09-06_192105/hy4-preview/web-003-sand/grading-history/20260908T053021304052Z/) |
| 2026-09-07_220551 | claude-cli-fable-5-1 | web-001-desktop | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-09-07_220551/claude-cli-fable-5-1/web-001-desktop/grading-history/20260908T053021306186Z/) |
| 2026-09-07_220551 | claude-cli-fable-5-1 | web-005-expense | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-09-07_220551/claude-cli-fable-5-1/web-005-expense/grading-history/20260908T053021308401Z/) |
| 2026-07-27_012943 | ornith-1.0-35b | web-003-sand | 0.5000 | 0.6000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-27_012943/ornith-1.0-35b/web-003-sand/grading-history/20260908T053021310546Z/) |
| 2026-07-27_091835 | qwen3.5-9b | web-003-sand | 0.7000 | 0.8000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-27_091835/qwen3.5-9b/web-003-sand/grading-history/20260908T053021312824Z/) |
| 2026-07-27_113112 | gemma-4-26b-a4b | web-003-sand | 0.8000 | 0.9000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-27_113112/gemma-4-26b-a4b/web-003-sand/grading-history/20260908T053021315174Z/) |
| 2026-07-27_162650 | grok-4.5 | web-003-sand | 0.8000 | 0.9000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-27_162650/grok-4.5/web-003-sand/grading-history/20260908T053021317533Z/) |
| 2026-07-27_162650 | nemotron-3-ultra-550b-a55b-free | web-003-sand | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-27_162650/nemotron-3-ultra-550b-a55b-free/web-003-sand/grading-history/20260908T053021319803Z/) |
| 2026-07-28_070553 | claude-cli-sonnet-5 | web-003-sand | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-28_070553/claude-cli-sonnet-5/web-003-sand/grading-history/20260908T053021322000Z/) |
| 2026-07-28_133629 | deepseek-v4-pro | web-003-sand | 0.8000 | 0.9000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-28_133629/deepseek-v4-pro/web-003-sand/grading-history/20260908T053021326678Z/) |
| 2026-07-28_221425 | claude-cli-sonnet-4-6 | web-003-sand | 0.9000 | 1.0000 | [History](https://github.com/tokenwaster/llm-testing-public/tree/main/runs/2026-07-28_221425/claude-cli-sonnet-4-6/web-003-sand/grading-history/20260908T053021329084Z/) |

## Boundaries

The ambiguous minimum palindrome length and the billiards stopping-time cutoff are not changed. Two HY4 repetition-detector aborts cannot be independently validated from the retained output; their scores remain untouched. No model generations were rerun for this correction pass. The earlier operator-requested Fable graph rerun is a separate recorded attempt and did not change its aggregate task score.
