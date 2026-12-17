from typing import Literal

from matplotlib import pyplot as plt
from matplotlib.patches import Patch

MATH_SIGN = Literal["+", "-", "|"]
MATH_OPERATIONS = Literal["+", "*", "/", "^"]
OPERATIONS_LIST: list[MATH_OPERATIONS] = ["+", "*", "/", "^"]
SIGNS_LIST: list[MATH_SIGN] = ["+", "-", "|"]
COLOR_TABLE: dict[MATH_SIGN, dict[MATH_SIGN, str]] = {
    "+": {
        "+": "#007006",
        "-": "#17eb3a",
        "|": "#a5ff9d",
    },
    "|": {
        "+": "#0000b1",
        "-": "#1717eb",
        "|": "#5397e6",
    },
    "-": {
        "+": "#740000",
        "-": "#eb1717",
        "|": "#ff7f7f",
    },
}
MULTIPLICATION_TABLE: dict[MATH_SIGN, dict[MATH_SIGN, MATH_SIGN]] = {
    "+": {
        "+": "+",
        "-": "-",
        "|": "|",
    },
    "|": {
        "+": "|",
        "-": "+",
        "|": "-",
    },
    "-": {
        "+": "-",
        "-": "|",
        "|": "+",
    },
}


class Number:
    def __init__(self, sign: MATH_SIGN, value: float | Literal["x"]) -> None:
        self.sign: MATH_SIGN = sign
        self.value: float | Literal["x"] = value

    def apply(self, number: "Number") -> "Number":
        if self.value == "x":
            return Number(number.sign, number.value)
        return self

    def __add__(self, other: "Number") -> "Number":
        if self.value == "x":
            raise TypeError("the variable x doesn't have a value")
        if other.value == "x":
            raise TypeError("the variable x doesn't have a value")
        if self.sign == other.sign:
            return Number(self.sign, self.value + other.value)
        elif self.value >= other.value:
            return Number(self.sign, self.value - other.value)
        return Number(other.sign, other.value - self.value)

    def __sub__(self, other: "Number") -> "Number":
        if self.value == "x":
            raise TypeError("the variable x doesn't have a value")
        if other.value == "x":
            raise TypeError("the variable x doesn't have a value")
        if self.sign != other.sign:
            return Number(self.sign, self.value + other.value)
        if self.value >= other.value:
            return Number(self.sign, self.value - other.value)
        raise NotImplementedError("superposition not implemented yet")

    def __mul__(self, other: "Number") -> "Number":
        if self.value == "x":
            raise TypeError("the variable x doesn't have a value")
        if other.value == "x":
            raise TypeError("the variable x doesn't have a value")
        value = self.value * other.value
        return Number(MULTIPLICATION_TABLE[self.sign][other.sign], value)

    def __truediv__(self, other: "Number") -> "Number":
        if other.value == "x":
            raise TypeError("the variable x doesn't have a value")
        return self * Number(other.sign, 1 / other.value)

    def __pow__(self, other: "int|Number") -> "Number":
        pot = 0
        if isinstance(other, Number):
            pot = int(other.value)
        else:
            pot = other
        total = Number("+", 1)
        for _ in range(pot):
            total *= self
        return total

    def __str__(self) -> str:
        if self.value == "x":
            return f"{self.sign}{self.value}"
        if isinstance(self.value, float) and float.is_integer(self.value):
            return f"{self.sign}{int(self.value)}"
        return f"{self.sign}{self.value}"


MULT_DEFAULT = Number("+", 1)


class Expression:
    def __init__(
        self,
        terms: list["Number|Expression"],
        operations: list[MATH_OPERATIONS],
    ) -> None:
        self.terms = terms
        self.operations = operations
        if len(self.terms) != len(self.operations) + 1:
            raise TypeError("there must be exactly one less operation than terms")

    def apply(self, value: Number) -> "Expression":
        new_terms: list[Expression | Number] = []
        for term in self.terms:
            new_terms.append(term.apply(value))
        return Expression(new_terms, self.operations.copy())

    def solve(self) -> Number:
        terms_solved: list[Number] = []
        for term in self.terms:
            if isinstance(term, Expression):
                terms_solved.append(term.solve())
            else:
                terms_solved.append(term)
        if len(terms_solved) == 1:
            return terms_solved[0]
        terms_mult_or_add: list[Number] = []
        skip = False
        for index, term in enumerate(terms_solved):
            if skip:
                skip = False
                continue
            if index != len(self.operations) and self.operations[index] == "^":
                terms_mult_or_add.append(term ** terms_solved[index + 1])
                skip = True
            else:
                terms_mult_or_add.append(term)
        while "^" in self.operations:
            self.operations.remove("^")
        if len(terms_mult_or_add) == 1:
            return terms_mult_or_add[0]
        terms_add: list[Number] = []
        skip = False
        for index, term in enumerate(terms_mult_or_add):
            if skip:
                skip = False
                continue
            if index != len(self.operations) and self.operations[index] == "*":
                terms_add.append(term * terms_mult_or_add[index + 1])
                skip = True
            elif index != len(self.operations) and self.operations[index] == "/":
                terms_add.append(term / terms_mult_or_add[index + 1])
                skip = True
            else:
                terms_add.append(term)
        while "*" in self.operations:
            self.operations.remove("*")
        while "/" in self.operations:
            self.operations.remove("/")
        if len(terms_add) == 1:
            return terms_add[0]
        total = terms_add[0]
        for index, term in enumerate(terms_add):
            if index == 0:
                continue
            total += term
        return total

    def apply_solve(self, value: Number) -> Number:
        return self.apply(value).solve()

    def plot(self, limit: float, step: float, title: str = "") -> None:
        _, ax = plt.subplots()  # type:ignore
        ax.axhline(y=0, color="black", linewidth=1)  # type:ignore
        ax.axvline(x=0, color="black", linewidth=1)  # type:ignore
        ax.set_xlim(-1, limit)
        ax.grid(True)  # type:ignore
        ax.set_xlabel("x")  # type:ignore
        ax.set_ylabel("y")  # type:ignore
        ax.set_title(title)  # type:ignore
        legend_elements = [
            Patch(facecolor=COLOR_TABLE[x][y], label=f"x = {x}; y = {y}")
            for x in SIGNS_LIST
            for y in SIGNS_LIST
        ]
        ax.legend(  # type:ignore
            handles=legend_elements,
            title="Combinação de sinais",
            loc="upper left",
            bbox_to_anchor=(1.02, 1),
        )
        plt.tight_layout()
        x_abs: float = 0
        while x_abs <= limit:
            for sign in SIGNS_LIST:
                try:
                    y = equation.apply_solve(Number(sign, x_abs))
                except ZeroDivisionError:
                    print("division by 0")
                    x_abs += step
                    continue
                color = COLOR_TABLE[sign][y.sign]
                ax.scatter(x_abs, y.value, c=color)  # type:ignore
                x_abs += step
        plt.show()  # type:ignore

    def __str__(self) -> str:
        formula = ""
        for index, term in enumerate(self.terms):
            if index != 0:
                formula += self.operations[index - 1]
            if isinstance(term, Expression):
                formula += f"({term})"
            else:
                formula += str(term)
        return formula


