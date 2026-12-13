"""Вигляд маленької частини графіка"""

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from display import DARK_GREEN, MOSS_GREEN, BEIGE, MIDNIGHT_GREEN

def show_graph(inf, pairs, count, algorithm_name):
    """Візуалізація графа сумісності та знайденого паросполучення."""
    recipients = list(inf)[:count]
    donors = []
    for r in recipients:
        for d in inf[r]:
            if d not in donors:
                donors.append(d)
    matched = {(r, d) for r, d, _ in pairs}
    positions_r = {}
    positions_d = {}
    for i, r in enumerate(recipients):
        positions_r[r] = (0, -i)
    for i, d in enumerate(donors):
        positions_d[d] = (1, -i)
    fig, ax = plt.subplots(figsize=(8, 6))
    fig.patch.set_facecolor(DARK_GREEN)
    ax.set_facecolor(DARK_GREEN)
    for r in recipients:
        for d in inf[r]:
            x1, y1 = positions_r[r]
            x2, y2 = positions_d[d]
            ax.plot([x1, x2], [y1, y2],
                    color=MOSS_GREEN, linewidth=1, alpha=0.3)
    for r, d in matched:
        if r in positions_r and d in positions_d:
            x1, y1 = positions_r[r]
            x2, y2 = positions_d[d]
            ax.plot([x1, x2], [y1, y2],
                    color=BEIGE, linewidth=3)
    for i, r in enumerate(recipients):
        x, y = positions_r[r]
        ax.scatter(x, y, s=1200, color=MIDNIGHT_GREEN, zorder=3)
        ax.text(x, y, f"R{i+1}", color=BEIGE,
                ha="center", va="center", zorder=4)
    for i, d in enumerate(donors):
        x, y = positions_d[d]
        ax.scatter(x, y, s=1200, color=MOSS_GREEN, zorder=3)
        ax.text(x, y, f"D{i+1}", color=DARK_GREEN,
                ha="center", va="center", zorder=4)
    ax.set_title(f"HLA Donor Matching — {algorithm_name}", color=BEIGE)
    ax.set_xlim(-0.3, 1.3)
    ax.axis("off")
    legend_elements = [
        Line2D([0], [0], color=MOSS_GREEN, linewidth=1,
               alpha=0.5, label="Допустимі пари"),
        Line2D([0], [0], color=BEIGE, linewidth=3,
               label="Знайдене паросполучення"),
        Line2D([0], [0], marker="o", linestyle="none",
               color=MIDNIGHT_GREEN, markersize=10,
               label="Реципієнти"),
        Line2D([0], [0], marker="o", linestyle="none",
               color=MOSS_GREEN, markersize=10,
               label="Донори")
    ]
    ax.legend(handles=legend_elements,
              loc="upper center",
              bbox_to_anchor=(0.5, -0.05),
              ncol=2,
              facecolor=DARK_GREEN,
              edgecolor=MOSS_GREEN,
              labelcolor=BEIGE)

    plt.tight_layout()
    plt.show()
