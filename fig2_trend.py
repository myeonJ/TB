import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MaxNLocator
import matplotlib.gridspec as gridspec

plt.rcParams["font.family"] = "Arial"
plt.rcParams["font.size"] = 11
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["ps.fonttype"] = 42


count_file = "path/to/trend_count.csv"   
rate_file = "path/to/trend_rate.csv"    
save_dir = "path/to/output"              


df_count_all = pd.read_csv(count_file)
df_rate_all = pd.read_csv(rate_file)

location_labels = {
    94216: "ASEAN",
    66: "Brunei Darussalam",
    10: "Cambodia",
    11: "Indonesia",
    12: "Lao People's Democratic Republic",
    13: "Malaysia",
    15: "Myanmar",
    16: "Philippines",
    69: "Singapore",
    18: "Thailand",
    19: "Timor-Leste",
    20: "Viet Nam",
}
location_order = list(location_labels)

count_color = "#b3b3b3"


def comma_formatter(x, pos):
    return f"{int(round(x)):,}"


def draw_trend(measure_id, rate_color, title, file_name):
    df_count = df_count_all[(df_count_all["measure_id"] == measure_id)
                            & (df_count_all["location_id"].isin(location_order))]
    df_rate = df_rate_all[(df_rate_all["measure_id"] == measure_id)
                          & (df_rate_all["location_id"].isin(location_order))]

    fig = plt.figure(figsize=(11, 11))
    gs = gridspec.GridSpec(4, 3, wspace=0.50, hspace=0.35)

    for i, loc in enumerate(location_order):
        r, c = divmod(i, 3)
        ax = fig.add_subplot(gs[r, c])

        r_df = df_rate[df_rate["location_id"] == loc].sort_values("year")
        c_df = df_count[df_count["location_id"] == loc].sort_values("year")


        rate_min, rate_max = r_df["lower"].min(), r_df["upper"].max()
        rate_pad = (rate_max - rate_min) * 0.15 if rate_max > rate_min else max(rate_max * 0.15, 1)
        rate_ymin, rate_ymax = 0, rate_max + rate_pad

        count_min, count_max = c_df["lower"].min(), c_df["upper"].max()
        count_pad = (count_max - count_min) * 0.15 if count_max > count_min else max(count_max * 0.15, 1)
        count_ymin, count_ymax = max(0, count_min - count_pad), count_max + count_pad


        ax.fill_between(r_df["year"], r_df["lower"], r_df["upper"], color=rate_color, alpha=0.2)
        ax.plot(r_df["year"], r_df["val"], color=rate_color, lw=2)
        ax.set_ylim(rate_ymin, rate_ymax)


        ax2 = ax.twinx()
        ax2.fill_between(c_df["year"], c_df["lower"], c_df["upper"], color=count_color, alpha=0.35)
        ax2.plot(c_df["year"], c_df["val"], color=count_color, lw=1.5, linestyle=(0, (2, 2)))
        ax2.set_ylim(count_ymin, count_ymax)

        ax.set_title(location_labels[loc], fontsize=12)


        ax.set_xlim(r_df["year"].min(), r_df["year"].max())
        ax.set_xticks([1990, 2000, 2010, 2020])
        if r != 3:
            ax.set_xticklabels([])
        else:
            ax.tick_params(axis="x", rotation=90)

        ax.set_yticks(np.linspace(rate_ymin, rate_ymax, 4))
        ax.yaxis.set_major_formatter(FuncFormatter(comma_formatter))
        ax2.yaxis.set_major_locator(MaxNLocator(nbins=4))
        ax2.yaxis.set_major_formatter(FuncFormatter(comma_formatter))

        if c == 0:
            ax.set_ylabel("Age-standardized rate\nper 100,000", fontsize=12)
        if c == 2:
            ax2.set_ylabel("Number", fontsize=12, rotation=270, labelpad=18)

    
        ax.spines[["top", "right"]].set_visible(False)
        ax2.spines["top"].set_visible(False)
        ax.spines["left"].set_bounds(rate_ymin, rate_ymax)
        ax2.spines["right"].set_bounds(count_ymin, count_ymax)

        ax.tick_params(axis="both", labelsize=9)
        ax2.tick_params(axis="y", labelsize=9)

    fig.legend(
        handles=[
            Line2D([0], [0], color=count_color, lw=1.5, linestyle=(0, (2, 2)), label="Count"),
            Line2D([0], [0], color=rate_color, lw=2, label="Rate"),
        ],
        loc="center left", bbox_to_anchor=(0.999, 0.13), frameon=False, fontsize=10,
    )

    plt.suptitle(title, fontsize=13, fontweight="bold", x=0.07, ha="left", y=0.97)
    plt.tight_layout(rect=[0, 0, 0.86, 0.96])

    os.makedirs(save_dir, exist_ok=True)
    plt.savefig(os.path.join(save_dir, file_name), dpi=600, bbox_inches="tight")
    plt.show()


draw_trend(6, "#41af54", "Age-standardized incidence rate and number",
           "age_standardized_incidence_rate_and_number.png")
draw_trend(1, "#ac5fc2", "Age-standardized mortality rate and number",
           "age_standardized_mortality_rate_and_number.png")