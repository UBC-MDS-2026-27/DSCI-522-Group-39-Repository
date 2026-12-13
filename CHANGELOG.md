# Milestone 4 Changelog

This shared file records responses to peer-review and TA feedback. Each section identifies the responsible teammate and feedback source, describes the change, and links to supporting evidence.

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

## Peer review: @hephzibahadeniji

**Responsible teammate:** Tahir Hussain Tahir Hussain  
**Feedback source:** [Original review](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/27#issuecomment-7533590391)

### Comment 1: Author affiliations

- **Feedback:** Include each author's affiliation beside their name.
- **Change:** Changed the `author` field in `analysis/titanic-survival-prediction.qmd` to list each author with the affiliation "Master of Data Science, University of British Columbia", and re-rendered the report.
- **Evidence:** [Issue #93](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/issues/93), commit [`16742ba`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/94/changes/16742ba62f20feee134f4bb40559762ceb4e0f70).

### Comment 2: Importance of the research question

- **Feedback:** Explain the importance of the research question and who could benefit from the analysis.
- **Change:** Added a paragraph to the Introduction explaining why the question matters and who could benefit (historians and social scientists, students and practitioners, and planners of evacuations).
- **Evidence:** [Issue #93](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/issues/93), commit [`16742ba`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/94/changes/16742ba62f20feee134f4bb40559762ceb4e0f70).

### Comment 3: Figure 13 for non-technical readers

- **Feedback:** The coefficient plot (Figure 13) could be better interpreted or explained for non-technical audiences.
- **Change:** Added a plain-language "How to read Figure 13" paragraph explaining bar colour, direction, and length, and naming the three largest effects from the saved coefficients table.
- **Evidence:** [Issue #93](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/issues/93), commit [`16742ba`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/94/changes/16742ba62f20feee134f4bb40559762ceb4e0f70).

### Comment 4: DOI for McKinney (2010)

- **Feedback:** Include the DOI or a link for the reference McKinney, Wes. 2010.
- **Change:** Added the DOI field to the `mckinney2010` entry in `analysis/references.bib`.
- **Evidence:** [Issue #93](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/issues/93), commit [`88e5740`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/94/changes/88e5740b8e9c78c67af6378229fe6a37c21b3bcd).

### Comment 5: Contact email in `CONTRIBUTING.md`

- **Feedback:** Include a contact email in `CONTRIBUTING.md` for new contributors looking for support.
- **Change:** Added a "Getting Help" section to `CONTRIBUTING.md`. The group has no shared email, so it lists GitHub Issues and a direct message to any of the four Group 39 members on the DSCI 522 course Slack as the support channels.
- **Evidence:** [Issue #93](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/issues/93), commit [`093e794`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/94/changes/093e7949c38b13fd2834fbe311e0b73093b3e08d).

## Peer review: @Priyankasodhi

**Responsible teammate:** Rakshit Kapoor  
**Feedback source:** [Original review](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/27#issuecomment-7534424874)

### Comment 1: Age and survival nonlinearity

- **Feedback:** Consider modelling the nonlinear relationship between age and survival using age groups or spline terms.
- **Change:** Compared continuous, quadratic, age-bin, and cubic-spline representations with the existing cross-validation procedure. The nonlinear representations did not improve mean CV accuracy or held-out performance; continuous age was retained, and the report now explains why and records the exploratory comparison.
- **Evidence:** [PR #95](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/95), commit [`4690bfb`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/commit/4690bfb7d240f3e88c7380b568f874091cbfe72b) (`analysis/titanic-survival-prediction.qmd`).

### Comment 2: Cross-validation variability

- **Feedback:** Discuss the extended model's higher cross-validation accuracy standard deviation and the fact that it did not outperform the five-feature model in every fold.
- **Change:** Added the five-feature and extended accuracy standard deviations, named the lower-performing fold(s), and cautioned that the mean improvement may not be stable across partitions.
- **Evidence:** [PR #95](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/95), commit [`4690bfb`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/commit/4690bfb7d240f3e88c7380b568f874091cbfe72b) (`analysis/titanic-survival-prediction.qmd`).

### Comment 3: Validation-test assertions

- **Feedback:** Strengthen negative validation tests by asserting the expected validation failure rather than only a non-zero exit code, and test unsupported file extensions.
- **Change:** Added specific output assertions for raw-data validation failures and training-split validation failures, plus a direct unsupported-extension test using `load_csv_checked`.
- **Evidence:** [PR #95](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/pull/95), commit [`4690bfb`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/commit/4690bfb7d240f3e88c7380b568f874091cbfe72b) (`tests/test_clean_validate_split.py`; all 13 validation tests pass).

## TA feedback (Milestone 2)

**Responsible teammate:** Jaylon Huang  
**Feedback source:** Milestone 2 Gradescope TA rubric feedback

### Comment 1: Table captions, numbering, and in-text references

- **Feedback:** Not all tables had captions and table numbers referred to in-text.
- **Change:** Converted all 14 tables and all 13 figures in `analysis/titanic-survival-prediction.qmd` to Quarto cross-references (`#tbl-...` / `#fig-...`) with descriptive captions and automatic numbering, added in-text `@tbl-...` / `@fig-...` references for every table and figure (including the previously unnumbered EDA summary table and split multi-table groups), hid all code in `_quarto.yml` (`echo: false`, removed `code-fold: true`), and republished `docs/index.html`.
- **Evidence:** Commit [`e382417`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/commit/e382417fd824baea269e9a4824ab9e9d2b443199). Verified zero unresolved cross-references, zero visible code blocks, and all 81 `pytest` tests passing.

### Comment 2: Repository name relevance

- **Feedback:** Repository name (`DSCI-522-Group-39-Repository`) is not relevant to the topic of the project.
- **Change:** Retained the existing repository name rather than renaming it late in the term so previously submitted peer-review links, Gradescope release URLs, GitHub Pages paths, and the automated Docker Hub image name (`tahir1710/dsci-522-group-39-repository` derived from `github.event.repository.name`) remain intact without risking broken links or CI image mismatches.
- **Evidence:** Documented team decision in [Issue #67](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/issues/67).

## TA feedback (Milestone 3)

**Responsible teammate:** Jaylon Huang  
**Feedback source:** Milestone 3 Gradescope TA rubric feedback

### Comment 1: Input and output path CLI options used default values

- **Feedback:** Input and output paths in pipeline scripts were given default path values instead of being required command-line arguments.
- **Change:** Replaced `default=` path values with `required=True` for all input and output path options in `scripts/clean_validate_split.py` (`--raw-dir`, `--out-dir`, `--results-dir`) and `scripts/fit_evaluate_model.py` (`--train-path`, `--processed-train-path`, `--processed-holdout-path`, `--processed-test-path`, `--selected-features-path`, `--results-dir`, `--predictions-path`, `--model-path`), matching `scripts/download_data.py` and `scripts/eda.py`.
- **Evidence:** Commit [`d92724b`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/commit/d92724b2ac0c1858b1e7f9784de9102f89fe0771). Verified all 81 `pytest` tests pass.

### Comment 2: Python code style (`black`)

- **Feedback:** Some Python files did not follow `black` style formatting.
- **Change:** Formatted the remaining three non-conforming files (`scripts/eda.py`, `tests/test_eda.py`, and `tests/test_fit_evaluate_model.py`) with `black`.
- **Evidence:** Commit [`3e3b60d`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/commit/3e3b60d2bb4cc20809823ef7680c7360fc94a4e0). Verified `black --check scripts/ src/ tests/` passes across all 23 Python files.

### Comment 3: Date missing from rendered HTML report

- **Feedback:** The rendered HTML report did not display a date.
- **Change:** Added `date: today` to the YAML frontmatter of `analysis/titanic-survival-prediction.qmd`, re-rendered `analysis/titanic-survival-prediction.html`, and republished `docs/index.html`.
- **Evidence:** Commit [`d6f07cf`](https://github.com/UBC-MDS-2026-27/DSCI-522-Group-39-Repository/commit/d6f07cf4b2994421358568194740c53a85b3c8a5). Verified rendered HTML includes `<p class="date">December 13, 2026</p>` with zero visible code blocks and zero unresolved cross-references.
