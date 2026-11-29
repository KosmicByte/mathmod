import numpy as np
from scipy.integrate import solve_ivp


def solve(f, initial_state, t_span, n_points=10_000, rtol=1e-9, atol=1e-12):
    t_eval = np.linspace(*t_span, n_points)
    sol = solve_ivp(f, t_span, initial_state, t_eval=t_eval,
                    rtol=rtol, atol=atol)
    return sol.t, sol.y
