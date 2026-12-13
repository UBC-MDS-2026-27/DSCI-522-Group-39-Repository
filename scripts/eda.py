"""Create the Titanic EDA figures, tables, and selected-feature list."""

import os
import sys
import warnings
from pathlib import Path

import click
from matplotlib import MatplotlibDeprecationWarning
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.feature_selection import mutual_info_classif

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from src.select_top_features import select_top_features
from src.summarize_missingness import summarize_missingness
from src.summarize_survival import summarize_survival
from src.validate_eda_inputs import validate_eda_inputs

SEED = 522
BLUE, ORANGE, GREY = "#0072B2", "#D55E00", "#999999"
OUTCOME_COLORS = {"Survived": BLUE, "Did not survive": ORANGE}

FEATURES = [
    "Pclass",
    "Sex_female",
    "Age",
    "SibSp",
    "Parch",
    "Fare",
    "FareLog",
    "FamilySize",
    "IsAlone",
    "HasCabin",
    "AgeMissing",
    "Embarked_C",
    "Embarked_Q",
    "Embarked_S",
    "Title_Master",
    "Title_Miss",
    "Title_Mr",
    "Title_Mrs",
    "Title_Rare",
]
RAW_REQUIRED = [
    "Survived",
    "Pclass",
    "Sex",
    "Age",
    "SibSp",
    "Parch",
    "Fare",
    "Cabin",
    "Embarked",
    "Name",
]
CANDIDATES = [
    "Sex_female",
    "Pclass",
    "HasCabin",
    "FareLog",
    "IsAlone",
    "Embarked_C",
    "Age",
    "Parch",
    "FamilySize",
    "SibSp",
    "AgeMissing",
]
LABELS = {
    "Survived": "Survived",
    "Pclass": "Passenger class",
    "Sex_female": "Female",
    "Age": "Age",
    "SibSp": "Siblings/spouses",
    "Parch": "Parents/children",
    "FareLog": "Fare (log)",
    "FamilySize": "Family size",
    "IsAlone": "Travelling alone",
    "HasCabin": "Cabin recorded",
    "AgeMissing": "Age missing",
    "Embarked_C": "Boarded Cherbourg",
    "Embarked_Q": "Boarded Queenstown",
    "Embarked_S": "Boarded Southampton",
    "Title_Master": "Title: Master",
    "Title_Miss": "Title: Miss",
    "Title_Mr": "Title: Mr",
    "Title_Mrs": "Title: Mrs",
    "Title_Rare": "Title: Rare",
}


def add_eda_features(data):
    """Add features used in the report that do not learn values from data."""
    data = data.copy()
    title = data["Name"].str.extract(r" ([A-Za-z]+)\.", expand=False)
    title = title.replace({"Mlle": "Miss", "Ms": "Miss", "Mme": "Mrs"})
    data["Title"] = title.where(title.isin(["Mr", "Mrs", "Miss", "Master"]), "Rare")
    data["FamilySize"] = data["SibSp"] + data["Parch"] + 1
    data["IsAlone"] = (data["FamilySize"] == 1).astype(int)
    data["HasCabin"] = data["Cabin"].notna().astype(int)
    data["AgeMissing"] = data["Age"].isna().astype(int)
    data["Outcome"] = data["Survived"].map({0: "Did not survive", 1: "Survived"})
    return data


def survival_bars(ax, data, column, overall, order=None, labels=None, xlabel=""):
    """Plot survival rate and sample size for each category."""
    summary = summarize_survival(data, column, order=order)
    names = labels or [str(value) for value in summary.index]
    bars = ax.bar(names, summary["mean"] * 100, color=BLUE)
    for bar, row in zip(bars, summary.itertuples()):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            row.mean * 100 + 1.5,
            f"{row.mean:.0%}\n(n={row.size})",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    ax.axhline(
        overall * 100,
        color="grey",
        linestyle="--",
        linewidth=1,
        label=f"Overall survival ({overall:.0%})",
    )
    ax.set(
        xlabel=xlabel,
        ylabel="Survival rate (%)",
        ylim=(0, 115),
        yticks=range(0, 101, 20),
    )
    ax.legend(loc="upper right", fontsize=7, frameon=False)


def save_plot(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=300, bbox_inches="tight")
    plt.close(fig)


