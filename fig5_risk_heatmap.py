from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.cm import ScalarMappable
from matplotlib import font_manager



DATA_PATH = "path/to/risk_factor.csv" 

if not DATA_PATH.is_file():
    candidates = [Path.cwd() / "risk factor.csv"]
    if "__file__" in globals():
        candidates.insert(0, Path(__file__).resolve().parent / "risk factor.csv")
    for candidate in candidates:
        if candidate.is_file():
            DATA_PATH = candidate
            break

if not DATA_PATH.is_file():
    raise FileNotFoundError(f"Cannot find risk factor.csv: {DATA_PATH}")

OUTPUT_DIR = DATA_PATH.parent / "figure_risk_outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

YEAR = 2023
MEASURE = "Deaths"
METRIC = "Rate"
AGE = "Age-standardized"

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

LOCATION_LABELS = [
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
    "Viet Nam"
]

SEXES = ["Both", "Male", "Female"]


EXCLUDE_RISKS = [
    "Low physical activity",
    "Dietary risks",
    "High body-mass index"
]
N_RISKS = 3

# Rank 1 (highest) -> Rank 3 (lowest)
RANK_COLORS = [
    "#e4c2d8",
    "#dcdceb",
    "#c3d9ee"
]

cmap = ListedColormap(RANK_COLORS)
norm = BoundaryNorm(np.arange(0.5, N_RISKS + 1.5, 1), ncolors=N_RISKS)

available_fonts = {font.name for font in font_manager.fontManager.ttflist}
plt.rcParams.update({
    "font.family": "Arial" if "Arial" in available_fonts else "DejaVu Sans",
    "font.size": 11,
    "axes.unicode_minus": False,
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
})

df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")

for col in ["location_name", "sex_name", "rei_name", "measure_name", "metric_name", "age_name"]:
    df[col] = df[col].astype(str).str.strip()

for col in ["val", "lower", "upper"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

keep = (
    df["location_name"].isin(LOCATIONS)
    & df["sex_name"].isin(SEXES)
    & df["measure_name"].eq(MEASURE)
    & df["metric_name"].eq(METRIC)
    & df["age_name"].eq(AGE)
    & df["year"].eq(YEAR)
)

df = df.loc[
    keep,
    ["location_name", "sex_name", "rei_name", "val", "lower", "upper"]
].copy()

missing_excl = set(EXCLUDE_RISKS) - set(df["rei_name"])
if missing_excl:
    raise ValueError(f"Risk names to exclude not found in data: {missing_excl}")

df = df[~df["rei_name"].isin(EXCLUDE_RISKS)].copy()

if df.empty or df[["val", "lower", "upper"]].isna().any().any():
    raise ValueError("Data not found or missing val/lower/upper")

if not ((0 <= df["lower"]) & (df["lower"] <= df["val"]) & (df["val"] <= df["upper"])).all():
    raise ValueError("Invalid 95% UI ranges")

if df.duplicated(["location_name", "sex_name", "rei_name"]).any():
    raise ValueError("Duplicate risk factor observations")

asean_both = df[
    (df["location_name"] == ASEAN) &
    (df["sex_name"] == "Both")
]

risk_order = (
    asean_both
    .sort_values("val", ascending=False)["rei_name"]
    .tolist()
)

assert len(risk_order) == N_RISKS and len(set(risk_order)) == N_RISKS, risk_order

expected_n = len(LOCATIONS) * len(SEXES) * len(risk_order)
if len(df) != expected_n:
    raise ValueError(f"Expected {expected_n} observations, found {len(df)}")


def format_triplet(v, lo, hi):
    return f"{v:.2f}", f"({lo:.2f}–{hi:.2f})"


fig, axes = plt.subplots(3, 1, figsize=(23.0, 12.0), facecolor="white")

for idx, (sex, ax) in enumerate(zip(SEXES, axes)):
    subset = df[df["sex_name"] == sex]

    value_pivot = (
        subset.pivot(index="rei_name", columns="location_name", values="val")
        .reindex(index=risk_order, columns=LOCATIONS)
        .round(2)
    )

    lower_pivot = (
        subset.pivot(index="rei_name", columns="location_name", values="lower")
        .reindex(index=risk_order, columns=LOCATIONS)
        .round(2)
    )

    upper_pivot = (
        subset.pivot(index="rei_name", columns="location_name", values="upper")
        .reindex(index=risk_order, columns=LOCATIONS)
        .round(2)
    )

    if value_pivot.isna().any().any() or lower_pivot.isna().any().any() or upper_pivot.isna().any().any():
        raise ValueError(f"Missing data in {sex} panel")

    rank_pivot = value_pivot.rank(axis=0, ascending=False, method="min")

    ax.imshow(
        rank_pivot.to_numpy(),
        cmap=cmap,
        norm=norm,
        aspect="auto",
        interpolation="nearest"
    )

    for r in range(len(risk_order)):
        for c in range(len(LOCATIONS)):
            value, ui = format_triplet(
                value_pivot.iat[r, c],
                lower_pivot.iat[r, c],
                upper_pivot.iat[r, c]
            )
            ax.text(
                c, r - 0.15, value,
                ha="center", va="center",
                fontsize=13,
                fontweight="semibold",
                color="#202020"
            )
            ax.text(
                c, r + 0.21, ui,
                ha="center", va="center",
                fontsize=12,
                color="#363636"
            )

    ax.set_title(sex, fontsize=18, fontweight="bold", pad=10)
    ax.set_yticks(range(len(risk_order)), risk_order, fontsize=14.5)
    ax.tick_params(axis="both", which="major", length=0, pad=6)

    if idx == len(SEXES) - 1:
        ax.set_xticks(range(len(LOCATIONS)), LOCATION_LABELS)
        ax.tick_params(axis="x", labelsize=13)
        plt.setp(
            ax.get_xticklabels(),
            rotation=30,
            ha="right",
            rotation_mode="anchor"
        )
    else:
        ax.set_xticks(range(len(LOCATIONS)), [])

    ax.set_xticks(np.arange(-0.5, len(LOCATIONS), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(risk_order), 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.3)
    ax.tick_params(axis="both", which="minor", length=0)

    for spine in ax.spines.values():
        spine.set_visible(False)


fig.subplots_adjust(
    left=0.15,
    right=0.987,
    top=0.95,
    bottom=0.22,
    hspace=0.30
)

cax = fig.add_axes([0.42, 0.025, 0.16, 0.025])

cbar = fig.colorbar(
    ScalarMappable(norm=norm, cmap=cmap),
    cax=cax,
    orientation="horizontal",
    ticks=range(1, N_RISKS + 1),
    boundaries=np.arange(0.5, N_RISKS + 1.5, 1),
    spacing="uniform"
)

cbar.outline.set_visible(False)
cbar.ax.tick_params(labelsize=15, length=0, pad=4)
cbar.ax.set_title(
    f"Risk factor rank (1 = highest; {N_RISKS} = lowest)",
    fontsize=13.5,
    pad=8
)


fig.savefig(str(out) + ".png", dpi=250, facecolor="white")
fig.savefig(str(out) + ".svg", facecolor="white")

print("Saved:", out)
print("Records:", len(df), "| Risks:", risk_order)

plt.show()
plt.close(fig)