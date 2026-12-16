from typing import Literal

from matplotlib import pyplot as plt
from matplotlib.patches import Patch

MATH_SIGN = Literal["+", "-", "|"]
MATH_OPERATIONS = Literal["+", "*", "/", "^"]
SIGNS: list[MATH_SIGN] = ["+", "-", "|"]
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
        elif self.value > other.value:
            return Number(self.sign, self.value - other.value)
        return Number(other.sign, other.value - self.value)

    def __sub__(self, other: "Number") -> None:
        raise NotImplementedError(
            "subtraction on pleccatives can give two valid answers"
        )

    def __mul__(self, other: "Number") -> "Number":
        if self.value == "x":
            raise TypeError("the variable x doesn't have a value")
        if other.value == "x":
            raise TypeError("the variable x doesn't have a value")
        value = self.value * other.value
        return Number(MULTIPLICATION_TABLE[self.sign][other.sign],value)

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
            else:
                terms_add.append(term)
        while "*" in self.operations:
            self.operations.remove("*")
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

    def plot(self, limit: float, step: float) -> None:
        _, ax = plt.subplots() #type:ignore
        ax.axhline(y=0, color="black", linewidth=1)  # type:ignore
        ax.axvline(x=0, color="black", linewidth=1)  # type:ignore
        ax.set_xlim(-1, limit)
        ax.grid(True)  # type:ignore
        ax.set_xlabel("x")  # type:ignore
        ax.set_ylabel("y")  # type:ignore
        legend_elements = [
            Patch(facecolor=COLOR_TABLE[x][y], label=f"x = {x}; y = {y}")
            for x in SIGNS
            for y in SIGNS
        ]
        ax.legend(  # type:ignore
            handles=legend_elements,
            title="Combinação de sinais",
            loc="upper left",
            bbox_to_anchor=(1.02, 1),
        )
        plt.tight_layout()
        limit = 10
        step = 0.01
        for sign in SIGNS:
            x_abs: float = 0
            while x_abs <= limit:
                y = equation.apply_solve(Number(sign, x_abs))
                x_abs += step
                color = COLOR_TABLE[sign][y.sign]
                ax.scatter(x_abs, y.value, c=color)  # type:ignore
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


# equation = Expression([Number("+",2),Number("+","x"),Number("+",2),Number("|",4),Number("+","x"),Number("-",10),],["*", "^", "+", "*", "+"],)# +2x²|4x-5
# equation = Expression([Number("+", 2),Expression([Number("+", 3),Number("+", "x"),Number("|", 1),Expression([Number("+", 4),Number("|", 1),Expression([Number("+", "x"),Number("|", 2),],["+"],),],["+", "*"],),],["*", "+", "*"],),],["*"],)  # 2(3x | (4 | (x | 2)))
# 3(2x | (x | 4)) | 5
equation = Expression(
    [
        Number("+", 3),
        Expression(
            [
                Number("+", 2),
                Number("+", "x"),
                Number("|", 1),
                Expression(
                    [
                        Number("+", "x"),
                        Number("|", 4),
                    ],
                    ["+"],
                ),
            ],
            ["*", "+", "*"],
        ),
        Number("|", 5),
    ],
    ["*", "+"],
)
print(equation)
equation.plot(10, 0.01)
