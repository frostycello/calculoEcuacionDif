
from __future__ import annotations

import os

from flask import Flask, render_template, request
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr, standard_transformations, implicit_multiplication_application,
    convert_xor, function_exponentiation
)

app = Flask(__name__)

# --- SymPy setup ---
x, y = sp.symbols("x y", real=True)
C = sp.Symbol("C")

TRANSFORMS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
    function_exponentiation,
)

SAFE_LOCALS = {
    "x": x, "y": y,
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
    "sinh": sp.sinh, "cosh": sp.cosh, "tanh": sp.tanh,
    "exp": sp.exp, "ln": sp.log, "log": sp.log, "sqrt": sp.sqrt,
    "pi": sp.pi, "E": sp.E, "Abs": sp.Abs,
}

def parse(user_text: str) -> sp.Expr:
    txt = (user_text or "").strip()
    if not txt:
        raise ValueError("Entrada vacía.")
    try:
        return sp.simplify(parse_expr(txt, local_dict=SAFE_LOCALS, transformations=TRANSFORMS, evaluate=True))
    except Exception as e:
        raise ValueError(f"No se pudo interpretar la expresión: {e}")

@app.get("/")
def index():
    return render_template("index.html")

@app.route("/separacion", methods=["GET", "POST"])
def separacion():
    resultado = None
    pasos = None
    error = None

    if request.method == "POST":
        try:
            rhs_txt = request.form.get("rhs", "")
            rhs = parse(rhs_txt)
            resultado, pasos = resolver_separacion(rhs)
        except Exception as e:
            error = str(e)

    return render_template("separacion.html", resultado=resultado, pasos=pasos, error=error)

@app.route("/exactas", methods=["GET", "POST"])
def exactas():
    resultado = None
    pasos = None
    error = None

    if request.method == "POST":
        try:
            m_txt = request.form.get("M", "")
            n_txt = request.form.get("N", "")
            M = parse(m_txt)
            N = parse(n_txt)
            resultado, pasos = resolver_exacta(M, N)
        except Exception as e:
            error = str(e)

    return render_template("exactas.html", resultado=resultado, pasos=pasos, error=error)

def resolver_separacion(rhs: sp.Expr):
    rhs = sp.simplify(rhs)

    fx, gy = sp.factor_terms(rhs).as_independent(y, as_Add=False)
    fx = sp.simplify(fx)
    gy = sp.simplify(gy)

    if fx.has(y) or gy.has(x):
        fact = sp.factor(rhs)
        fx, gy = sp.factor_terms(fact).as_independent(y, as_Add=False)
        fx = sp.simplify(fx)
        gy = sp.simplify(gy)

    if fx.has(y) or gy.has(x):
        raise ValueError(
            "Esta ecuación no se pudo separar como f(x)*g(y) con el formato actual.\n"
            "Tip: escribe dy/dx = f(x)*g(y) (ej. x*(y+1), (x^2+1)/y, exp(x)*sin(y))."
        )

    if sp.simplify(gy) == 0:
        raise ValueError("La parte g(y) quedó en 0. Revisa la ecuación.")

    lhs_int = sp.integrate(sp.simplify(1/gy), y)
    rhs_int = sp.integrate(fx, x)

    sol = sp.Eq(lhs_int, rhs_int + C)

    steps = [
        f"Entrada: dy/dx = {sp.sstr(rhs)}",
        f"Se identifica f(x) = {sp.sstr(fx)} y g(y) = {sp.sstr(gy)}",
        f"Separación: (1/g(y)) dy = f(x) dx  →  (1/({sp.sstr(gy)})) dy = ({sp.sstr(fx)}) dx",
        "Integrar ambos lados: ∫ (1/g(y)) dy = ∫ f(x) dx",
        f"Integral en y: {sp.sstr(lhs_int)}",
        f"Integral en x: {sp.sstr(rhs_int)} + C",
        f"Solución implícita: {sp.sstr(sol)}",
    ]
    return sp.sstr(sol), steps

def resolver_exacta(M: sp.Expr, N: sp.Expr):
    M = sp.simplify(M)
    N = sp.simplify(N)

    dM_dy = sp.diff(M, y)
    dN_dx = sp.diff(N, x)

    if sp.simplify(dM_dy - dN_dx) != 0:
        raise ValueError(
            "La ecuación NO es exacta (∂M/∂y ≠ ∂N/∂x).\n"
            "Por ahora este apartado resuelve solo ecuaciones exactas.\n"
            "Si quieres, luego añadimos factor integrante."
        )

    psi_partial = sp.integrate(M, x)
    hprime = sp.simplify(N - sp.diff(psi_partial, y))
    h = sp.integrate(hprime, y)

    psi = sp.simplify(psi_partial + h)
    sol = sp.Eq(psi, C)

    steps = [
        f"Entrada: M(x,y) dx + N(x,y) dy = 0, con M = {sp.sstr(M)} y N = {sp.sstr(N)}",
        f"Verificación: ∂M/∂y = {sp.sstr(dM_dy)} y ∂N/∂x = {sp.sstr(dN_dx)} → iguales ✅",
        f"Integrar M respecto a x: Ψ(x,y) = ∫ M dx = {sp.sstr(psi_partial)} + h(y)",
        f"h'(y) = N - ∂/∂y(∫M dx) = {sp.sstr(hprime)}",
        f"Integrar h'(y): h(y) = {sp.sstr(h)}",
        f"Función potencial: Ψ(x,y) = {sp.sstr(psi)}",
        f"Solución implícita: {sp.sstr(sol)}",
    ]
    return sp.sstr(sol), steps

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