def make_figures(train, kaggle_test, processed, figures_dir, seed):
    """Generate the eleven figures corresponding to the existing QMD report."""
    sns.set_theme(style="whitegrid")
    plt.rcParams.update({"figure.dpi": 110, "axes.titlesize": 12, "axes.labelsize": 10})
    eda = add_eda_features(train)
    overall = train["Survived"].mean()

    # Figure 1: target distribution.
    counts = eda["Outcome"].value_counts().reindex(["Did not survive", "Survived"])
    fig, ax = plt.subplots(figsize=(5.5, 3.6))
    bars = ax.bar(counts.index, counts.values, color=[ORANGE, BLUE])
    for bar, count in zip(bars, counts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            count + 5,
            f"{count} ({count / counts.sum():.1%})",
            ha="center",
        )
    ax.set(
        title="Passenger survival in the development set",
        xlabel="Outcome",
        ylabel="Number of passengers",
        ylim=(0, counts.max() * 1.15),
    )
    save_plot(fig, figures_dir / "figure_01_target_distribution.png")

    # Figure 2: compare missing values in development and Kaggle test data.
    missing = summarize_missingness(train, kaggle_test)
    missing.round(1).to_csv(figures_dir.parent / "tables" / "missingness_summary.csv")
    plot_missing = missing[["Training: missing (%)", "Test: missing (%)"]].copy()
    plot_missing.columns = ["Development data", "Kaggle test data"]
    ax = plot_missing.iloc[::-1].plot.barh(
        figsize=(7.5, 3.6), color=[BLUE, GREY], width=0.75
    )
    ax.set(
        xlabel="Passengers with a missing value (%)",
        ylabel="Column",
        xlim=(0, 100),
        title="Missing values by column",
    )
    for bars in ax.containers:
        ax.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=8)
    ax.legend(title="Data")
    save_plot(ax.figure, figures_dir / "figure_02_missing_values.png")

    # Figure 3: survival by whether age and cabin were recorded.
    flags = train.assign(
        AgeKnown=train["Age"].notna(), CabinKnown=train["Cabin"].notna()
    )
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for ax, col, title in zip(
        axes, ["AgeKnown", "CabinKnown"], ["Age recorded?", "Cabin recorded?"]
    ):
        survival_bars(ax, flags, col, overall, [False, True], ["No", "Yes"], title)
        ax.set_title(title)
    save_plot(fig, figures_dir / "figure_03_survival_by_missingness.png")

    # Figure 4: sex, passenger class, and their combination.
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))
    survival_bars(
        axes[0], eda, "Sex", overall, ["female", "male"], ["Female", "Male"], "Sex"
    )
    survival_bars(
        axes[1],
        eda,
        "Pclass",
        overall,
        [1, 2, 3],
        ["First", "Second", "Third"],
        "Passenger class",
    )
    by_sex_class = (
        eda.groupby(["Pclass", "Sex"], observed=True)["Survived"].mean().unstack() * 100
    )
    by_sex_class.index = ["First", "Second", "Third"]
    by_sex_class[["female", "male"]].plot.bar(
        ax=axes[2], color=[BLUE, ORANGE], rot=0, width=0.75
    )
    axes[2].set(
        title="Sex and class together",
        xlabel="Passenger class",
        ylabel="Survival rate (%)",
        ylim=(0, 112),
    )
    axes[2].legend(["Female", "Male"], title="Sex")
    for bars in axes[2].containers:
        axes[2].bar_label(bars, fmt="%.0f%%", padding=2, fontsize=8)
    fig.suptitle("Survival by sex and passenger class")
    save_plot(fig, figures_dir / "figure_04_sex_and_class.png")

    # Figure 5: age distribution and survival by age group.
    known_age = eda.dropna(subset=["Age"]).copy()
    known_age["AgeGroup"] = pd.cut(
        known_age["Age"],
        [0, 12, 18, 35, 60, 100],
        labels=["0-12", "13-18", "19-35", "36-60", "61+"],
    )
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    sns.kdeplot(
        data=known_age,
        x="Age",
        hue="Outcome",
        palette=OUTCOME_COLORS,
        fill=True,
        common_norm=False,
        alpha=0.4,
        ax=axes[0],
        clip=(0, 85),
    )
    axes[0].set(title="Age distribution", ylabel="Density")
    survival_bars(axes[1], known_age, "AgeGroup", overall, xlabel="Age group (years)")
    axes[1].set_title("Survival by age group")
    save_plot(fig, figures_dir / "figure_05_age_analysis.png")

    # Figure 6: fare distribution and fare within each passenger class.
    eda["FareLog"] = np.log1p(eda["Fare"])
    eda["Class"] = eda["Pclass"].map({1: "First", 2: "Second", 3: "Third"})
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    sns.histplot(
        data=eda,
        x="FareLog",
        hue="Outcome",
        palette=OUTCOME_COLORS,
        bins=30,
        element="step",
        stat="density",
        common_norm=False,
        alpha=0.35,
        ax=axes[0],
    )
    axes[0].set(
        title="Fare distribution",
        xlabel="Fare (log scale, log of 1 + pounds)",
        ylabel="Density",
    )
    # seaborn 0.13.2 uses a matplotlib option that matplotlib 3.11 deprecates.
    # The figure is not affected, so this one warning is ignored.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", MatplotlibDeprecationWarning)
        sns.boxplot(
            data=eda,
            x="Class",
            y="FareLog",
            hue="Outcome",
            palette=OUTCOME_COLORS,
            order=["First", "Second", "Third"],
            hue_order=["Did not survive", "Survived"],
            fliersize=2,
            ax=axes[1],
        )
    axes[1].set(
        title="Fare within each class",
        xlabel="Passenger class",
        ylabel="Fare (log scale, log of 1 + pounds)",
    )
    save_plot(fig, figures_dir / "figure_06_fare_analysis.png")

    # Figure 7: family size and travelling alone.
    eda["FamilyGroup"] = np.where(
        eda["FamilySize"] >= 5, "5+", eda["FamilySize"].astype(str)
    )
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    survival_bars(
        axes[0],
        eda,
        "FamilyGroup",
        overall,
        ["1", "2", "3", "4", "5+"],
        xlabel="Family size (passenger plus relatives)",
    )
    survival_bars(
        axes[1],
        eda,
        "IsAlone",
        overall,
        [1, 0],
        ["Alone", "With family"],
        "Travelling alone?",
    )
    axes[0].set_title("Survival by family size")
    axes[1].set_title("Survival by travelling alone")
    save_plot(fig, figures_dir / "figure_07_family_analysis.png")

    # Figure 8: survival by port and passenger-class mix by port.
    port_names = {"C": "Cherbourg", "Q": "Queenstown", "S": "Southampton"}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    survival_bars(
        axes[0],
        eda,
        "Embarked",
        overall,
        ["C", "Q", "S"],
        list(port_names.values()),
        "Port of boarding",
    )
    mix = (
        pd.crosstab(eda["Embarked"], eda["Pclass"], normalize="index").reindex(
            ["C", "Q", "S"]
        )
        * 100
    )
    mix.index, mix.columns = list(port_names.values()), [
        "First class",
        "Second class",
        "Third class",
    ]
    mix.plot.bar(stacked=True, ax=axes[1], rot=0, color=[BLUE, "#56B4E9", ORANGE])
    axes[1].set(
        title="Passenger class mix by port",
        xlabel="Port of boarding",
        ylabel="Share of passengers (%)",
    )
    axes[1].legend(title="Class")
    save_plot(fig, figures_dir / "figure_08_port_analysis.png")

    # Figure 9: survival by title and cabin recording within class.
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    survival_bars(
        axes[0],
        eda,
        "Title",
        overall,
        ["Master", "Miss", "Mr", "Mrs", "Rare"],
        xlabel="Title in passenger name",
    )
    cabin = (
        eda.groupby(["Pclass", "HasCabin"], observed=True)["Survived"].mean().unstack()
        * 100
    )
    cabin.index, cabin.columns = ["First", "Second", "Third"], [
        "No cabin recorded",
        "Cabin recorded",
    ]
    cabin.plot.bar(ax=axes[1], color=[ORANGE, BLUE], rot=0, width=0.75)
    axes[1].set(
        title="Cabin recorded, by class",
        xlabel="Passenger class",
        ylabel="Survival rate (%)",
        ylim=(0, 112),
    )
    for bars in axes[1].containers:
        axes[1].bar_label(bars, fmt="%.0f%%", padding=2, fontsize=8)
    save_plot(fig, figures_dir / "figure_09_title_and_cabin.png")

    # Figure 10: correlations among survival and the processed candidate features.
    corr = processed[["Survived", *FEATURES]].corr()
    columns = list(LABELS)
    heat = corr.loc[columns, columns]
    mask = np.triu(np.ones_like(heat, dtype=bool), k=1)
    fig, ax = plt.subplots(figsize=(12, 9))
    # seaborn 0.13.2 calls a matplotlib function that will be deprecated.
    # The figure is not affected, so this one warning is ignored.
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", PendingDeprecationWarning)
        sns.heatmap(
            heat,
            mask=mask,
            annot=True,
            fmt=".2f",
            annot_kws={"size": 7},
            cmap="RdBu_r",
            center=0,
            vmin=-1,
            vmax=1,
            linewidths=0.4,
            linecolor="white",
            xticklabels=[LABELS[c] for c in columns],
            yticklabels=[LABELS[c] for c in columns],
            cbar_kws={"label": "Pearson correlation", "shrink": 0.8},
            ax=ax,
        )
    ax.set_title("Correlation between survival and candidate features")
    ax.tick_params(axis="x", rotation=45)
    ax.tick_params(axis="y", rotation=0)
    save_plot(fig, figures_dir / "figure_10_correlation_heatmap.png")

    # Figure 11: correlation ranking, redundancy check, and mutual information.
    target_corr = corr["Survived"].drop("Survived")
    selected, selection = select_top_features(
        corr, "Survived", CANDIDATES, labels=LABELS
    )
    selection = selection.rename(
        columns={"Correlation with target": "Correlation with survival"}
    )

    discrete = [feature not in ("Age", "Fare", "FareLog") for feature in FEATURES]
    mutual_info = pd.Series(
        mutual_info_classif(
            processed[FEATURES],
            processed["Survived"],
            random_state=seed,
            discrete_features=discrete,
        ),
        index=FEATURES,
    ).sort_values(ascending=False)

    corr_order = target_corr.abs().sort_values().index
    mi_order = mutual_info.sort_values().index
    fig, axes = plt.subplots(1, 2, figsize=(14, 7))
    for ax, order, values, title, xlabel in [
        (
            axes[0],
            corr_order,
            target_corr,
            "Correlation with survival",
            "Pearson correlation",
        ),
        (
            axes[1],
            mi_order,
            mutual_info,
            "Mutual information with survival",
            "Mutual information (nats)",
        ),
    ]:
        ax.barh(
            [LABELS.get(f, "Fare (raw)") for f in order],
            values[order],
            color=[BLUE if f in selected else "#B0B0B0" for f in order],
        )
        ax.set(title=title, xlabel=xlabel, ylabel="Feature")
        ax.legend(
            handles=[
                Patch(color=BLUE, label="Selected for modelling"),
                Patch(color="#B0B0B0", label="Not selected"),
            ],
            loc="lower right",
            fontsize=8,
        )
    save_plot(fig, figures_dir / "figure_11_feature_ranking.png")
    return missing, selection, selected, mutual_info


