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

| Eigenvalues | Behaviour | Name |
|---|---|---|
| All $\text{Re}(\lambda) < 0$ | Perturbations decay | **Stable** |
| All $\text{Re}(\lambda) > 0$ | Perturbations grow | **Unstable** |
| Mixed signs | Attracting in some directions, repelling in others | **Saddle** |
| Purely imaginary | Linearisation can't decide | **Centre** (non-hyperbolic) |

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

| Symbol | Code | Meaning | Default |
|---|---|---|---|
| $x$ | `x` | Rate of convective motion | — |
| $y$ | `y` | Horizontal temperature difference | — |
| $z$ | `z` | Vertical temperature difference | — |
| $\sigma$ | `sigma` | Prandtl number | 10 |
| $\rho$ | `rho` | Rayleigh number (heating strength) | 28 |
| $\beta$ | `beta` | Geometric factor | 8/3 |

### Equilibria

- **Origin:** $(0, 0, 0)$, which exists for all parameters.
- **$C^\pm$:** these exist only when $\rho > 1$:

$$
C^\pm = \left(\pm\sqrt{\beta(\rho - 1)},\ \pm\sqrt{\beta(\rho - 1)},\ \rho - 1\right)
$$

With the default parameters, $C^\pm \approx (\pm 8.485,\ \pm 8.485,\ 27)$.

### Jacobian

$$
J = \begin{pmatrix}
-\sigma & \sigma & 0 \\
\rho - z & -1 & -x \\
y & x & -\beta
\end{pmatrix}
$$

### Behaviour as $\rho$ increases

With $\sigma = 10$ and $\beta = 8/3$:

| $\rho$ | Behaviour |
|---|---|
| $\rho < 1$ | The origin is stable, and all trajectories decay to rest |
| $1 < \rho < 24.74$ | The origin becomes a saddle, and trajectories settle on $C^+$ or $C^-$ |
| $\rho > 24.74$ | $C^\pm$ lose stability, and trajectories wander on the **strange attractor** |
| $\rho = 28$ | The classic chaotic regime |

The threshold is the Hopf bifurcation:

$$
\rho_H = \frac{\sigma(\sigma + \beta + 3)}{\sigma - \beta - 1} \approx 24.74
$$

At $\rho = 28$ all three equilibria are unstable, so trajectories never settle. They loop around $C^+$ and $C^-$, switching between them unpredictably.

### Sensitivity to initial conditions

Two trajectories that start almost together separate exponentially fast:

$$
|\delta \mathbf{x}(t)| \approx |\delta \mathbf{x}(0)|\, e^{\lambda_1 t}, \qquad \lambda_1 \approx 0.906
$$

$\lambda_1$ is the largest **Lyapunov exponent**. Any difference, even floating-point rounding or a different solver, grows by a factor of about $e$ every ~1.1 time units. That's why:
- different machines, scipy versions or solvers give different final states for Lorenz by $t = 40$;
- the *shape* of the attractor is reproducible, but individual trajectories are not, over long times.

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

| Symbol | Code | Meaning | Default |
|---|---|---|---|
| $x$ | Prey | Prey population | — |
| $y$ | Predators | Predator population | — |
| $\alpha$ | `alpha` | Prey birth rate | 1.0 |
| $\beta$ | `beta` | Rate at which predators eat prey | 0.1 |
| $\delta$ | `delta` | Predator growth per prey eaten | 0.075 |
| $\gamma$ | `gamma` | Predator death rate | 1.5 |

How to read the terms:
- $\alpha x$: prey grow exponentially without predators.
- $-\beta xy$: prey are lost when they meet predators.
- $\delta xy$: predators grow by eating prey.
- $-\gamma y$: predators die off without food.

### Equilibria

| Point | Meaning | Type |
|---|---|---|
| $(0, 0)$ | Both extinct | Saddle |
| $\left(\dfrac{\gamma}{\delta},\ \dfrac{\alpha}{\beta}\right)$ | Coexistence | Centre |

With the default parameters, coexistence is at $(20, 10)$.

### Jacobian

$$
J = \begin{pmatrix}
\alpha - \beta y & -\beta x \\
\delta y & \delta x - \gamma
\end{pmatrix}
$$

- At the origin: $J = \text{diag}(\alpha, -\gamma)$. That's one positive and one negative eigenvalue, so a **saddle**.
- At coexistence: the eigenvalues are $\lambda = \pm i\sqrt{\alpha\gamma}$, purely imaginary, so a **centre**. Small oscillations have period

$$
T \approx \frac{2\pi}{\sqrt{\alpha\gamma}}
$$

### Conserved quantity

The system has a quantity that stays exactly constant along every trajectory:

$$
V(x, y) = \delta x - \gamma \ln x + \beta y - \alpha \ln y
$$

You can check this by differentiating: $\frac{dV}{dt} = 0$. Consequences:
- trajectories are **closed loops**, the level curves of $V$, so populations cycle forever;
- each initial state gives its own loop, and there is no attractor;
- $V$ makes a good **accuracy check** for the solver: if it drifts over time, the numerical solution is wrong.

### Numerical difficulty with large parameters

With parameters like $\alpha = 100$, populations swing over many orders of magnitude. The predators can drop close to zero and then explode. The equations become **stiff**, and a standard solver gives visibly wrong orbits, with $V$ drifting a lot.

The fix is to solve for the logarithms of the populations, $u = \ln x$ and $v = \ln y$:

$$
\begin{aligned}
\frac{du}{dt} &= \alpha - \beta e^{v} \\
\frac{dv}{dt} &= \delta e^{u} - \gamma
\end{aligned}
$$

These equations are smooth, keep populations positive automatically, and are far more accurate. Convert back with $x = e^u$ and $y = e^v$.

---

## Numerical method

`solver.py` uses scipy's `solve_ivp`, which defaults to **RK45**, an adaptive Runge–Kutta method of order 4(5):

- At each step it computes a 4th-order and a 5th-order estimate.
- The difference between them estimates the error.
- The step size shrinks when the error is too large and grows when there's room to spare.

The tolerances control accuracy:

| Setting | Value | Meaning |
|---|---|---|
| `rtol` | $10^{-9}$ | Relative error allowed per step |
| `atol` | $10^{-12}$ | Absolute error allowed per step (matters near zero) |

These are much tighter than scipy's defaults ($10^{-3}$ and $10^{-6}$), which are too loose for chaotic systems and for checking conserved quantities.

`t_eval` only decides *where the solution is reported*, not how accurately it's computed. The solver chooses its own internal steps.

---

## References

- Lorenz, E. N. (1963). Deterministic Nonperiodic Flow. *Journal of the Atmospheric Sciences*, 20(2), 130–141.
- Lotka, A. J. (1925). *Elements of Physical Biology*. Williams & Wilkins.
- Volterra, V. (1926). Fluctuations in the abundance of a species considered mathematically. *Nature*, 118, 558–560.
- Strogatz, S. H. (2015). *Nonlinear Dynamics and Chaos* (2nd ed.). CRC Press. Chapters 6 and 9.
- Dormand, J. R. & Prince, P. J. (1980). A family of embedded Runge–Kutta formulae. *Journal of Computational and Applied Mathematics*, 6(1), 19–26.
