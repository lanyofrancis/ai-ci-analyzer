"""
Calculator Module
=================
A simple calculator with basic arithmetic operations.
This module serves as a sample Python application to demonstrate
the AI-powered CI failure analysis pipeline.
"""


class Calculator:
    """A simple calculator class with basic arithmetic operations."""

    def add(self, a: float, b: float) -> float:
        """
        Add two numbers together.

        Args:
            a: First number.
            b: Second number.

        Returns:
            The sum of a and b.
        """
        return a + b

    def subtract(self, a: float, b: float) -> float:
        """
        Subtract b from a.

        Args:
            a: First number.
            b: Number to subtract.

        Returns:
            The difference of a and b.
        """
        return a - b

    def multiply(self, a: float, b: float) -> float:
        """
        Multiply two numbers.

        Args:
            a: First number.
            b: Second number.

        Returns:
            The product of a and b.
        """
        return a * b

    def divide(self, a: float, b: float) -> float:
        """
        Divide a by b.

        Args:
            a: Numerator.
            b: Denominator.

        Returns:
            The quotient of a divided by b.

        Raises:
            ValueError: If b is zero.
        """
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b

    def power(self, base: float, exponent: float) -> float:
        """
        Raise base to the power of exponent.

        Args:
            base: The base number.
            exponent: The exponent.

        Returns:
            base raised to the power of exponent.
        """
        return base ** exponent

    def modulo(self, a: float, b: float) -> float:
        """
        Calculate the remainder of a divided by b.

        Args:
            a: Dividend.
            b: Divisor.

        Returns:
            The remainder of a divided by b.

        Raises:
            ValueError: If b is zero.
        """
        if b == 0:
            raise ValueError("Cannot perform modulo with zero divisor")
        return a % b
