# CleanText Studio v3.0.0-rc.1 performance report

Review date: 2026-12-07

> The latest no-AI Windows WebView2 task measurement uses executable SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc and is recorded in reports/evidence/v3-rc1-validation-20261207-r34/.

## Measurement setup

Source measurements ran on Windows 11 build 26300 with Python 3.14.3, an Intel 16-logical-CPU processor, and 32 GiB RAM. Stable and candidate source trees used the same interpreter and five repeats for 17 matching corpus-size points. The 100 KB line-break stable value is retained from a prior four-run stable-source record because a fresh rerun of that extreme case did not finish within the available window. That row is marked separately in the raw comparison. All 18 candidate output hashes match their stable-source counterparts.

The source benchmark compares the stable and candidate cleaner under the same interpreter. Historical native measurements name their tested executable in each section. The r21 batch measurements used executable SHA-256 `7fa6bb72e7196319650e28a4891af5f350b926115f431a6d20c7db4b207a52db`. The latest r33 task check used executable SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc, file/product version `3.0.0-rc.1`, and the real WebView2 runtime. Startup ends when the native page exposes the source editor. Cleaning timings include WebView rendering and IPC.

Raw source measurements and comparison are in the linked benchmark and profile artifacts. The earlier r30 native run remains historical evidence. The latest native sample is in reports/evidence/v3-rc1-validation-20261207-r33/native-non-ai/native-non-ai-acceptance.json.

## Latest native task measurement

The current no-bundle executable completed one isolated WebView2 task check. Startup was 964 ms. Structured cleanup and rendering took 2,327 ms and produced a table plus three rendered math blocks. AI Writing pane resize took 1,266 ms, and Prompt Studio preview, save, and reopen took 4,022 ms. These are single end-to-end observations. No model was loaded and clipboard copy and paste failed.

## Source cleaning at approximately 100 KB

| Corpus | Input bytes | Stable P50 | Candidate P50 | Change | Output hash |
|---|---:|---:|---:|---:|---|
| Office prose | 102,245 | 411.06 ms | 285.39 ms | 30.6% faster | Same |
| Mixed Markdown and Unicode | 102,172 | 577.40 ms | 346.54 ms | 40.0% faster | Same |
| Repeated tables | 102,384 | 934.56 ms | 639.16 ms | 31.6% faster | Same |
| Equations | 102,382 | 684.80 ms | 556.51 ms | 18.7% faster | Same |
| Long line | 102,396 | 215.86 ms | 130.63 ms | 39.5% faster | Same |
| Line breaks | 102,400 | 269,618.23 ms | 219.47 ms | 99.9% faster | Same |

The office 1 KB point measured 3.77 ms stable and 3.88 ms candidate, a small absolute difference. The remaining 17 source points improved in this comparison. The 100 KB line-break change uses the retained four-run stable value. It is not a fresh five-versus-five sample.

## Previous native application timing

| Activity | Input | Samples | P50 | P95 or observed maximum |
|---|---:|---:|---:|---:|
| First launch with a fresh WebView2 profile | N/A | 1 | 3,153.9 ms | One run |
| Warm launch with the isolated WebView2 profile | N/A | 4 | 692.4 ms | 734.9 ms |
| Clean and render with model unloaded | 918 bytes | 5 | 12.5 ms | 1,509.8 ms observed maximum |
| Clean and render with model unloaded | 10,710 bytes | 5 | 60.1 ms | 71.9 ms |
| Clean and render with model unloaded | 108,936 bytes | 5 | 395.0 ms | 440.8 ms |
| Clean and render with model unloaded | 1,117,818 bytes | 5 | 4,442.5 ms | 4,655.0 ms |

These rows describe the preceding executable and remain useful for comparing the prior run.

## Final desktop build timing

