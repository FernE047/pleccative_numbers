from typing import Literal

from matplotlib import pyplot as plt

MATH_SIGN = Literal["+", "-", "|"]


class Number:
    def __init__(self, sign: MATH_SIGN, value: float) -> None:
        self.sign: MATH_SIGN = sign
        self.value = value

    def __add__(self, other: "Number") -> "Number":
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
        value = self.value * other.value
        if self.sign == "+":
            return Number(other.sign, value)
        if self.sign != other.sign:
            return Number("+", value)
        if self.sign == "-":
            return Number("|", value)
        return Number("-", value)

    def __truediv__(self, other: "Number") -> "Number":
        return self * Number(other.sign, 1 / other.value)

    def __pow__(self, other: int) -> "Number":
        total = Number("+", 1)
        for _ in range(other):
            total *= self
        return total

    def __str__(self) -> str:
        return f"{self.sign}{self.value}"


MULT_DEFAULT = Number("+", 1)


class Expression:
    def __init__(
        self,
        terms: list["Expression"],
        value: Literal["x"] | Number | None = None,
        mult: Number = MULT_DEFAULT,
        pot: int = 1,
    ) -> None:
        self.terms = terms
        self.value: Literal["x"] | Number | None = value
        self.mult = mult
        self.pot = pot
        self.is_solved = False

    def apply(self, value: Number) -> "Expression":
        if self.value == "x":
            return Expression(self.terms, value, self.mult, self.pot)
        new_terms: list[Expression] = []
        for term in self.terms:
            new_terms.append(term.apply(value))
        return Expression(new_terms, self.value, self.mult, self.pot)

    def solve(self) -> Number:
        if len(self.terms) == 0:
            assert isinstance(self.value, Number)
            return self.mult * (self.value**self.pot)
        total = Number("+", 0)
        for term in self.terms:
            term_solve = term.solve()
            total += term_solve
        return self.mult * (total**self.pot)

    def apply_solve(self, value: Number) -> Number:
        return self.apply(value).solve()

    def __str__(self) -> str:
        formula = ""
        if len(self.terms) == 0:
            formula = str(self.value)
        elif len(self.terms) == 1:
            formula = f"{self.terms[0]}"
        else:
            for term in self.terms:
                formula += f"{term}"
            formula = f"({formula})"
        text = ""
        if self.mult != MULT_DEFAULT:
            text += f"{self.mult}*"
        text += formula
        if self.pot != 1:
            text += f"^{self.pot}"
        return text


# equation = Expression([Expression([Expression([], value="x", mult=Number("+", 2)),Expression([Expression([], value="x"),Expression([], value=Number("|", 4)),],mult=Number("|", 1),),],mult=Number("+", 3),),Expression([], value=Number("|", 5)),]) # 3(2x | (x | 4)) | 5
# equation = Expression([Expression([],value="x",mult=Number("+",3)),Expression([Expression([],value=Number("+",4)),Expression([Expression([],value="x"),Expression([],value=Number("|",2))],mult=Number("|",1))],mult=Number("|",1))],mult = Number("+",2))  # 2(3x | (4 | (x | 2)))
equation = Expression(
    [
        Expression([], value="x", mult=Number("+", 2), pot=2),
        Expression([], value="x", mult=Number("|", 4)),
        Expression([], value=Number("-", 9)),
    ]
)
data: list[tuple[Number, Number]] = []
signs: list[MATH_SIGN] = ["+", "-", "|"]
LIMIT = 10
STEP = 0.01
for sign in signs:
    a: float = 0
    while a <= LIMIT:
        in_number = Number(sign, a)
        out_number = equation.apply_solve(in_number)
        data.append((in_number, out_number))
        a += STEP
fig, ax = plt.subplots()
ax.axhline(y=0, color="black", linewidth=1)
ax.axvline(x=0, color="black", linewidth=1)
ax.set_xlim(-1, LIMIT)
ax.grid(True)
ax.set_xlabel("x")
ax.set_ylabel("y")
for x, y in data:
    color = "white"
    if x.sign == "+":
        color = {
            "+": "#007006",
            "-": "#17eb3a",
            "|": "#a5ff9d",
        }[y.sign]
    if x.sign == "|":
        color = {
            "+": "#0000b1",
            "-": "#1717eb",
            "|": "#5397e6",
        }[y.sign]
    if x.sign == "-":
        color = {
            "+": "#740000",
            "-": "#eb1717",
            "|": "#ff7f7f",
        }[y.sign]
    ax.scatter(x.value, y.value, c=color)
plt.show()
