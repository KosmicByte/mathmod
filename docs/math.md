# Mathematics

This page covers the equations behind each model in `mathmod` and what can be worked out about them analytically.

All models are systems of first-order ordinary differential equations (ODEs):

$$
\frac{d\mathbf{x}}{dt} = \mathbf{f}(t, \mathbf{x}; \theta), \qquad \mathbf{x}(t_0) = \mathbf{x}_0
$$

- $\mathbf{x}$: the **state**, a vector of variables (`state` in the code)
- $\mathbf{f}$: the **right-hand side**, the model's equations (`derivatives()` in the code)
- $\theta$: the **parameters** (`params` in the code)
- $\mathbf{x}_0$: the **initial state** (`initial_state` / `y0` in the code)

Simulating a model means solving this **initial value problem** numerically: starting from $\mathbf{x}_0$ and stepping forward in time.

---

## General tools

### Equilibria (fixed points)

An equilibrium $\mathbf{x}^*$ is a state where nothing changes:

$$
\mathbf{f}(\mathbf{x}^*) = \mathbf{0}
$$

### Linear stability

Near an equilibrium, the system behaves like its linearisation. The **Jacobian** matrix holds all the partial derivatives:

$$
J_{ij} = \frac{\partial f_i}{\partial x_j}\bigg|_{\mathbf{x}^*}
$$

The eigenvalues $\lambda$ of $J$ decide what happens to small perturbations:

| Eigenvalues                  | Behaviour                                          | Name                        |
|------------------------------|----------------------------------------------------|-----------------------------|
| All $\text{Re}(\lambda) < 0$ | Perturbations decay                                | **Stable**                  |
| All $\text{Re}(\lambda) > 0$ | Perturbations grow                                 | **Unstable**                |
| Mixed signs                  | Attracting in some directions, repelling in others | **Saddle**                  |
| Purely imaginary             | Linearisation can't decide                         | **Centre** (non-hyperbolic) |

### Phase space

Plotting the variables against each other instead of against time gives a **phase portrait**. Every trajectory is a curve through this space. Patterns such as closed loops (cycles) or strange attractors (chaos) are much easier to see there than in time-series plots.

---

## Lorenz system

Edward Lorenz (1963) derived this simplified model of atmospheric convection. It's the classic example of **deterministic chaos**.

### Equations

$$
\begin{aligned}
\frac{dx}{dt} &= \sigma (y - x) \\
\frac{dy}{dt} &= x(\rho - z) - y \\
\frac{dz}{dt} &= xy - \beta z
\end{aligned}
$$

| Symbol   | Code    | Meaning                            | Default |
|----------|---------|------------------------------------|---------|
| $x$      | `x`     | Rate of convective motion          | —       |
| $y$      | `y`     | Horizontal temperature difference  | —       |
| $z$      | `z`     | Vertical temperature difference    | —       |
| $\sigma$ | `sigma` | Prandtl number                     | 10      |
| $\rho$   | `rho`   | Rayleigh number (heating strength) | 28      |
| $\beta$  | `beta`  | Geometric factor                   | 8/3     |


---

## Lotka–Volterra predator–prey model

Alfred Lotka (1925) and Vito Volterra (1926) independently proposed this model of how predator and prey populations interact.

### Equations

$$
\begin{aligned}
\frac{dx}{dt} &= \alpha x - \beta x y \\
\frac{dy}{dt} &= \delta x y - \gamma y
\end{aligned}
$$

| Symbol   | Code      | Meaning                          | Default |
|----------|-----------|----------------------------------|---------|
| $x$      | Prey      | Prey population                  | —       |
| $y$      | Predators | Predator population              | —       |
| $\alpha$ | `alpha`   | Prey birth rate                  | 1.0     |
| $\beta$  | `beta`    | Rate at which predators eat prey | 0.1     |
| $\delta$ | `delta`   | Predator growth per prey eaten   | 0.075   |
| $\gamma$ | `gamma`   | Predator death rate              | 1.5     |

How to read the terms:
- $\alpha x$: prey grow exponentially without predators.
- $-\beta xy$: prey are lost when they meet predators.
- $\delta xy$: predators grow by eating prey.
- $-\gamma y$: predators die off without food.

---

## Numerical methods

| Solver               | Method                        | Notes                                                                    |
|----------------------|-------------------------------|--------------------------------------------------------------------------|
| `"odeint"` (default) | LSODA                         | Switches automatically between Adams (non-stiff) and BDF (stiff) methods |
| `"rk45"`             | `solve_ivp`, Runge–Kutta 4(5) | Adaptive step; good for non-stiff problems like Lorenz                   |

Both adapt their step size to meet these tolerances:

| Setting | Value      | Meaning                                     |
|---------|------------|---------------------------------------------|
| `rtol`  | $10^{-9}$  | Relative error per step                     |
| `atol`  | $10^{-12}$ | Absolute error per step (matters near zero) |

These are much tighter than scipy's defaults, which are too loose for chaotic systems and conserved-quantity checks.

A problem is **stiff** when it mixes very fast and very slow processes, such as Lotka–Volterra with large $\alpha$. LSODA handles this automatically; RK45 slows down.

`t_eval` only sets *where* results are reported, not their accuracy.

**Accuracy check:** for Lotka–Volterra, the conserved quantity $V$ drifts by only $\sim 10^{-8}$ with either solver over $t \in (0, 50)$.