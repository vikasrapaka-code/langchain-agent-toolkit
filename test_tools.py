"""Unit tests for the standalone tool logic (no LLM/API calls required)."""

from tools import calculator, unit_converter


def test_calculator_basic():
    assert calculator.func("2 + 2") == "4"


def test_calculator_precedence():
    assert calculator.func("2 + 3 * 4") == "14"


def test_calculator_rejects_bad_input():
    result = calculator.func("__import__('os').system('echo hi')")
    assert "Could not evaluate" in result


def test_unit_converter_km_to_mi():
    result = unit_converter.func("10 km to mi")
    assert result.startswith("6.21")


def test_unit_converter_celsius_to_fahrenheit():
    result = unit_converter.func("100 c to f")
    assert result.startswith("212")


if __name__ == "__main__":
    test_calculator_basic()
    test_calculator_precedence()
    test_calculator_rejects_bad_input()
    test_unit_converter_km_to_mi()
    test_unit_converter_celsius_to_fahrenheit()
    print("All tests passed.")
