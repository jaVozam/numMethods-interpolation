import numpy as np
import sympy as sp


def neville(points_x, points_y, target):
    n = len(points_x)
    p = np.zeros((n, n), dtype=object)

    for i in range(n):
        p[i, i] = points_y[i]

    x = target

    for j in range(1, n):
        for i in range(n - j):
            denominator = points_x[i + j] - points_x[i]
            numerator = (x - points_x[i]) * p[i + 1, i + j] - (x - points_x[i + j]) * p[i, i + j - 1]
            p[i, i + j] = sp.simplify(numerator / denominator)
    return p