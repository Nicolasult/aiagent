from pkg.calculator import Calculator

def test_precedence():
    calculator = Calculator()
    expression = "2 + 3 * 4"
    result = calculator.evaluate(expression)
    assert result == 14, f"Expected 14, but got {result}"
    print("Test passed!")

test_precedence()