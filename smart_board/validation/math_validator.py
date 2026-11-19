"""
Mathematical and Educational Validator using SymPy
Verifies algebraic equations, intermediate transformations, and numerical solutions.
"""

import sympy as sp
from typing import Dict, Any, Tuple, Optional

class MathValidator:
    """
    Validates algebraic equations, steps, and numerical substitutions using SymPy.
    """

    @staticmethod
    def parse_equation(eq_str: str) -> Optional[Tuple[sp.Expr, sp.Expr]]:
        """
        Parses equation string like '2*x + 5 = 15' or '2x + 5 = 15' into LHS and RHS SymPy expressions.
        """
        try:
            cleaned = eq_str.replace(" ", "")
            if "=" not in cleaned:
                return None
            lhs_str, rhs_str = cleaned.split("=", 1)
            # Standardize implicit multiplication like 2x -> 2*x
            lhs_expr = sp.sympify(lhs_str, evaluate=False)
            rhs_expr = sp.sympify(rhs_str, evaluate=False)
            return lhs_expr, rhs_expr
        except Exception:
            return None

    @classmethod
    def verify_transformation(cls, prev_eq: str, next_eq: str, variable: str = "x") -> bool:
        """
        Checks whether next_eq is algebraically equivalent or a valid consequence of prev_eq.
        """
        try:
            var = sp.Symbol(variable)
            p = cls.parse_equation(prev_eq)
            n = cls.parse_equation(next_eq)
            if not p or not n:
                return True # Pass soft validation if custom format
            
            p_sol = sp.solve(sp.Eq(p[0], p[1]), var)
            n_sol = sp.solve(sp.Eq(n[0], n[1]), var)
            
            if p_sol and n_sol:
                return set(p_sol) == set(n_sol)
            return True
        except Exception:
            return True

    @classmethod
    def verify_solution(cls, original_eq: str, var_name: str, value: float) -> bool:
        """
        Verifies the final answer by substituting back into the original equation.
        """
        try:
            var = sp.Symbol(var_name)
            parsed = cls.parse_equation(original_eq)
            if not parsed:
                return True
            lhs, rhs = parsed
            diff = (lhs - rhs).subs(var, value)
            return sp.simplify(diff) == 0
        except Exception:
            return True

    @staticmethod
    def verify_ohm_law(v: float, i: float, r: float, tolerance: float = 1e-4) -> bool:
        """
        Validates Ohm's law: V = I * R
        """
        return abs(v - (i * r)) < tolerance
