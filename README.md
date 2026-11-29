<p align="center">
  <img src="docs/assets/banner.svg" alt="mathmod — Mathematical models of dynamical systems in Python" width="100%">
</p>

Every model is a small class that only defines its equations. Solving, plotting and saving results are shared, so a new model is a few lines of code.

| Model | Variables | What it shows |
|---|---|---|
| **Lorenz** | x, y, z | Deterministic chaos and the butterfly-shaped strange attractor |
| **Lotka–Volterra** | prey, predators | Predator–prey population cycles |

More models are planned. See [Roadmap](#roadmap).

---

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12.

```bash
git clone https://github.com/KosmicByte/mathmod.git
cd mathmod
uv sync
uv run python src/models.py
```

This runs every model in `models.py`, prints the final state of each, and saves a plot of each one to `results/`.

```
Lorenz          final state: [ ... ]
LotkaVolterra   final state: [15.021  3.359]
```

---

## Usage

```python
from models import Lorenz, LotkaVolterra

# Default parameters
t, y = Lorenz().simulate([8, 8, 8], (0, 40))

# Custom parameters
lv = LotkaVolterra(params={"alpha": 1.0, "beta": 0.1, "delta": 0.075, "gamma": 1.5})
t, y = lv.simulate([10, 5], (0, 50))

prey, predators = y        # y has one row per variable
```

`simulate()` returns:
- `t`: an array of time points
- `y`: an array of shape `(n_variables, n_points)`

---

## Project structure

```
mathmod/
├── src/
│   ├── models.py     # all models + the MathematicalModel base class
│   ├── solver.py     # numerical solver (scipy solve_ivp)
│   ├── vis.py        # time-series and phase-portrait plots (2D / 3D)
│   └── utils.py      # result filenames
├── tests/
├── docs/
│   ├── math.md           # the equations and their analysis
│   └── architecture.md   # how the code fits together
├── results/          # generated plots (git-ignored)
├── pyproject.toml
└── uv.lock
```

- [docs/math.md](docs/math.md) covers the mathematics behind each model.
- [docs/architecture.md](docs/architecture.md) covers how the code is organised and how to extend it.

---

## Adding a model

In `src/models.py`:

```python
@dataclass
class MyModel(MathematicalModel):
    state_names = ("u", "v")
    params: dict = field(default_factory=lambda: {"a": 1.0, "b": 0.5})

    def derivatives(self, t, state):
        u, v = state
        p = self.params
        return [p["a"] * u - u * v,
                u * v - p["b"] * v]
```

Then add it to the `runs` list at the bottom of the file. Solving, plotting and saving work automatically.

---

## Roadmap

- [ ] SIR epidemic model
- [ ] Damped / driven pendulum
- [ ] Van der Pol oscillator
- [ ] Rössler attractor
- [ ] Alternative solvers (Euler, RK4) for comparison
- [ ] Log-space solver for stiff Lotka–Volterra parameters
- [ ] Animated phase portraits

---

## License

See [LICENSE](LICENSE).
