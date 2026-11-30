"""Mathematical business logic for the differential-equation visualizer."""
import ast
import base64
import io
import operator

import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure
import numpy as np
import sympy as sp

x, y = sp.symbols("x y")
FUNCTIONS = {"sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
             "exp": sp.exp, "log": sp.log, "sqrt": sp.sqrt}
CONSTANTS = {"pi": sp.pi, "E": sp.E}
BINARY = {ast.Add: operator.add, ast.Sub: operator.sub,
          ast.Mult: operator.mul, ast.Div: operator.truediv,
          ast.Pow: operator.pow}
UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def parse_expression(expression):
    """Parse a restricted mathematical expression without evaluating Python code."""
    if not isinstance(expression, str) or not expression.strip() or len(expression) > 100:
        raise ValueError("Enter an equation of 1–100 characters.")
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValueError("Enter a valid equation such as x - y or sin(x).") from exc
    if sum(1 for _ in ast.walk(tree)) > 60:
        raise ValueError("The equation is too complicated.")

    def convert(node):
        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            if not np.isfinite(node.value) or abs(node.value) > 10000:
                raise ValueError("Use smaller, finite numbers.")
            return sp.sympify(node.value)
        if isinstance(node, ast.Name):
            if node.id == "x":
                return x
            if node.id == "y":
                return y
            if node.id in CONSTANTS:
                return CONSTANTS[node.id]
            raise ValueError(f"Unknown name: {node.id}")
        if isinstance(node, ast.BinOp) and type(node.op) in BINARY:
            if isinstance(node.op, ast.Pow):
                exp = node.right
                if not (isinstance(exp, ast.Constant) and type(exp.value) in (int, float)
                        and abs(exp.value) <= 10):
                    raise ValueError("Use numeric powers from -10 to 10.")
            left, right = convert(node.left), convert(node.right)
            if isinstance(node.op, ast.Div) and right == 0:
                raise ValueError("Division by zero is not allowed.")
            return BINARY[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY:
            return UNARY[type(node.op)](convert(node.operand))
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id in FUNCTIONS and not node.keywords
                and len(node.args) == 1):
            return FUNCTIONS[node.func.id](convert(node.args[0]))
        raise ValueError("Use x, y, numbers, + - * / **, sin, cos, tan, exp, log, or sqrt.")

    try:
        result = convert(tree.body)
        if sp.count_ops(result) > 100:
            raise ValueError("The equation is too complicated.")
        if result.has(sp.zoo, sp.oo, -sp.oo, sp.nan):
            raise ValueError("The equation is undefined.")
        return result
    except (OverflowError, ZeroDivisionError, TypeError) as exc:
        raise ValueError("Could not interpret this equation.") from exc


def evaluate_slope(slope_function, x_value, y_value):
    """Evaluate dy/dx at one point; reject undefined values."""
    with np.errstate(all="ignore"):
        value = np.asarray(slope_function(x_value, y_value), dtype=float).item()
    if not np.isfinite(value):
        raise ValueError("The slope became undefined during integration.")
    return float(value)


def integrate_solution(slope_function, y_start, end_x, x_start=0.0):
    """Fixed-step fourth-order Runge–Kutta; retained from Day 04."""
    if not np.isfinite(y_start):
        raise ValueError("Initial values must be finite.")
    direction = 1 if end_x > x_start else -1
    step_size = 0.02
    xs, ys = [float(x_start)], [float(y_start)]
    while direction * (end_x - xs[-1]) > 1e-12:
        cx, cy = xs[-1], ys[-1]
        step = direction * min(step_size, abs(end_x - cx))
        k1 = evaluate_slope(slope_function, cx, cy)
        k2 = evaluate_slope(slope_function, cx + step / 2, cy + step * k1 / 2)
        k3 = evaluate_slope(slope_function, cx + step / 2, cy + step * k2 / 2)
        k4 = evaluate_slope(slope_function, cx + step, cy + step * k3)
        next_y = cy + step * (k1 + 2*k2 + 2*k3 + k4) / 6
        if not np.isfinite(next_y) or abs(next_y) > 1e8:
            raise ValueError("A solution became too large or undefined.")
        xs.append(cx + step)
        ys.append(next_y)
    return xs, ys


def parse_initial_values(text):
    """Day 06 feature: parse up to five comma-separated initial conditions."""
    if text is None or not str(text).strip():
        return []
    pieces = str(text).split(",")
    if len(pieces) > 5:
        raise ValueError("Enter no more than five initial values.")
    try:
        values = [float(piece.strip()) for piece in pieces]
    except ValueError as exc:
        raise ValueError("Use comma-separated numbers, for example -2, 0, 2.") from exc
    if any(not np.isfinite(v) or not -5 <= v <= 5 for v in values):
        raise ValueError("Each initial value must be between -5 and 5.")
    if len(values) != len(set(values)):
        raise ValueError("Please enter distinct initial values.")
    return values


def create_slope_field(equation, initial_values=None):
    """Return a base64 PNG showing slope field and zero to five solution curves.

    Supports a single numeric initial value for backward compatibility.
    """
    if initial_values is None:
        values = []
    elif isinstance(initial_values, (int, float)):
        values = parse_initial_values(str(initial_values))
    elif isinstance(initial_values, str):
        values = parse_initial_values(initial_values)
    else:
        values = parse_initial_values(",".join(str(v) for v in initial_values))

    slope_expr = parse_expression(equation)
    slope_function = sp.lambdify((x, y), slope_expr, modules="numpy")
    x_min, x_max = -5, 5
    xgrid, ygrid = np.meshgrid(np.linspace(-5, 5, 20), np.linspace(-5, 5, 20))
    with np.errstate(all="ignore"):
        slopes = np.broadcast_to(np.asarray(slope_function(xgrid, ygrid), dtype=float), xgrid.shape)
        lengths = np.hypot(1, slopes)
        horizontal, vertical = 1 / lengths, slopes / lengths
    good = np.isfinite(horizontal) & np.isfinite(vertical)
    horizontal = np.where(good, horizontal, np.nan)
    vertical = np.where(good, vertical, np.nan)

    fig = Figure(figsize=(9, 6), facecolor="#fffdf9")
    ax = fig.subplots()
    ax.set_facecolor("#fffdf9")
    ax.quiver(xgrid, ygrid, horizontal, vertical, pivot="mid", color="#8c789d", alpha=.75)
    colors = ["#ba657b", "#2a847e", "#d18a39", "#4d73b0", "#78548b"]
    for i, y0 in enumerate(values):
        lx, ly = integrate_solution(slope_function, y0, x_min)
        rx, ry = integrate_solution(slope_function, y0, x_max)
        solution_x, solution_y = lx[::-1][:-1] + rx, ly[::-1][:-1] + ry
        ax.plot(solution_x, solution_y, color=colors[i], linewidth=2.1,
                label=f"y(0) = {y0:g}")
        ax.plot(0, y0, "o", color=colors[i], markersize=5)
    ax.set(xlabel="x", ylabel="y", title=f"Slope field: dy/dx = {sp.sstr(slope_expr)}",
           xlim=(x_min, x_max), ylim=(-5, 5))
    ax.grid(alpha=.22)
    if values:
        ax.legend(loc="best")
    fig.tight_layout()
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=115)
    return base64.b64encode(buffer.getvalue()).decode("ascii")
