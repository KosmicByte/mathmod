
def make_filename(model_name, params, initial_state, t_span, ext="png") -> str:
    parts = [model_name]
    parts += [f"{k}{v:g}" for k, v in params.items()]
    parts.append("x0-" + "-".join(f"{v:g}" for v in initial_state))
    parts.append(f"t{t_span[0]:g}-{t_span[1]:g}")
    return "_".join(parts) + f".{ext}"