| Activity | Input | Samples | P50 | P95 or observed maximum |
|---|---:|---:|---:|---:|
| Launch with a new isolated WebView2 profile | N/A | 1 | 691.7 ms | One run |
| Clean and render, model unloaded | 918 bytes | 5 | 16.4 ms | 1,139.2 ms observed maximum |
| Clean and render, model unloaded | 10,710 bytes | 5 | 45.2 ms | 60.3 ms |
| Clean and render, model unloaded | 108,936 bytes | 5 | 389.8 ms | 419.8 ms |
| Clean and render, model unloaded | 1,117,818 bytes | 5 | 4,359.6 ms | 4,530.0 ms |

The four size groups ran against the final diagnostic executable with networking disabled and no model loaded. Output hashes matched across all five runs at each size. The 918-byte group contains a cold outlier, so its maximum is more informative than a five-sample P95 estimate. The one launch observation is not a launch-latency distribution. Raw timings and executable identity are in `reports/evidence/v3-rc1-final-desktop-20261206/final-native-cleaning-20261206.json`.

The earlier 2026-12-05 native record also contains model-loaded-idle and concurrent-inference samples. Its JSON does not record the executable hash, so those values remain historical and are not attributed to the current executable.

| Historical activity | Input | Samples | P50 | Observed range |
|---|---:|---:|---:|---:|
| Clean and render with model loaded and idle | 108,936 bytes | 5 | 446.9 ms | 390.0 to 604.8 ms |
| Clean and render during real inference | 108,936 bytes | 3 | 475.7 ms | 429.7 to 1,411.9 ms |

All three historical concurrent samples observed streamed inference deltas during cleanup. The source record is [`current-native-application-20261205.json`](evidence/v3-rc1-performance/current-native-application-20261205.json).

## Current executable, hash-linked measurements

Two fresh-profile Windows WebView2 runs used the current executable hash recorded above. Each collected five cleaning samples at 918 bytes, 10,710 bytes, 108,936 bytes, and 1,117,818 bytes, for ten samples per size. The table reports the median of the ten samples and the combined observed range.

| Activity | Input | Samples | Median | Observed range |
|---|---:|---:|---:|---:|
| Fresh-profile startup to source editor | N/A | 2 | 761.6 ms | 759.0–764.1 ms |
| Clean and render, model unloaded | 918 bytes | 10 | 14.9 ms | 8.0–1,266.1 ms |
| Clean and render, model unloaded | 10,710 bytes | 10 | 44.2 ms | 39.6–59.9 ms |
| Clean and render, model unloaded | 108,936 bytes | 10 | 484.65 ms | 365.7–622.6 ms |
| Clean and render, model unloaded | 1,117,818 bytes | 10 | 5,857.35 ms | 5,023.2–7,105.6 ms |

Text entry to frame remained at 14.0, 14.05, 11.45, and 12.6 ms respectively at those four input sizes. Per-size cleaned-output hashes matched across both runs. Raw measurements are in `reports/evidence/v3-rc1-validation-20261206-r21/native-application-r21.json` and `native-application-r22.json`; hash provenance is in `native-provenance-r21.json` and `native-provenance-r22.json`.

An additional current-executable WebView2 task check passed built-in structured-text cleanup, AI Writing pointer and keyboard resizing with draft retention at 1280×720 and 390×844, and Prompt Studio template creation, version save, and reload persistence. It did not load a model or run AI inference. Evidence and screenshots are in `reports/evidence/v3-rc1-native-non-ai-20261206/`.

## DOCX conversion

Five round trips processed 102,530 bytes of Markdown with 433 headings and 17 tables. DOCX export P50 was 1,492.688 ms with a 1,540.222 ms observed P95. DOCX import back to Markdown P50 was 747.361 ms with a 789.336 ms observed P95. The 46,487-byte DOCX output hash was stable across runs, and the restored document retained all 433 headings and 17 tables. Sampled peak RSS was 90.3 MiB. The raw record is [`document-roundtrip-20261205.json`](evidence/v3-rc1-performance/document-roundtrip-20261205.json).

