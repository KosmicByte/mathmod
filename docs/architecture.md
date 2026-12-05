# Architecture

This page explains how the code in `mathmod` is organised, how a simulation flows through it, and how to extend it.

## Design principle

**Each file has one job:**

| File        | Job                                    | Knows about specific models? |
|-------------|----------------------------------------|------------------------------|
| `models.py` | *What* to solve: the equations         | Yes, it holds all of them    |
| `solver.py` | *How* to solve: the numerical method   | No                           |
| `vis.py`    | *How to show* results: the plots       | No                           |
| `utils.py`  | *Where to save* results: the filenames | No                           |

Only `models.py` contains anything model-specific. The other three work for any model, so a new model needs no changes outside `models.py`.

---

## File layout

```
mathmod/
├── src/
│   ├── models.py
│   ├── solver.py
│   ├── vis.py
│   └── utils.py
├── tests/
├── docs/
│   ├── math.md
│   └── architecture.md
├── results/            # created automatically, git-ignored
├── pyproject.toml      # dependencies (managed by uv)
├── uv.lock             # pinned versions, never edit by hand
└── README.md
```

---

## Data flow

```mermaid
flowchart LR
    A[runs list<br/>model, y0, t_span] --> B[model.simulate]
    B --> C[solver.solve<br/>f = model.derivatives]
    C --> D[t, y]
    D --> E[utils.make_filename]
    D --> F[vis.plot_results]
    E --> F
    F --> G[results/*.png]
```

Step by step, for one entry in `runs`:

1. `model.simulate(y0, t_span)` is called.
2. `simulate()` hands the model's `derivatives` method to `solve()`.
3. `solve()` runs `scipy.integrate.solve_ivp` and returns `t` and `y`.
4. `make_filename()` builds a unique name from the model name, parameters, initial state and time span.
5. `plot_results()` draws the time series and the phase portrait, then saves them to `results/`.

---

## `models.py`

### The base class

```python
@dataclass
class MathematicalModel(ABC):
    state_names = ()
    params: dict = field(default_factory=dict)

    @abstractmethod
    def derivatives(self, t, state): ...

    def simulate(self, initial_state, t_span, n_points=10_000):
        return solve(self.derivatives, initial_state, t_span, n_points)
```

| Part                      | Purpose                                                                                                                                              |
|---------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------|
| `ABC` + `@abstractmethod` | Every subclass *must* define `derivatives()`. Forgetting it raises an error as soon as you create the model.                                         |
| `@dataclass`              | Generates `__init__`, so `Lorenz(params={...})` works without writing a constructor.                                                                 |
| `params`                  | The model's parameters as a dictionary.                                                                                                              |
| `state_names`             | Labels for plot legends and axes. It's a plain class attribute with no type annotation, so the dataclass doesn't treat it as a constructor argument. |
| `simulate()`              | Inherited by every model, so models never call the solver directly.                                                                                  |

### A model

```python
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
```

A model needs three things:
1. **`state_names`**: one label per variable.
2. **`params`**: the default parameter values.
3. **`derivatives(t, state)`**: returns $d(\text{state})/dt$, in the same order as `state`.

`params` uses `field(default_factory=lambda: {...})` because a dataclass can't take a mutable default like `params: dict = {...}` directly. Every instance would share the same dictionary, so Python raises an error.

`p = self.params` is just a short name to keep the equations readable.

### The entry point

The `if __name__ == "__main__":` block at the bottom runs every entry in `runs`. It only executes when `models.py` is run directly, not when it's imported.

---

## `solver.py`


All solvers share the same signature and return the same shape, so any model can use any solver:

```python
solver_fn(f, initial_state, t_span, n_points=10_000, ...) -> (t, y)
```

| Name       | Function                                    | Method                     |
|------------|---------------------------------------------|----------------------------|
| `"odeint"` | `solve_odeint()` → `scipy.integrate.odeint` | LSODA, adaptive (default)  |
| `"rk45"`   | `solve()` → `scipy.integrate.solve_ivp`     | Runge–Kutta 4(5), adaptive |


```python
def solve(f, initial_state, t_span, n_points=10_000, rtol=1e-9, atol=1e-12):
    t_eval = np.linspace(*t_span, n_points)
    sol = solve_ivp(f, t_span, initial_state, t_eval=t_eval, rtol=rtol, atol=atol)
    return sol.t, sol.y

def solve_odeint(f, initial_state, t_span, n_points=10_000, rtol=1e-9, atol=1e-12):
    t_eval = np.linspace(*t_span, n_points)
    sol = odeint(f, initial_state, t_eval, tfirst=True, rtol=rtol, atol=atol)
    
    return t_eval, sol.T


SOLVERS = {"solve_ivp": solve, "odeint": solve_odeint}
```

- `f` is any function with the signature `f(t, state) -> derivatives`. The solver has no idea which model it belongs to.
- Every solver returns `y` with shape `(n_variables, n_points)`, so it works the same for 2 or 3 variables.
- `odeint` normally expects `f(state, t)`. `tfirst=True` lets it accept the models' `f(t, state)` order, and `.T` flips its `(n_points, n_variables)` output to match the other solvers.
- `odeint` returns a plain array, not an object like `solve_ivp`, so there is no `sol.t` or `sol.y`.
- The scipy tolerances are much tighter than scipy's defaults. See [math.md](math.md#numerical-method) for why.
- `simulate(..., solver="name")` in `models.py` looks the solver up in `SOLVERS`. An unknown name raises a `ValueError` listing the valid options.

**Adding a solver:** write a function with the signature above in `solver.py` and add it to `SOLVERS`. No changes to `models.py` are needed.

---

## `vis.py`

```python
plot_results(t, y, model_name, params, initial_state, t_span,
             labels=None, save_path=None, dpi=150)
```

It draws one figure with two panels:

| Panel | Content                                            |
|-------|----------------------------------------------------|
| Left  | Every variable against time                        |
| Right | Phase portrait: 2D for two variables, 3D for three |

It adapts to the model automatically:
- The number of variables comes from `y.shape[0]`.
- The axis and legend labels come from `labels`, falling back to `var 0`, `var 1` and so on.
- The information box lists whatever is in `params`.

---

## `utils.py`

```python
make_filename(model_name, params, initial_state, t_span, ext="png")
```

The filename encodes everything needed to reproduce the run:

```
LotkaVolterra_alpha1_beta0.1_delta0.075_gamma1.5_x0-10-5_t0-50.png
└── model ──┘ └────────── params ──────────────┘ └ y0 ┘ └span┘
```

Different runs never overwrite each other, and you can tell exactly what a plot shows from its name.

---

## Extending

### Add a model

Only `models.py` changes:

1. Write a class that inherits from `MathematicalModel`.
2. Set `state_names` and `params`.
3. Write `derivatives()`.
4. Add `(YourModel(), y0, t_span)` to `runs`.

### Add a solver

1. Write a function in `solver.py` with the same shape: `(f, initial_state, t_span, ...) -> (t, y)`.
2. Call it from `simulate()`, or let a model override `simulate()` to use it.

### Give one model its own solving method

Override `simulate()` in that model's class. The Lotka–Volterra log-space method for stiff parameters ([math.md](math.md#numerical-difficulty-with-large-parameters)) is an example.

### Add a plot type

Add a new function to `vis.py` that takes `t, y, model_name, ...`. Since it only gets arrays, it works for every model.
