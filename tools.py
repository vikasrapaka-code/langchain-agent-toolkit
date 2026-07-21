"""
Custom tools for the LangChain agent demo.

Each tool is a small, self-contained function decorated with LangChain's
`@tool`, so the agent can decide when to call it based on the tool's name
and docstring.
"""

import ast
import operator

import requests
from langchain.tools import tool

_ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


def _safe_eval(node):
    """Evaluate a restricted arithmetic AST — no names, no calls, just numbers
    and +, -, *, /, ** — so we can safely evaluate user expressions without
    using eval()."""
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_OPERATORS:
        return _ALLOWED_OPERATORS[type(node.op)](
            _safe_eval(node.left), _safe_eval(node.right)
        )
    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_OPERATORS:
        return _ALLOWED_OPERATORS[type(node.op)](_safe_eval(node.operand))
    raise ValueError(f"Unsupported expression: {ast.dump(node)}")


@tool
def calculator(expression: str) -> str:
    """Evaluate a basic arithmetic expression, e.g. '12 * (3 + 4) / 2'.
    Supports +, -, *, /, ** and parentheses. Does not support variables
    or function calls."""
    try:
        tree = ast.parse(expression, mode="eval")
        result = _safe_eval(tree.body)
        return str(result)
    except Exception as exc:  # noqa: BLE001
        return f"Could not evaluate expression: {exc}"


@tool
def wikipedia_summary(topic: str) -> str:
    """Look up a short summary of a topic from Wikipedia. Useful for factual,
    encyclopedic questions about people, places, events, and concepts."""
    try:
        response = requests.get(
            "https://en.wikipedia.org/api/rest_v1/page/summary/"
            + requests.utils.quote(topic),
            timeout=10,
        )
        if response.status_code != 200:
            return f"No Wikipedia summary found for '{topic}'."
        data = response.json()
        return data.get("extract", f"No summary available for '{topic}'.")
    except requests.RequestException as exc:
        return f"Error contacting Wikipedia: {exc}"


_UNIT_CONVERSIONS = {
    ("km", "mi"): 0.621371,
    ("mi", "km"): 1.60934,
    ("kg", "lb"): 2.20462,
    ("lb", "kg"): 0.453592,
    ("c", "f"): None,  # handled specially
    ("f", "c"): None,
}


@tool
def unit_converter(query: str) -> str:
    """Convert a numeric value between common units. Query format:
    '<value> <from_unit> to <to_unit>', e.g. '10 km to mi' or '98.6 f to c'.
    Supports km<->mi, kg<->lb, and c<->f."""
    try:
        parts = query.lower().replace(" to ", " ").split()
        value, from_unit, to_unit = float(parts[0]), parts[1], parts[2]

        if from_unit == "c" and to_unit == "f":
            return f"{value * 9 / 5 + 32:.2f} f"
        if from_unit == "f" and to_unit == "c":
            return f"{(value - 32) * 5 / 9:.2f} c"

        factor = _UNIT_CONVERSIONS.get((from_unit, to_unit))
        if factor is None:
            return f"Unsupported conversion: {from_unit} -> {to_unit}"
        return f"{value * factor:.4f} {to_unit}"
    except Exception as exc:  # noqa: BLE001
        return f"Could not parse query '{query}': {exc}"


ALL_TOOLS = [calculator, wikipedia_summary, unit_converter]
