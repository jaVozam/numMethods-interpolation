import numpy as np
import sympy as sp


def inverse_div_diff(points_x, points_y):
    n = len(points_x)
    RD = np.zeros((n, n), dtype=object)

    for i in range(n):
        RD[i, 0] = sp.Rational(points_y[i])

    for j in range(1, n):
        for i in range(j, n):
            numerator = sp.Rational(points_x[i] - points_x[j - 1])
            denominator = RD[i, j - 1] - RD[j - 1, j -1]
            if denominator == 0:
                RD[i, j] = sp.zoo
            else:
                RD[i, j] = sp.simplify(numerator / denominator)
    return RD


def build_rational_function(points_x, points_y, target):
    n = len(points_x)
    x = target
    RD = inverse_div_diff(points_x, points_y)

    coefficients = [RD[i, i] for i in range(n)]

    expr = coefficients[-1]

    for i in range(n - 2, -1, -1):
        if expr == sp.zoo:
            expr = coefficients[i]
        elif expr == 0:
            expr = sp.zoo
        else:
            expr = coefficients[i] + (x - points_x[i]) / expr

    R_x = sp.simplify(expr)

    return R_x