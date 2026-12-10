# Milestone 4 Changelog

This shared file records responses to peer-review and TA feedback. Each reviewer section identifies the responsible teammate and feedback source. Each feedback item describes the change and links to supporting evidence.

Team members should replace the placeholders in their sections with their reviewer’s feedback, their changes, and evidence links.

## Peer review: @ArunarkSingh

**Responsible teammate:** Teeba Obaid  
**Feedback source:** [Original review](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/27#issuecomment-7532432460)

### Comment 1: Figure 13 interpretation

- **Feedback:** Clarify how overlapping predictors and the sex-by-class interaction affect coefficient interpretation.
- **Change:** Added discussion of coefficient sensitivity, joint interpretation of predictors, and the limits of causal interpretation.
- **Evidence:** [PR #79](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/79).

### Comment 2: Inline numerical report results

- **Feedback:** Manually typed results could become outdated when the analysis changes.
- **Change:** Loaded saved results and development data in a setup chunk before the Summary. Replaced numerical results and passenger counts with inline Python expressions and updated the published HTML.
- **Evidence:** [PR #80](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/80). The report rendered successfully in Docker, and the displayed results were checked.

### Comment 3: Unused R paths in the Docker workflow

- **Feedback:** The Docker publishing workflow included unused R file paths.
- **Change:** Removed `renv.lock`, `.Rprofile`, and `renv/activate.R` from the push path filter.
- **Evidence:** [PR #81](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/81). The diff contained the three intended removals and passed the whitespace check.

## Peer review: @rksab

**Responsible teammate:** Jaylon Huang  
**Feedback source:** [Original review](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/27#issuecomment-7535899160)

### Comment 1: Duplicate output tables in `results/tables/`

- **Feedback:** `scripts/clean_validate_split.py` and `scripts/eda.py` both wrote overlapping summary tables under different filenames (`train_head.csv`, `train_describe.csv`, `missing_summary.csv`, `processed_dtypes.csv` vs. the versions read by the report).
- **Change:** Removed the four duplicate table writes from `scripts/clean_validate_split.py` (keeping the three `imputation_*.csv` tables used by the report), updated `PREPROCESS_OUTPUTS` in `Makefile`, updated `tests/test_clean_validate_split.py` to assert the four duplicate files are no longer created, and deleted the four redundant CSVs from `results/tables/`.
- **Evidence:** [Issue #84](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/issues/84), commit [`43255c0`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/commit/43255c05ef8d1d465da2637b730e039384987a88). Verified all 49 `pytest` tests pass and `black --check` reports no formatting issues.

### Comment 2: Unnamed reporting contact in `CODE_OF_CONDUCT.md`

- **Feedback:** `CODE_OF_CONDUCT.md` instructed readers to report concerns to "a designated Group 39 representative" without naming the representative or giving a private contact method.
- **Change:** Named Rakshit Kapoor as the designated Group 39 representative and specified direct messaging on the DSCI 522 course Slack as the private reporting channel, with other Group 39 members and the DSCI 522 instructional team listed as fallback contacts.
- **Evidence:** [Issue #84](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/issues/84), commit [`c63c822`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/commit/c63c822a3df8e9a6c51174d3562b0a64fb676153).

### Comment 3: Conflicting license attribution line in `LICENSE.md`

- **Feedback:** Line 5 of `LICENSE.md` stated that the entire repository was licensed under CC BY-NC-ND 4.0, which contradicted the MIT License applied to the software code.
- **Change:** Narrowed the CC BY-NC-ND 4.0 attribution line in `LICENSE.md` so it applies explicitly to the analysis report and other non-code content, and clarified that software code is licensed separately under the MIT License below.
- **Evidence:** [Issue #84](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/issues/84), commit [`edfb38a`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/commit/edfb38a0e8e33777a0d625bbff3cfc684d24fe62).

## Peer review: [Reviewer 3 username]

**Responsible teammate:** [Name]  
**Feedback source:** [Add the original review link]

### Comment 1: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.

### Comment 2: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.

### Comment 3: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.

## Peer review: [Reviewer 4 username]

**Responsible teammate:** [Name]  
**Feedback source:** [Add the original review link]

### Comment 1: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.

### Comment 2: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.

### Comment 3: [Short title]

- **Feedback:** [Describe the reviewer’s comment.]
- **Change:** Pending.
- **Evidence:** Pending.