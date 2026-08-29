"""
Calculator Tests
================
Unit tests for the Calculator module.
These tests are designed to be comprehensive and easy to understand.
"""

import pytest
from src.calculator import Calculator


@pytest.fixture
def calc():
    """Create a Calculator instance for testing."""
    return Calculator()


# ─────────────────────────────────────────────
# Addition Tests
# ─────────────────────────────────────────────

class TestAdd:
    """Tests for the add method."""

    def test_add_positive_numbers(self, calc):
        assert calc.add(2, 3) == 5

    def test_add_negative_numbers(self, calc):
        assert calc.add(-2, -3) == -5

    def test_add_mixed_sign_numbers(self, calc):
        assert calc.add(-2, 3) == 1

    def test_add_zero(self, calc):
        assert calc.add(0, 5) == 5

    def test_add_floats(self, calc):
        assert calc.add(1.5, 2.5) == 4.0


# ─────────────────────────────────────────────
# Subtraction Tests
# ─────────────────────────────────────────────

class TestSubtract:
    """Tests for the subtract method."""

    def test_subtract_positive_numbers(self, calc):
        assert calc.subtract(5, 3) == 2

    def test_subtract_negative_result(self, calc):
        assert calc.subtract(3, 5) == -2

    def test_subtract_negative_numbers(self, calc):
        assert calc.subtract(-5, -3) == -2

    def test_subtract_zero(self, calc):
        assert calc.subtract(5, 0) == 5


# ─────────────────────────────────────────────
# Multiplication Tests
# ─────────────────────────────────────────────

class TestMultiply:
    """Tests for the multiply method."""

    def test_multiply_positive_numbers(self, calc):
        assert calc.multiply(3, 4) == 12

    def test_multiply_by_zero(self, calc):
        assert calc.multiply(5, 0) == 0

    def test_multiply_negative_numbers(self, calc):
        assert calc.multiply(-3, -4) == 12

    def test_multiply_mixed_sign(self, calc):
        assert calc.multiply(-3, 4) == -12

    def test_multiply_floats(self, calc):
        assert calc.multiply(2.5, 4) == 10.0


# ─────────────────────────────────────────────
# Division Tests
# ─────────────────────────────────────────────

class TestDivide:
    """Tests for the divide method."""

    def test_divide_positive_numbers(self, calc):
        assert calc.divide(10, 2) == 5

    def test_divide_with_remainder(self, calc):
        assert calc.divide(7, 2) == 3.5

    def test_divide_negative_numbers(self, calc):
        assert calc.divide(-10, -2) == 5

    def test_divide_by_zero_raises_error(self, calc):
        with pytest.raises(ValueError, match="Cannot divide by zero"):
            calc.divide(10, 0)

    def test_divide_zero_by_number(self, calc):
        assert calc.divide(0, 5) == 0


# ─────────────────────────────────────────────
# Power Tests
# ─────────────────────────────────────────────

class TestPower:
    """Tests for the power method."""

    def test_power_positive(self, calc):
        assert calc.power(2, 3) == 8

    def test_power_zero_exponent(self, calc):
        assert calc.power(5, 0) == 1

    def test_power_one_exponent(self, calc):
        assert calc.power(7, 1) == 7

    def test_power_negative_exponent(self, calc):
        assert calc.power(2, -1) == 0.5


# ─────────────────────────────────────────────
# Modulo Tests
# ─────────────────────────────────────────────

class TestModulo:
    """Tests for the modulo method."""

    def test_modulo_basic(self, calc):
        assert calc.modulo(10, 3) == 1

    def test_modulo_even_division(self, calc):
        assert calc.modulo(10, 5) == 0

    def test_modulo_by_zero_raises_error(self, calc):
        with pytest.raises(ValueError, match="Cannot perform modulo with zero divisor"):
            calc.modulo(10, 0)
