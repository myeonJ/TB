import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.ticker import MaxNLocator, FuncFormatter


DATA_PATH = "path/to/age_sex.csv" 
OUTPUT_DIR = DATA_PATH.parent / "figure_outputs"
YEAR = 2023

MEASURES = [
    ("Incidence", "(A)"),
    ("Deaths",    "(B)"),
]

AGES = [
    "<5 years", "5-14 years", "15-49 years",
    "50-69 years", "70+ years"
]

AGE_LABELS = [
    "<5 years", "5–14 years", "15–49 years",
    "50–69 years", "≥70 years"
]

ASEAN = "Association of Southeast Asian Nations"

LOCATIONS = [
    ASEAN,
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
    "Viet Nam"
]

LABELS = {
    ASEAN: "ASEAN",
    "Lao People's Democratic Republic": "Lao People's\nDemocratic Republic",
}

SEX_STYLE = {
    "Both":   {"color": "#769E83", "offset": 0.25},
    "Male":   {"color": "#3b73b9", "offset": 0.00},
    "Female": {"color": "#cc6f93", "offset": -0.25}
}

BAR_HEIGHT = 0.22
FS_TITLE  = 20   
FS_YTICK  = 16  
FS_XTICK  = 15  
FS_LEGEND = 20   
FS_PANEL  = 30   


plt.rcParams.update({
    "font.family": "Arial",
    "font.size": 14,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.unicode_minus": False,
    "svg.fonttype": "none",
    "pdf.fonttype": 42
})


raw = pd.read_csv(DATA_PATH, encoding="utf-8-sig")


def load_measure(measure):
    df = raw.loc[
        raw["measure_name"].eq(measure)
        & raw["metric_name"].eq("Rate")
        & raw["year"].eq(YEAR)
        & raw["location_name"].isin(LOCATIONS)
        & raw["age_name"].isin(AGES)
        & raw["sex_name"].isin(SEX_STYLE),
        ["location_name", "age_name", "sex_name",
         "val", "lower", "upper"]
    ].copy()

    keys = ["location_name", "age_name", "sex_name"]
    expected = len(LOCATIONS) * len(AGES) * len(SEX_STYLE)

    if len(df) != expected or df.duplicated(keys).any():
        raise ValueError(
            f"[{measure}] Data mismatch: {len(df)} rows, expected {expected}"
        )
    if df[["val", "lower", "upper"]].isna().any().any():
        raise ValueError(f"[{measure}] Missing values in val/lower/upper")
    if not (
        (0 <= df["lower"])
        & (df["lower"] <= df["val"])
        & (df["val"] <= df["upper"])
    ).all():
        raise ValueError(f"[{measure}] Invalid uncertainty interval values")
    return df


DATA = {m: load_measure(m) for m, _ in MEASURES}



def make_formatter(xmax):
    if xmax < 5:
        return FuncFormatter(lambda v, pos: f"{v:,.1f}")
    return FuncFormatter(lambda v, pos: f"{v:,.0f}")


def draw_panel(ax, panel, loc, show_ylabels):
    age_positions = np.arange(len(AGES))[::-1]

    for y in age_positions:
        ax.axhline(y, color="#EBEBEB", linewidth=0.8, zorder=0)

    for sex, style in SEX_STYLE.items():
        sub = (
            panel.loc[panel["sex_name"].eq(sex)]
            .set_index("age_name")
            .loc[AGES]
        )
        val = sub["val"].to_numpy(dtype=float)
        lower = sub["lower"].to_numpy(dtype=float)
        upper = sub["upper"].to_numpy(dtype=float)
        ypos = age_positions + style["offset"]

        ax.barh(
            ypos, val, height=BAR_HEIGHT,
            color=style["color"], alpha=0.90,
            edgecolor="none", zorder=2
        )
        ax.errorbar(
            val, ypos,
            xerr=np.vstack((val - lower, upper - val)),
            fmt="none", ecolor="#3A3A3A",
            elinewidth=1.2, capsize=3, capthick=1.2,
            zorder=4
        )

    ax.set_title(
        LABELS.get(loc, loc),
        fontsize=FS_TITLE, fontweight="bold", pad=10
    )

    ax.set_yticks(age_positions)
    ax.set_yticklabels(AGE_LABELS if show_ylabels else [])
    ax.set_ylim(-0.56, 4.56)

    xmax = panel["upper"].max() * 1.08
    ax.set_xlim(0, xmax)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=4, min_n_ticks=3))
    ax.xaxis.set_major_formatter(make_formatter(xmax))

    ax.tick_params(axis="y", labelsize=FS_YTICK, length=0, pad=6)
    ax.tick_params(axis="x", labelsize=FS_XTICK, length=4)

    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#999999")
    ax.grid(axis="x", color="#A9A9A9", linestyle="--",
            linewidth=0.65, alpha=0.4)
    ax.set_axisbelow(True)

SHOW_YLABELS_ALL = True


def draw_figure():
    fig = plt.figure(figsize=(34, 20), facecolor="white")

    outer = fig.add_gridspec(
        1, 2,
        left=0.055, right=0.99, top=0.93, bottom=0.10,
        wspace=0.10           
    )

    for i, (measure, tag) in enumerate(MEASURES):
        inner = outer[i].subgridspec(
            4, 3,
            wspace=0.55 if SHOW_YLABELS_ALL else 0.18,
            hspace=0.62
        )
        df = DATA[measure]

        for k, loc in enumerate(LOCATIONS):
            r, c = divmod(k, 3)
            ax = fig.add_subplot(inner[r, c])
            draw_panel(
                ax, df.loc[df["location_name"].eq(loc)], loc,
                show_ylabels=SHOW_YLABELS_ALL or c == 0
            )

        # (A) / (B) label at top-left of each block
        bbox = outer[i].get_position(fig)
        fig.text(
            bbox.x0 - 0.045, 0.985, tag,
            fontsize=FS_PANEL, fontweight="bold",
            ha="left", va="top"
        )

    handles = [
        Patch(facecolor=s["color"], label=sex)
        for sex, s in SEX_STYLE.items()
    ]
    fig.legend(
        handles=handles, loc="lower center",
        bbox_to_anchor=(0.5, 0.025), ncol=3,
        frameon=False, fontsize=FS_LEGEND,
        columnspacing=3.0, handlelength=2.2, handleheight=1.2,
        borderaxespad=0
    )
    return fig


# ================================
# 8. Save and show
# ================================
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
fig = draw_figure()

output = OUTPUT_DIR / f"Figure4_TB_Incidence_Deaths_{YEAR}_BarPlot_95UI"

fig.savefig(str(output) + ".png", dpi=350, facecolor="white")
fig.savefig(str(output) + ".svg", facecolor="white")
fig.savefig(str(output) + ".pdf", facecolor="white")

for m, _ in MEASURES:
    print(f"{m}: {len(DATA[m])} rows / {len(LOCATIONS)} panels")
print(f"Saved: {output}")

plt.show()
plt.close(fig)
