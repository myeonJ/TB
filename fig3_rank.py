import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from matplotlib.lines import Line2D


plt.rcParams["font.family"] = "Arial"
plt.rcParams["font.size"] = 12
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["ps.fonttype"] = 42


DATA_DIR = Path("path/to/data") 

INCIDENCE_FILE = DATA_DIR / "incidence_rank.csv"
MORTALITY_FILE = DATA_DIR / "mortality_rank.csv"


OUTPUT_DIR = Path("figure_outputs") 


location_order = [94216, 66, 10, 11, 12, 13, 15, 16, 69, 18, 19, 20]
location_labels = [
    "ASEAN",
    "Brunei Darussalam",
    "Cambodia",
    "Indonesia",
    "Lao People's Democratic Republic",
    "Malaysia",
    "Myanmar",
    "Philippines",
    "Singapore",
    "Thailand",
    "Timor-Leste",
    "Viet Nam",
]

location_map = dict(zip(location_order, location_labels))


def make_rank_figure(
    input_file,
    x_label,
    output_file,
    target_cause_id=297,
):
    df = pd.read_csv(input_file)

    df = df[
        df["location_id"].isin(location_order)
        & df["year"].isin([1990, 2023])
    ].copy()

    df["location"] = df["location_id"].map(location_map)
    df["rank"] = pd.to_numeric(df["rank"], errors="coerce")

    plot_df = df[df["cause_id"] == target_cause_id].copy()


    pivot = plot_df.pivot_table(
        index="location",
        columns="year",
        values="rank",
        aggfunc="first",
    ).reset_index()

    pivot["location"] = pd.Categorical(
        pivot["location"],
        categories=location_labels,
        ordered=True,
    )
    pivot = pivot.sort_values("location").reset_index(drop=True)

    pivot[1990] = pivot[1990].astype(int)
    pivot[2023] = pivot[2023].astype(int)


    pivot["change"] = pivot[1990] - pivot[2023]


    max_rank = int(df["rank"].max())


    xticks = [1] + list(range(10, max_rank, 10))
    if max_rank not in xticks:
        xticks.append(max_rank)


    fig, ax = plt.subplots(figsize=(9.5, 5.6))
    y = np.arange(len(pivot))

    grad = np.linspace(0, 1, 500).reshape(1, -1)
    ax.imshow(
        grad,
        extent=[1, max_rank, -0.5, len(pivot) - 0.5],
        aspect="auto",
        cmap="viridis",
        alpha=0.25,
        zorder=0,
    )

    for i, row in pivot.iterrows():
        ax.plot(
            [row[1990], row[2023]],
            [i, i],
            color="black",
            linewidth=1,
            zorder=2,
        )


    ax.scatter(
        pivot[1990],
        y,
        s=30,
        facecolors="white",
        edgecolors="black",
        zorder=3,
    )


    ax.scatter(
        pivot[2023],
        y,
        s=30,
        color="black",
        zorder=4,
    )


    for i, row in pivot.iterrows():
        change = int(row["change"])
        rank_2023 = int(row[2023])

        if change > 0:
            text = f"+{change}"
            x_text = rank_2023 - 4
            ha = "right"
        elif change < 0:
            text = f"{change}"
            x_text = rank_2023 + 4
            ha = "left"
        else:
            text = "0"
            x_text = rank_2023 + 4
            ha = "left"

        if x_text < 1:
            x_text = rank_2023 + 4
            ha = "left"
        elif x_text > max_rank:
            x_text = rank_2023 - 4
            ha = "right"

        ax.text(
            x_text,
            i,
            text,
            va="center",
            ha=ha,
            fontsize=12,
        )

    ax.set_yticks(y)
    ax.set_yticklabels(pivot["location"])
    ax.invert_yaxis()


    ax.set_xticks(xticks)
    ax.set_xlim(1, max_rank)
    ax.set_xlabel(x_label)
    ax.grid(axis="x", linestyle="-", alpha=0.15)


    legend_elements = [
        Line2D(
            [0], [0],
            marker="o",
            color="none",
            markerfacecolor="white",
            markeredgecolor="black",
            markersize=6,
            label="1990",
        ),
        Line2D(
            [0], [0],
            marker="o",
            color="none",
            markerfacecolor="black",
            markeredgecolor="black",
            markersize=6,
            label="2023",
        ),
    ]

    ax.legend(
        handles=legend_elements,
        frameon=False,
        loc="upper left",
        bbox_to_anchor=(0.0, 1.08),
        ncol=2,
    )

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()

    output_path = OUTPUT_DIR / output_file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=500, bbox_inches="tight")

    plt.show()
    plt.close(fig)


make_rank_figure(
    input_file=INCIDENCE_FILE,
    x_label="Incidence rank",
    output_file="incidence_level3_rank.png",
)


make_rank_figure(
    input_file=MORTALITY_FILE,
    x_label="Mortality rank",
    output_file="mortality_level3_rank.png",
)