"""Day 06 tests: original calculations plus multiple initial conditions."""
import base64
import numpy as np
import pytest
import sympy as sp
from slope_logic import (parse_expression, evaluate_slope, integrate_solution,
                         parse_initial_values, create_slope_field)


def test_parse_expression():
    x, y = sp.symbols("x y")
    assert parse_expression("x + y") == x + y


def test_parse_sine():
    assert parse_expression("sin(x)") == sp.sin(sp.Symbol("x"))


def test_invalid_expression():
    with pytest.raises(ValueError):
        parse_expression("hello")


def test_evaluate_slope():
    assert evaluate_slope(lambda x, y: x + y, 2, 3) == 5


def test_integrate_solution():
    _, ys = integrate_solution(lambda x, y: 1, 0, 2)
    assert np.isclose(ys[-1], 2, atol=0.001)


def test_create_slope_field():
    png = base64.b64decode(create_slope_field("x - y", 2))
    assert png.startswith(b"\x89PNG\r\n\x1a\n")


def test_invalid_graph():
    with pytest.raises(ValueError):
        create_slope_field("invalid_equation")


# New Day 06 feature tests

def test_multiple_initial_values():
    assert parse_initial_values("-2, 0, 2") == [-2.0, 0.0, 2.0]


def test_optional_initial_values():
    assert parse_initial_values("") == []


def test_too_many_initial_values():
    with pytest.raises(ValueError):
        parse_initial_values("-2,-1,0,1,2,3")


@pytest.mark.parametrize("value", ["oops", "nan", "6", "1,1"])
def test_invalid_initial_values(value):
    with pytest.raises(ValueError):
        parse_initial_values(value)


def test_multiple_solution_curves_generate_png():
    image = base64.b64decode(create_slope_field("x - y", [-2, 0, 2]))
    assert image.startswith(b"\x89PNG\r\n\x1a\n")
