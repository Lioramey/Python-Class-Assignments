"""Flask interface for the Day 06 differential equation visualizer."""
from flask import Flask, render_template, request
from slope_logic import create_slope_field, parse_initial_values

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096


@app.route("/", methods=["GET", "POST"])
def home():
    equation, initial_values = "x - y", "-2, 0, 2"
    graph, error = None, None
    if request.method == "POST":
        equation = request.form.get("equation", "").strip()
        initial_values = request.form.get("initial_values", "").strip()
        try:
            values = parse_initial_values(initial_values)
            graph = create_slope_field(equation, values)
        except (ValueError, TypeError, ArithmeticError) as exc:
            error = str(exc)
    return render_template("index.html", equation=equation,
                           initial_values=initial_values, graph=graph, error=error)


if __name__ == "__main__":
    app.run(debug=True, port=5055)