@click.command()
@click.option(
    "--train-path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Raw labelled development/training split.",
)
@click.option(
    "--kaggle-test-path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Original unlabelled Kaggle test.csv, used only for missingness comparison.",
)
@click.option(
    "--processed-train-path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Processed development split containing the modelling features.",
)
@click.option(
    "--output-dir",
    required=True,
    type=click.Path(file_okay=False, path_type=Path),
    help="Folder where figures/ and tables/ will be saved.",
)
@click.option(
    "--selected-features-path",
    required=True,
    type=click.Path(dir_okay=False, path_type=Path),
    help="File where selected feature names will be saved.",
)
@click.option(
    "--seed",
    default=SEED,
    show_default=True,
    type=int,
    help="Random seed for mutual-information feature ranking.",
)
def main(
    train_path,
    kaggle_test_path,
    processed_train_path,
    output_dir,
    selected_features_path,
    seed,
):
    """Generate EDA figures, summary tables, and selected feature names."""
    train = pd.read_csv(train_path)
    kaggle_test = pd.read_csv(kaggle_test_path)
    processed = pd.read_csv(processed_train_path)
    validate_eda_inputs(train, kaggle_test, processed, RAW_REQUIRED, FEATURES)

    figures_dir, tables_dir = output_dir / "figures", output_dir / "tables"
    figures_dir.mkdir(parents=True, exist_ok=True)
    tables_dir.mkdir(parents=True, exist_ok=True)
    selected_features_path.parent.mkdir(parents=True, exist_ok=True)

    train.head().to_csv(tables_dir / "training_head.csv", index=False)
    train.describe().T.round(2).to_csv(tables_dir / "training_summary.csv")
    _, selection, selected, mutual_info = make_figures(
        train, kaggle_test, processed, figures_dir, seed
    )
    selection.to_csv(tables_dir / "feature_selection.csv", index=False)
    mutual_info.rename("Mutual information").to_csv(
        tables_dir / "mutual_information_ranking.csv"
    )
    processed[FEATURES].dtypes.astype(str).rename("Data type").to_csv(
        tables_dir / "processed_feature_types.csv"
    )
    selected_features_path.write_text("\n".join(selected) + "\n", encoding="utf-8")

    click.echo(f"EDA completed. Figures: {figures_dir}; tables: {tables_dir}")
    click.echo(f"Selected features: {', '.join(selected)}")


if __name__ == "__main__":
    main()
