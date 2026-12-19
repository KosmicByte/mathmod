# Creating classes for multiple mathematical models
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path

from practice import practice01 as np

from solver import SOLVERS
from utils import make_filename
from vis import plot_results

# BASE CLASS
@dataclass
class MathematicalModel(ABC):
    state_names = ()
    params: dict = field(default_factory=dict)
    @abstractmethod
    def derivatives(self, t, state):
        """Return d(state)/dt. Each model writes its own equations here."""

    def simulate(self, initial_state, t_span, n_points=10_000, solver="odeint"):
        if solver not in SOLVERS:
            raise ValueError(f"Unknown solver '{solver}'. Choose from {list(SOLVERS)}")
        return SOLVERS[solver](self.derivatives, initial_state, t_span, n_points)

@dataclass
class Lorenz(MathematicalModel):
    state_names = ("x", "y", "z")
    params: dict = field(default_factory=lambda: {
        "sigma": 10, "rho": 28, "beta": 8 / 3})

    def derivatives(self, t, state):
        x, y, z = state
        p=self.params
        return [p["sigma"] * (y - x),
                x * (p["rho"] - z) - y,
                x * y - p["beta"] * z]

@dataclass
class LotkaVolterra(MathematicalModel):
    state_names = ("Prey", "Predators")
    params: dict = field(default_factory=lambda: {
        "alpha": 1.0, "beta": 0.1, "delta": 0.075, "gamma": 1.5})

    def derivatives(self, t, state):
        x, y = state
        p = self.params
        return [p["alpha"] * x - p["beta"] * x * y,
                p["delta"] * x * y - p["gamma"] * y]

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

if __name__ == "__main__":
    SOLVER = "odeint"  # "solve_ivp" or "euler" or "odeint"
    runs = [
        (Lorenz(),                          [8, 8, 8],        (0, 40)),
        (LotkaVolterra(),                   [10, 5],          (0, 50)),
    ]
    for model, y0, t_span in runs:
        t, y = model.simulate(y0, t_span, solver=SOLVER)
        name = f"{type(model).__name__}_{SOLVER}"

        filename = make_filename(name, model.params, y0, t_span)
        plot_results(t, y, name, model.params, y0, t_span,
                     labels=model.state_names,
                     save_path=RESULTS_DIR / filename)
        print(f"{name:15} final state: {np.round(y[:, -1], 3)}")

