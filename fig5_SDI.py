import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress

plt.rcParams["font.family"] = "Arial"
plt.rcParams["font.size"] = 11
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["ps.fonttype"] = 42
plt.rcParams["axes.unicode_minus"] = False


incidence_file = "path/to/incidence_total.csv"   
mortality_file = "path/to/death_total.csv"     
save_dir = "path/to/output"                     


iso3_map = {
    "Brunei Darussalam": "BRN", "Indonesia": "IDN", "Cambodia": "KHM",
    "Lao People's Democratic Republic": "LAO", "Myanmar": "MMR", "Malaysia": "MYS",
    "Philippines": "PHL", "Singapore": "SGP", "Thailand": "THA", "Viet Nam": "VNM",
    "Timor-Leste": "TLS",
}

color_map = {
    "BRN": "#318dce", "IDN": "#e45f5f", "KHM": "#8ecae6", "LAO": "#e6aaaa",
    "MMR": "#45a13f", "MYS": "#9bd58a", "PHL": "#AF3CAB", "SGP": "#f2b701",
    "THA": "#c67c2a", "VNM": "#d96bb3", "TLS": "#7b6fd0",
}

label_offsets = {
    "BRN": (10, 0),
    "SGP": (10, 14),
    "LAO": (-12, 0),
    "MYS": (0, -18),
    "TLS": (10, 8),
}

def load_data(file_path):
    df = pd.read_csv(file_path)
    df["iso3"] = df["location_name"].map(iso3_map)
    df = df[df["iso3"].isin(iso3_map.values())].copy()
    for col in ["haq", "sdi", "rate", "count"]:
        df[col] = pd.to_numeric(df[col].astype(str).str.replace(",", ""), errors="coerce")
    return df.dropna(subset=["haq", "sdi", "rate", "count"])


def make_bubble_scaler(counts, min_size=180, max_size=2200):
    # Bubble area proportional to sqrt(count)
    lo, hi = np.sqrt(counts.min()), np.sqrt(counts.max())
    return lambda v: min_size + (np.sqrt(np.asarray(v, float)) - lo) * (max_size - min_size) / (hi - lo)


def draw_bubble(file_path, outcome, ylim, legend_values, legend_size_range, file_name):
    df = load_data(file_path)
    scale = make_bubble_scaler(df["count"])
    legend_scale = make_bubble_scaler(df["count"], *legend_size_range)

    fig, (ax_sdi, ax_haq) = plt.subplots(1, 2, figsize=(22, 8.5), sharey=True)

    for ax, x_col, x_label in [(ax_sdi, "sdi", "SDI"), (ax_haq, "haq", "HAQ")]:

        
        ax.scatter(df[x_col], df["rate"], s=scale(df["count"]), c=df["iso3"].map(color_map),
                   edgecolors="black", linewidths=1.2, alpha=0.78, zorder=3)

        
        for _, row in df.iterrows():
            iso, x, y = row["iso3"], row[x_col], row["rate"]
            if iso in label_offsets:
                dx, dy = label_offsets[iso]
                ax.annotate(iso, xy=(x, y), xytext=(dx, dy), textcoords="offset points",
                            ha="left" if dx > 0 else ("right" if dx < 0 else "center"),
                            va="bottom" if dy > 0 else ("top" if dy < 0 else "center"),
                            fontsize=11, fontweight="bold", zorder=4,
                            arrowprops=dict(arrowstyle="-", color="gray", lw=1.0,
                                            shrinkA=0, shrinkB=4))
            else:
                ax.text(x, y, iso, ha="center", va="center",
                        fontsize=11, fontweight="bold", zorder=4)

        
        if x_col == "sdi":
            ax.set_xlim(max(0, df["sdi"].min() - 0.05), min(1, df["sdi"].max() + 0.05))
        else:
            ax.set_xlim(max(0, np.floor(df["haq"].min() / 10) * 10 - 5),
                        np.ceil(df["haq"].max() / 10) * 10 + 5)
        ax.set_ylim(*ylim(df["rate"]))
        ax.set_xlabel(x_label, fontsize=15)
        ax.set_ylabel(f"Age-standardized {outcome.lower()} rate per 100,000", fontsize=16)
        ax.tick_params(labelsize=13)
        ax.grid(True, color="black", alpha=0.15, linewidth=0.8)
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_linewidth(1.1)

        
        reg = linregress(df[x_col], df["rate"])
        x_line = np.linspace(*ax.get_xlim(), 200)
        ax.plot(x_line, reg.intercept + reg.slope * x_line,
                color="#c7c7c7", linestyle="--", linewidth=1.3, zorder=2)

        p_text = "p < 0.001" if reg.pvalue < 0.001 else f"p = {reg.pvalue:.3f}"
        ax.text(0.96, 0.52, f"β = {reg.slope:.2f}\n{p_text}", transform=ax.transAxes,
                ha="right", va="center", fontsize=13, zorder=5,
                bbox=dict(boxstyle="square,pad=0.4", facecolor="white",
                          edgecolor="#cfcfcf", alpha=0.9))

    
    handles = [plt.scatter([], [], s=legend_scale([v])[0], facecolor="lightgray",
                           edgecolor="#4d4d4d", linewidth=1.0) for v in legend_values]
    leg = fig.legend(handles, [f"{v:,} cases" for v in legend_values],
                     title=f"{outcome} count", loc="center left", bbox_to_anchor=(0.85, 0.55),
                     fancybox=False, labelspacing=2.6, borderpad=1.8, handletextpad=1.2,
                     fontsize=13, title_fontsize=13)
    leg.get_frame().set_edgecolor("#cfcfcf")

    fig.subplots_adjust(left=0.07, right=0.82, bottom=0.12, top=0.95, wspace=0.28)
    fig.savefig(f"{save_dir}/{file_name}", dpi=600, bbox_inches="tight")
    plt.show()


draw_bubble(
    incidence_file, "Incidence",
    ylim=lambda r: (max(0, r.min() - 30), r.max() + 50),
    legend_values=[10, 100, 1000, 10000],
    legend_size_range=(180, 2200),
    file_name="bubble_incidence_SDI_HAQ.png",
)


draw_bubble(
    mortality_file, "Mortality",
    ylim=lambda r: (-2, r.max() + 3),   
    legend_values=[50, 500, 5000, 50000],
    legend_size_range=(90, 1400),
    file_name="bubble_mortality_SDI_HAQ.png",
)