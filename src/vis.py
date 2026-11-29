import matplotlib.pyplot as plt


# Define plotting function to be called in models.py
def plot_results(t, y, model_name, params, initial_state, t_span,
                 labels=None, save_path=None, dpi=150):
    n = y.shape[0]
    labels = labels or [f"var {i}" for i in range(n)]

    fig = plt.figure(figsize=(12, 5.5), layout="constrained")
    ax1 = fig.add_subplot(1, 2, 1)
    ax2 = fig.add_subplot(1, 2, 2, projection="3d" if n == 3 else None)

    # Left: every variable over time
    for i in range(n):
        ax1.plot(t, y[i], label=labels[i])
    ax1.set_title("Variables over time")
    ax1.set_xlabel("Time")
    ax1.set_ylabel("Value")
    ax1.legend()

    # Right: phase portrait (2D or 3D)
    ax2.plot(*y[:3], lw=0.8, color="tab:purple")
    ax2.plot(*[[v] for v in y[:3, 0]], "o", color="black", label="Start")
    ax2.set_title("Phase portrait")
    ax2.set_xlabel(labels[0])
    ax2.set_ylabel(labels[1])
    if n == 3:
        ax2.set_zlabel(labels[2])
    ax2.legend()

    fig.suptitle(model_name)

    # Info box: parameters, start, time span
    info = "\n".join(f"{k}={v:g}" for k, v in params.items())
    info += f"\nstart={list(initial_state)}\nt∈{t_span}"
    text = ax2.text2D if n == 3 else ax2.text
    text(0.98, 0.02, info, transform=ax2.transAxes, ha="right", va="bottom",
         fontsize=9, bbox=dict(boxstyle="round", facecolor="white", alpha=0.8))

    if save_path:
        fig.savefig(save_path, dpi=dpi)
    plt.show()