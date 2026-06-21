from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QHBoxLayout, QLabel, QPushButton, QComboBox
from PyQt6 import uic

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

import sympy as sp
import numpy as np

from neville_alg import neville
from inverse_divided_differences import inverse_div_diff, build_rational_function
from scipy.interpolate import lagrange

class MplCanvas(FigureCanvas):
    def __init__(self):
        fig = Figure(figsize=(5, 4), dpi=100, facecolor='#1e1e2e')
        self.axes = fig.add_subplot(111)
        self.axes.set_facecolor('#1e1e2e')
        self.axes.tick_params(colors='white')
        self.axes.xaxis.label.set_color('white')
        self.axes.yaxis.label.set_color('white')
        super().__init__(fig)


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi("design.ui", self)

        self.algo_combo.addItems(["Neville", "Inverse Divided Differences"])

        self.points_layout = QVBoxLayout(self.scrollAreaWidgetContents)
        self.points_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.points_layout.setContentsMargins(5, 5, 5, 5)
        self.points_layout.setSpacing(4)


        self.canvas = MplCanvas()
        graph_layout = QVBoxLayout(self.graph)
        graph_layout.addWidget(self.canvas)

        self.points_x = []
        self.points_y = []

        self.btn_add_point.clicked.connect(self.add_point)
        self.btn_calc.clicked.connect(self.run_calculation)

    def parse_math_input(self, text):
        try:
            expr = sp.sympify(text)

            return sp.sympify(expr)
        except:
            return None

    def add_point(self):
        x_val = self.parse_math_input(self.input_x.text())
        y_val = self.parse_math_input(self.input_y.text())

        if x_val is None or y_val is None:
            self.output.append("Error: Input not a number.")
            return

        self.points_x.append(x_val)
        self.points_y.append(y_val)

        row_widget = QWidget()
        row_layout = QHBoxLayout(row_widget)
        row_layout.setContentsMargins(5, 2, 5, 2)

        lbl = QLabel(f"({x_val}, {y_val})")
        btn_del = QPushButton("X")
        btn_del.setFixedWidth(30)
        btn_del.setStyleSheet("background-color: #ff4444; color: white; font-weight: bold;")

        def delete_point():
            for i in range(len(self.points_x)):
                if self.points_x[i] == x_val and self.points_y[i] == y_val:
                    self.points_x.pop(i)
                    self.points_y.pop(i)
                    break

            row_widget.deleteLater()

        btn_del.clicked.connect(delete_point)

        row_layout.addWidget(lbl)
        row_layout.addWidget(btn_del)

        self.points_layout.addWidget(row_widget)

        self.input_x.clear()
        self.input_y.clear()
        self.input_x.setFocus()

    def get_math_context(self, x_val):
        return {
            "np": np,
            "x": x_val,
            "sin": np.sin,
            "cos": np.cos,
            "tan": np.tan,
            "arcsin": np.arcsin,
            "arccos": np.arccos,
            "arctan": np.arctan,
            "exp": np.exp,
            "log": np.log,
            "log10": np.log10,
            "sqrt": np.sqrt,
            "pi": np.pi,
            "e": np.e,
            "abs": np.abs,
            "pow": np.power
        }

    def neville_calc(self):
        x_sym = sp.Symbol('x')
        table_sym = neville(self.points_x, self.points_y, x_sym)
        polynomial = sp.simplify(table_sym[0, -1])

        self.output.append("<b>Interpolation polynomial P(x):</b>")
        self.output.append(f"<pre style='color: #00d2ff;'>{polynomial}</pre>")
        self.output.append("-" * 50)

        target_str = self.input_approx.text()
        func_str = None
        approx_point = None

        if target_str:
            try:
                target_val = float(target_str)
                table_num = neville(self.points_x, self.points_y, target_val)
                approximation = table_num[0, -1]

                approx_point = (target_val, approximation)

                poly_scipy = lagrange(self.points_x, self.points_y)
                scipy_val = poly_scipy(target_val)

                self.output.append(f"<b>Approximation (Neville):</b> {approximation:.6f}")
                self.output.append(f"<b>Approximation (Scipy Lagrange):</b> {scipy_val:.6f}")

                diff = abs(float(approximation) - float(scipy_val))
                self.output.append(f"<i>Difference between methods: {diff:.2e}</i>")

                self.output.append("\n<b>Neville table:</b>")
                n = len(self.points_x)
                for i in range(n):
                    row = ""
                    for j in range(i, n):
                        row += f"{float(table_num[i, j]):>12.4f}"
                    self.output.append(f"<pre>{row}</pre>")

                func_str = self.input_f.text()

                if func_str:
                    try:
                        y_true = eval(func_str, {"__builtins__": None}, self.get_math_context(target_val))

                        error = abs(float(y_true) - float(approximation))
                        self.output.append("-" * 50)
                        self.output.append(f"\n<b>True value f({target_val}):</b> {y_true:.6f}")
                        self.output.append(f"<b>Approximation error:</b> {error:.2e}")
                    except:
                        self.output.append("-" * 50)
                        self.output.append("\n<i>Error: Function format.</i>")

            except ValueError:
                self.output.append("Error: X is not a number.")
        return (polynomial, approx_point, func_str)

    def inverse_div_diff_calc(self):
        x_sym = sp.Symbol('x')

        table_num = inverse_div_diff(self.points_x, self.points_y)
        approx_function = build_rational_function(self.points_x, self.points_y, x_sym)

        self.output.append("<b>Rational function R(x):</b>")
        self.output.append(f"<pre style='color: #00d2ff;'>{approx_function}</pre>")
        self.output.append("-" * 50)

        self.output.append("\n<b>Inverse divided differences table:</b>")
        n = len(self.points_x)
        for i in range(n):
            row = ""
            for j in range(0, i + 1):
                val = table_num[i, j]
                if (str(sp.N(val, 4)) == "zoo"):
                    inf = "inf"
                    row += f"{inf:>12}"
                else:
                    row += f"{str(sp.N(val, 4)):>12}"
            self.output.append(f"<pre>{row}</pre>")

        target_str = self.input_approx.text()
        func_str = None
        approx_point = None

        if target_str:
            try:
                target_val = float(target_str)

                approximation = build_rational_function(self.points_x, self.points_y, target_val)

                approx_point = (target_val, approximation)

                poly_scipy = lagrange(self.points_x, self.points_y)
                scipy_val = poly_scipy(target_val)

                self.output.append(f"<b>Approximation (Inverse Divided Differences):</b> {approximation:.6f}")
                self.output.append(f"<b>Approximation (Scipy Lagrange):</b> {scipy_val:.6f}")

                diff = abs(float(approximation) - float(scipy_val))
                self.output.append(f"<i>Difference between methods: {diff:.2e}</i>")

                func_str = self.input_f.text()

                if func_str:
                    try:
                        y_true = eval(func_str, {"__builtins__": None}, self.get_math_context(target_val))

                        error = abs(float(y_true) - float(approximation))
                        self.output.append("-" * 50)
                        self.output.append(f"\n<b>True value f({target_val}):</b> {y_true:.6f}")
                        self.output.append(f"<b>Approximation error:</b> {error:.2e}")
                    except:
                        self.output.append("-" * 50)
                        self.output.append("\n<i>Error: Function format.</i>")

            except ValueError:
                self.output.append("Error: X is not a number.")
        return (approx_function, approx_point, func_str)



    def run_calculation(self):
        if len(self.points_x) < 2:
            self.output.append("Error: At least two points needed!")
            return

        self.output.clear()

        selected_algo = self.algo_combo.currentText()

        approx_function = None
        func_str = None
        approx_point = None

        selected_method = ""

        if selected_algo == "Neville":
            approx_function, approx_point, func_str = self.neville_calc()
            selected_method = "Neville P(x)"

        if selected_algo == "Inverse Divided Differences":
            approx_function, approx_point, func_str  = self.inverse_div_diff_calc()
            selected_method = "Inverse Divided Differences R(x)"

        self.plot_result(selected_method, approx_function, func_str if func_str else None, approx_point)

    def plot_result(self, selected_method, approx_function, original_func_str=None, approx_point=None):
        self.canvas.axes.clear()
        self.canvas.axes.scatter(self.points_x, self.points_y, color='red', zorder=5, label='Points')

        allpoints_x = list(self.points_x)

        if approx_point:
            approx_x, approx_y = approx_point

            self.canvas.axes.scatter(approx_x, approx_y, color='#ff9f43', s=120, marker='o',
                                     edgecolors='white', linewidths=1.5, zorder=10, label='Approximation')
            allpoints_x.append(approx_x)

        x_min, x_max = min(allpoints_x), max(allpoints_x)
        margin = (x_max - x_min) * 0.2 if x_max != x_min else 1
        x_vals = np.linspace(x_min - margin, x_max + margin, 400)

        f_poly = sp.lambdify(sp.Symbol('x'), approx_function, 'numpy')
        y_vals = f_poly(x_vals)

        self.canvas.axes.plot(x_vals, y_vals, color='#00d2ff', label=selected_method)

        poly_scipy = lagrange(self.points_x, self.points_y)
        y_scipy = poly_scipy(x_vals)
        self.canvas.axes.plot(x_vals, y_scipy, color='white', linestyle=':', linewidth=1, label='Scipy Lagrange')

        if original_func_str:
            try:
                y_true = eval(original_func_str, {"__builtins__": None}, self.get_math_context([float(sp.N(x)) for x in x_vals]))

                if isinstance(y_true, (int, float)):
                    y_true = np.full_like(x_vals, y_true)

                self.canvas.axes.plot(x_vals, y_true, color='#50fa7b', linestyle='--', alpha=0.7, label='Original f(x)')
            except:
                pass

        self.canvas.axes.set_title(f"$P(x) = {sp.latex(approx_function)}$", color='white', fontsize=10)
        self.canvas.axes.legend()
        self.canvas.draw()
