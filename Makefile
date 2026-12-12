RAW_DATA := data/raw/train.csv data/raw/test.csv

PREPROCESS_OUTPUTS := \
	data/processed/train_split.csv \
	data/processed/holdout_split.csv \
	data/processed/train_processed.csv \
	data/processed/holdout_processed.csv \
	data/processed/test_processed.csv \
	results/tables/imputation_age_by_title.csv \
	results/tables/imputation_fare_by_class.csv \
	results/tables/imputation_embarked_mode.csv

EDA_OUTPUTS := \
	data/processed/selected_features.txt \
	results/figures/figure_01_target_distribution.png \
	results/figures/figure_02_missing_values.png \
	results/figures/figure_03_survival_by_missingness.png \
	results/figures/figure_04_sex_and_class.png \
	results/figures/figure_05_age_analysis.png \
	results/figures/figure_06_fare_analysis.png \
	results/figures/figure_07_family_analysis.png \
	results/figures/figure_08_port_analysis.png \
	results/figures/figure_09_title_and_cabin.png \
	results/figures/figure_10_correlation_heatmap.png \
	results/figures/figure_11_feature_ranking.png \
	results/tables/training_head.csv \
	results/tables/training_summary.csv \
	results/tables/missingness_summary.csv \
	results/tables/feature_selection.csv \
	results/tables/mutual_information_ranking.csv \
	results/tables/processed_feature_types.csv

MODEL_OUTPUTS := \
	data/processed/test_predictions.csv \
	results/figures/out_of_fold_diagnostics.png \
	results/figures/model_coefficients.png \
	results/tables/cross_validation_metrics.csv \
	results/tables/cross_validation_fold_metrics.csv \
	results/tables/out_of_fold_predictions.csv \
	results/tables/out_of_fold_confusion_matrix.csv \
	results/tables/heldout_metrics.csv \
	results/tables/heldout_confusion_matrix.csv \
	results/tables/model_coefficients.csv \
	results/models/extended_logistic_regression.joblib

REPORT_OUTPUT := analysis/titanic-survival-prediction.html
REPORT_INPUTS := \
	analysis/titanic-survival-prediction.qmd \
	analysis/references.bib \
	_quarto.yml \
	$(PREPROCESS_OUTPUTS) \
	$(EDA_OUTPUTS) \
	$(MODEL_OUTPUTS)

.PHONY: all clean publish

# Run the full pipeline and publish the rendered report.
all: publish

# Download missing raw data while reusing the committed CSVs when present.
$(RAW_DATA) &: scripts/download_data.py src/parse_kaggle_url.py pyproject.toml uv.lock
	uv run python scripts/download_data.py \
		--input-url https://www.kaggle.com/competitions/titanic \
		--output-dir data/raw

# Validate, split, and preprocess the raw data and save the preprocessing tables.
$(PREPROCESS_OUTPUTS) &: $(RAW_DATA) scripts/clean_validate_split.py src/extract_title.py pyproject.toml uv.lock
	uv run python scripts/clean_validate_split.py \
		--raw-dir data/raw \
		--out-dir data/processed \
		--results-dir results \
		--test-size 0.30 \
		--seed 522

# Generate exploratory figures, summary tables, and selected features.
# Reruns when the data, the EDA script, or any of its src/ helpers change.
$(EDA_OUTPUTS) &: \
	data/processed/train_split.csv \
	data/processed/train_processed.csv \
	data/raw/test.csv \
	scripts/eda.py \
	src/select_top_features.py \
	src/summarize_missingness.py \
	src/summarize_survival.py \
	src/validate_eda_inputs.py \
	pyproject.toml \
	uv.lock
	uv run python scripts/eda.py \
		--train-path data/processed/train_split.csv \
		--kaggle-test-path data/raw/test.csv \
		--processed-train-path data/processed/train_processed.csv \
		--output-dir results \
		--selected-features-path data/processed/selected_features.txt \
		--seed 522

# Fit and evaluate the models, then save predictions, tables, figures, and model.
$(MODEL_OUTPUTS) &: \
	data/processed/train_split.csv \
	data/processed/train_processed.csv \
	data/processed/holdout_processed.csv \
	data/processed/test_processed.csv \
	data/processed/selected_features.txt \
	scripts/fit_evaluate_model.py \
	scripts/clean_validate_split.py \
	src/calculate_metrics.py \
	pyproject.toml \
	uv.lock
	uv run python scripts/fit_evaluate_model.py \
		--train-path data/processed/train_split.csv \
		--processed-train-path data/processed/train_processed.csv \
		--processed-holdout-path data/processed/holdout_processed.csv \
		--processed-test-path data/processed/test_processed.csv \
		--selected-features-path data/processed/selected_features.txt \
		--results-dir results \
		--predictions-path data/processed/test_predictions.csv \
		--model-path results/models/extended_logistic_regression.joblib \
		--n-splits 5 \
		--seed 522

# Render the report after all of its saved data and figure inputs are current.
$(REPORT_OUTPUT): $(REPORT_INPUTS)
	uv run quarto render

# Publish the rendered report without modifying the rest of docs/.
# Creates docs/ and docs/.nojekyll (needed by GitHub Pages) if they are missing.
docs/index.html: $(REPORT_OUTPUT)
	mkdir -p docs
	cp $(REPORT_OUTPUT) $@
	touch docs/.nojekyll

# Remove generated outputs while preserving docs/ and data/raw/.
clean:
	rm -rf data/processed results
	rm -f $(REPORT_OUTPUT)

# Ensure the published report is up to date.
publish: docs/index.html