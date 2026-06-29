# Technical Design: Multi-Source Candidate Data Transformer

## 1. Pipeline Breakdown
The transformer operates as a 6-step deterministic pipeline to convert messy multi-source inputs into a clean, canonical JSON profile:
1. **Detect & Load**: Identify file types (CSV, TXT, JSON) and parse raw bytes into dictionaries.
2. **Extract**: Source-specific extractors map raw fields (e.g., parsing regex from Recruiter Notes or mapping CSV columns) into a common `RawProfile` schema.
3. **Normalize**: Field-specific standardizers run on extracted values. E.g., phone numbers are stripped of non-digits and formatted to E.164. Skills are lowercased and stripped of whitespace (canonicalized).
4. **Merge & Confidence**: Consolidate `RawProfiles` from different sources for the same candidate. Conflict resolution applies source-weighted confidence scores to pick a "winner".
5. **Project-to-Output**: A runtime configuration reshapes the canonical record, dropping, remapping, or normalizing fields on the fly.
6. **Validate**: The final payload is validated against a JSON Schema to ensure structural correctness before being returned.

## 2. Canonical Output Schema & Normalized Formats
Our internal canonical schema is built around robustness and full provenance tracking:
* **Strings**: `candidate_id`, `full_name`, `headline`
* **Lists**: `emails` (lowercased), `phones` (E.164: e.g., `+14155552671`), `skills` (canonicalized, e.g., `react.js` -> `react`), `experience`, `education`
* **Objects**: `location`, `links`
* **Provenance**: List of `{ field, source, method }` indicating the origin of every merged field.
* **Overall Confidence**: Average of individual field confidences (0.0 to 1.0).

## 3. Merge / Conflict-Resolution Policy
When multiple sources provide the same field (e.g., both CSV and ATS provide a phone number):
1. **Source Weights**: Sources are assigned trust scores. For instance, ATS JSON (0.9) > Recruiter CSV (0.8) > Recruiter Notes (0.5).
2. **Match Keys**: We group profiles belonging to the same candidate using `email` or `candidate_id` as primary keys.
3. **Winner Selection**: The value from the source with the highest trust score is selected.
4. **Lists Handling**: For arrays like `skills` or `experience`, we take the union, deduplicating by canonical name or title+company. We aggregate confidence scores and list all sources in the provenance array.

## 4. Runtime Custom-Output Config
The projector layer runs *after* merging. It takes a JSON config:
* **Subset & Rename**: Uses the `from` key to fetch data from the internal canonical schema (supporting dotted paths and list indices like `emails[0]`), mapping it to the output `path`.
* **Normalization**: Applies per-field normalization functions at runtime (e.g., `"normalize": "E164"`).
* **Missing Value Handling**: A global `on_missing` strategy dictates whether missing paths return `null`, are `omit`ted from the output, or throw an `error`.

## 5. Edge Cases & Handling
1. **Conflicting Confidences / Ties**: If two sources have the exact same trust score for a field, we prefer the most recently updated source. (For the assignment, we fallback to a deterministic alphabetical source-name sort if timestamps are unavailable).
2. **Malformed Missing Config Values**: A missing source doesn't crash; the extractor yields empty fields. If the runtime config specifies an `error` on missing, the record fails gracefully with a logged explanation.
3. **Scale (Memory Constraints)**: To handle thousands of candidates, the CLI processes profiles in a streaming fashion (e.g., line-by-line or chunked loading), merging incrementally rather than loading all raw sources into memory simultaneously.
*Deliberately descoped*: Real-time webhooks or advanced NLP entity extraction. We rely on simple heuristics/regex for unstructured text to fit the timeline.
