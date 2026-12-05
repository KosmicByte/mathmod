import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from mpl_toolkits.mplot3d.art3d import Line3DCollection

plt.style.use("default")
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "font.family": "sans-serif",
    "font.sans-serif": ["DejaVu Sans"],
    "font.size": 9,
    "axes.grid": False,
    "axes.labelsize": 12,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "grid.alpha": 0.3,
})

CMAP = "viridis"
COLORS = ["#4c72b0", "#dd8452", "#55a868", "#c44e52"]

def _segments(points):
    """Turn an (n_points, dims) array into line segments for a LineCollection."""
    pts = points.reshape(-1, 1, points.shape[1])
    return np.concatenate([pts[:-1], pts[1:]], axis=1)

# Define plotting function to be called in models.py
def plot_results(t, y, model_name, params, initial_state, t_span,
                 labels=None, save_path=None, dpi=300):
    n = y.shape[0]
    labels = labels or [f"var {i}" for i in range(n)]
    is_3d = n == 3

    fig = plt.figure(figsize=(14, 6.5), layout="constrained")
    ax1 = fig.add_subplot(1, 2, 1)
    ax2 = fig.add_subplot(1, 2, 2, projection="3d" if is_3d else None)

    # Left: every variable over time
    for i in range(n):
        ax1.plot(t, y[i], label=labels[i])
    ax1.set_title("Variables over time")
    ax1.set_xlabel("Time")
    ax1.set_ylabel("Value")
    ax1.legend()

    # Right: phase portrait (2D or 3D)
    ax2.plot(*y[:3], lw=0.8, color="tab:red")
    ax2.plot(*[[v] for v in y[:3, 0]], "o", color="black", label="Start")
    ax2.set_title("Phase portrait")
    ax2.set_xlabel(labels[0])
    ax2.set_ylabel(labels[1])
    if is_3d:
        ax2.set_zlabel(labels[2])
    ax2.legend()

    fig.suptitle(model_name, fontsize=15, fontweight="bold")


    if save_path:
        fig.savefig(save_path, dpi=dpi)
    plt.show()