## Local inference

Offline CPU generation completed for Qwen 3.5 2B and 4B. Recorded model startup was 4,592.58 ms and 6,957.43 ms. Single generation samples were 1,236.75 ms and 2,510.90 ms, respectively. These are targeted single-operation measurements rather than latency distributions. Network access was disabled.

## Profiling and interpretation

The candidate source profile records `clean_text`, table consolidation, table cell cleanup, math span scanning, and document parsing among the major cumulative costs for the mixed input. The source changes also avoid repeated per-character scan work in several paths. The matched stable and candidate hashes confirm output parity for the benchmarked text shapes. The current native data measures the built UI and Python engine together, so it is reported separately from Python source timings.

## Limits

The r21 1 MB cleaning point and the r34 current-binary non-inference UI flows are measured on their respective executable hashes. Display-scale coverage, sustained memory growth, inference latency on the current executable, and installer-linked performance remain open. Neither native run loaded a model. A model download attempt on an earlier current-candidate executable reported a network failure. Earlier targeted Qwen timings do not establish model quality or inference behavior on the current executable. The grouped Python GUI process still exits after assertions, while the isolated module runner passed 40/40 in r35. Chromium passed 19 current browser end-to-end tests, while Firefox and WebKit execution remain open.

## 2026-12-07 r33 native task measurement

The current Release no-bundle executable was version 3.0.0-rc.1, size 15,536,640 bytes, SHA-256 b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc. In a serial isolated WebView2 run, startup was 964 ms, structured cleanup and rendering was 2,327 ms, AI Writing divider resize was 1,266 ms, and Prompt Studio preview, save, and reopen was 4,022 ms. These are single end-to-end observations. No model was loaded. Clipboard copy and paste failed, with native clipboard preflight also failing outside the application. The raw acceptance record is reports/evidence/v3-rc1-validation-20261207-r33/native-non-ai/native-non-ai-acceptance.json.

## 2026-12-07 r34 Release measurements

The current Release executable retained SHA-256 `b569ddca83fed5ba7b37d4490afe6de5e8b8388589beeed1d3f853a5650768fc`. A fresh isolated WebView2 profile completed a cleaning-only run with five repeats at each size. Startup was 716.8 ms in one observation. The cleanup P50 and highest of five samples were as follows.

| Input bytes | Cleanup P50 | Highest sample | Editor paste event to next frame P50 | Output hashes |
|---:|---:|---:|---:|---|
| 918 | 13.5 ms | 1,091.4 ms | 7.3 ms | Stable across 5 runs |
| 10,710 | 48.8 ms | 59.2 ms | 5.3 ms | Stable across 5 runs |
| 108,936 | 439.7 ms | 499.6 ms | 7.1 ms | Stable across 5 runs |
| 1,117,818 | 4,914.6 ms | 5,283.7 ms | 25.8 ms | Stable across 5 runs |

The 918-byte group contains one cold outlier. These five-run measurements do not establish a performance change against the earlier executable because the earlier sample used a different executable hash. Chromium CPU sampling ran during synthetic paste-event insertion. The samples did not isolate a dominant application function or capture the Python sidecar's CPU. The run did not measure memory or model-loaded work. Raw data and the summary are `reports/evidence/v3-rc1-validation-20261207-r34/performance/cleaning-only-rerun-20261207/candidate-native-application.json` and `performance-summary-cleaning-only-r34.json`.

The measurement helper exited 0 in cleaning-only mode. Current-binary model loading and inference were not run because no local GGUF model was found. No source performance optimization was made during this takeover. Existing source-level comparisons and their output-parity results remain in the earlier sections of this report.

## 2026-12-07 r35 review

No product source or performance code changed in r35, so the r34 Release run remains the latest current-binary performance measurement. It provides one startup observation and five cleanup samples for each of four input sizes. It did not measure memory, model-loaded inference, or a matched performance baseline. No performance improvement is claimed from this series.