def expression_builder(formula: str) -> Expression:
    if not formula:
        return Expression([], [])
    index = 0
    terms: list[Number | Expression] = []
    operations: list[MATH_OPERATIONS] = []
    digits = "0123456789.x"
    waits_sign = True
    waits_number = False
    sign: MATH_SIGN = "+"
    number = ""
    while index < len(formula):
        char = formula[index]
        if char == "(":
            expression = expression_builder(formula[index + 1 :])
            terms.append(expression)
            index += len(str(expression)) + 2
            waits_number = True
            waits_sign = False
            continue
        if char == ")":
            if waits_number and number:
                value: float | Literal["x"] = 0
                if number == "x":
                    value = "x"
                else:
                    value = float(number)
                terms.append(Number(sign, value))
            return Expression(terms, operations)
        if waits_sign:
            if char not in SIGNS_LIST:
                raise TypeError(f"expect sign at {formula}, index {index}")
            sign = char  # type:ignore
            waits_sign = False
            waits_number = True
            index += 1
            continue
        if waits_number:
            if char == "x":
                number = "x"
                index += 1
                continue
            if char in digits:
                number += char
                waits_sign = False
                waits_number = True
                index += 1
                continue
            if char in OPERATIONS_LIST:
                if number:
                    value = 0
                    if number == "x":
                        value = "x"
                    else:
                        value = float(number)
                    terms.append(Number(sign, value))
                sign = "+"
                number = ""
                operations.append(char)  # type: ignore
                waits_sign = True
                waits_number = False
                index += 1
                continue
            raise TypeError(f"expect number or operation at {formula}, index {index}")
        raise TypeError(f"unknown char at {formula}, index {index}")
    if waits_number and number:
        value = 0
        if number == "x":
            value = "x"
        else:
            value = float(number)
        terms.append(Number(sign, value))
    return Expression(terms, operations)


def random_equation(
    min_value: int = 1,
    max_value: int = 5,
    terms_max: int = 1,
    depth_max: int = 1,
    deepness: int = 0,
) -> Expression:
    import random

    terms: list[Number | Expression] = []
    operations: list[MATH_OPERATIONS] = []
    if terms_max == 0:
        return Expression([], [])
    if depth_max == deepness:
        sign = SIGNS_LIST[random.randint(0, 2)]
        number = random.randint(min_value, max_value)
        return Expression([Number(sign, number)], [])
    while True:
        choice = random.randint(0, 3)
        if choice == 0:
            if len(terms) > 0:
                break
            else:
                continue
        elif choice == 1:
            sign = SIGNS_LIST[random.randint(0, 2)]
            number = random.randint(min_value, max_value)
            terms.append(Number(sign, number))
        elif choice == 2:
            sign = SIGNS_LIST[random.randint(0, 2)]
            terms.append(Number(sign, "x"))
        else:
            equation = random_equation(
                min_value, max_value, terms_max, depth_max, deepness + 1
            )
            if len(equation.terms) == 1:
                terms.append(equation.terms[0])
            else:
                terms.append(equation)
        operations.append(OPERATIONS_LIST[random.randint(0, 2)])
        if len(terms) >= terms_max:
            break
    if len(terms) >= len(operations):
        operations.pop()
    return Expression(terms, operations)


# equation = expression_builder("+2*(+3*+x+|1*(+4+|1*(+x+|2)))")
# equation = expression_builder("+3*(+2*+x+|1*(+x+|4))+|5")
# equation = expression_builder("+2*+x^+2+|4*+x+-5")
# equation = random_equation(1, 5, 5, 5)
equation = expression_builder("+1/+x")
print(equation)
equation.plot(10, 0.01, str(equation))
