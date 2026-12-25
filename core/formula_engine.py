from __future__ import annotations
import ast
from typing import Any
import numpy as np
from .error_handler import FormulaError

_BINOPS = {ast.Add: np.add, ast.Sub: np.subtract, ast.Mult: np.multiply, ast.Div: np.divide, ast.Pow: np.power}
_UNARY = {ast.UAdd: lambda x: x, ast.USub: np.negative}

class FormulaEngine:
    def evaluate(self, expression: str, band_arrays: dict[str, np.ndarray], constants: dict[str, float] | None = None) -> np.ndarray:
        constants = constants or {}
        try:
            tree = ast.parse(expression, mode="eval")
        except SyntaxError as exc:
            raise FormulaError(f"Invalid formula syntax: {expression}") from exc
        ctx: dict[str, Any] = {k.upper(): v for k, v in band_arrays.items()}
        ctx.update({k: float(v) for k, v in constants.items()})
        shape = next(iter(ctx.values())).shape if ctx else ()
        raw = self._eval(tree.body, ctx)
        out = np.asarray(raw, dtype=np.float64)
        if out.ndim == 0 and shape:
            out = np.full(shape, float(out), dtype=np.float64)
        return out

    def _eval(self, node: ast.AST, ctx: dict[str, Any]) -> Any:
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)
        if isinstance(node, ast.Name):
            key = node.id.upper()
            if key in ctx:
                return ctx[key]
            if node.id in ctx:
                return ctx[node.id]
            raise FormulaError(f"Unknown symbol: {node.id}")
        if isinstance(node, ast.BinOp):
            op = _BINOPS.get(type(node.op))
            if op is None:
                raise FormulaError(f"Unsupported operator: {type(node.op).__name__}")
            l = self._eval(node.left, ctx)
            r = self._eval(node.right, ctx)
            with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
                if isinstance(node.op, ast.Div):
                    denom = np.where(np.asarray(r, dtype=np.float64) == 0.0, np.nan, np.asarray(r, dtype=np.float64))
                    return np.asarray(l, dtype=np.float64) / denom
                return op(l, r)
        if isinstance(node, ast.UnaryOp):
            op = _UNARY.get(type(node.op))
            if op is None:
                raise FormulaError(f"Unsupported unary operator: {type(node.op).__name__}")
            return op(self._eval(node.operand, ctx))
        raise FormulaError(f"Disallowed AST node: {type(node).__name__}")
