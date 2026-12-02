import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Patch


plt.rcParams["font.family"] = "Arial"
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["ps.fonttype"] = 42


incidence_1990 = [
    "Myanmar",
    "Timor-Leste",
    "Cambodia",
    "Lao People's Democratic Republic",
    "Indonesia",
    "ASEAN",
    "Philippines",
    "Viet Nam",
    "Thailand",
    "Malaysia",
    "Brunei Darussalam",
    "Singapore"
]

incidence_2023 = [
    "Timor-Leste",
    "Philippines",
    "Cambodia",
    "Myanmar",
    "ASEAN",
    "Indonesia",
    "Lao People's Democratic Republic",
    "Viet Nam",
    "Thailand",
    "Brunei Darussalam",
    "Malaysia",
    "Singapore"
]

mortality_1990 = [
    "Myanmar",
    "Timor-Leste",
    "Cambodia",
    "Lao People's Democratic Republic",
    "Indonesia",
    "ASEAN",
    "Viet Nam",
    "Philippines",
    "Thailand",
    "Malaysia",
    "Brunei Darussalam",
    "Singapore"
]

mortality_2023 = [
    "Timor-Leste",
    "Cambodia",
    "Myanmar",
    "Lao People's Democratic Republic",
    "Indonesia",
    "Philippines",
    "ASEAN",
    "Viet Nam",
    "Thailand",
    "Malaysia",
    "Brunei Darussalam",
    "Singapore"
]


COLOR_SAME = "#dfead7"
COLOR_DOWN = "#dff0f5"
COLOR_UP   = "#f6d7e6"
EDGE_COLOR = "#7f7f7f"
LINE_COLOR = "#4d4d4d"


def get_rank_dict(lst):
    return {name: i + 1 for i, name in enumerate(lst)}

def get_status(old_rank, new_rank):
    if new_rank < old_rank:
        return "up"
    elif new_rank > old_rank:
        return "down"
    else:
        return "same"

def get_color(status):
    return {
        "same": COLOR_SAME,
        "down": COLOR_DOWN,
        "up": COLOR_UP
    }[status]

def get_compressed_positions(rank_dict):
    items = [(name, rank) for name, rank in rank_dict.items() if name != "ASEAN"]
    items_sorted = sorted(items, key=lambda x: x[1])

    return {
        name: i
        for i, (name, _) in enumerate(items_sorted, start=1)
    }


def draw_panel(ax, r1990, r2023, panel_label):
    n_total = len(r1990)
    n_non_asean = n_total - 1

    d1990 = get_rank_dict(r1990)
    d2023 = get_rank_dict(r2023)

    pos1990 = get_compressed_positions(d1990)
    pos2023 = get_compressed_positions(d2023)

    xL, xR = 0, 2.0
    w, h = 1.3, 0.8

    asean_y = n_non_asean + 0.85
    title_y = n_non_asean + 2.5
    panel_y = n_non_asean + 2.6

    def y(name, year):
        if name == "ASEAN":
            return asean_y
        if year == 1990:
            return n_non_asean - pos1990[name]
        return n_non_asean - pos2023[name]

    ax.text(xL + w / 2, title_y, "1990",
            ha="center", va="center", fontsize=17)
    ax.text(xR + w / 2, title_y, "2023",
            ha="center", va="center", fontsize=17)
    ax.text(xL - 0.38, panel_y, panel_label,
            ha="left", va="center", fontsize=20, fontweight="bold")


    for name in r1990:
        if name == "ASEAN":
            continue

        y1 = y(name, 1990) + h / 2
        y2 = y(name, 2023) + h / 2

        linestyle = "-" if d1990[name] == d2023[name] else (0, (4, 3))

        ax.plot(
            [xL + w, xR],
            [y1, y2],
            color=LINE_COLOR,
            linewidth=1.4,
            linestyle=linestyle,
            zorder=1
        )


    left_draw_order = ["ASEAN"] + [
        name for name in r1990 if name != "ASEAN"
    ]

    for name in left_draw_order:
        color = get_color(get_status(d1990[name], d2023[name]))
        yy = y(name, 1990)

        ax.add_patch(Rectangle(
            (xL, yy), w, h,
            facecolor=color,
            edgecolor=EDGE_COLOR,
            linewidth=1.0,
            zorder=2
        ))

        ax.text(
            xL + 0.05, yy + h / 2,
            f"{d1990[name]}. {name}",
            ha="left", va="center",
            fontsize=12,
            zorder=3
        )


    right_draw_order = ["ASEAN"] + [
        name for name in r2023 if name != "ASEAN"
    ]

    for name in right_draw_order:
        color = get_color(get_status(d1990[name], d2023[name]))
        yy = y(name, 2023)

        ax.add_patch(Rectangle(
            (xR, yy), w, h,
            facecolor=color,
            edgecolor=EDGE_COLOR,
            linewidth=1.0,
            zorder=2
        ))

        ax.text(
            xR + 0.05, yy + h / 2,
            f"{d2023[name]}. {name}",
            ha="left", va="center",
            fontsize=12,
            zorder=3
        )

    ax.set_xlim(-0.35, 3.45)
    ax.set_ylim(-0.5, n_non_asean + 1.95)
    ax.axis("off")


fig, axes = plt.subplots(2, 1, figsize=(16, 11))

draw_panel(axes[0], incidence_1990, incidence_2023, "A")
draw_panel(axes[1], mortality_1990, mortality_2023, "B")

legend_handles = [
    Patch(
        facecolor=COLOR_SAME, edgecolor="#666666", linewidth=1.0,
        label="Rankings remain unchanged"
    ),
    Patch(
        facecolor=COLOR_DOWN, edgecolor="#666666", linewidth=1.0,
        label="Fall in the rankings"
    ),
    Patch(
        facecolor=COLOR_UP, edgecolor="#666666", linewidth=1.0,
        label="Move up in the rankings"
    )
]

fig.legend(
    handles=legend_handles,
    loc="lower center",
    ncol=3,
    frameon=False,
    bbox_to_anchor=(0.5, 0.02),
    fontsize=13
)

plt.subplots_adjust(hspace=0.35, bottom=0.12)


save_dir = "path/to/output"  


plt.savefig(
    save_dir + "/ranking_plot.png",
    dpi=600,
    bbox_inches="tight"
)

plt.show()