from typing import Literal

from matplotlib import pyplot as plt
from matplotlib.patches import Patch

MATH_SIGN = Literal["+", "-", "|"]
SIGNS_LIST: list[MATH_SIGN] = ["+", "-", "|"]
MATH_OPERATIONS = Literal["+", "-", "*", "/", "^"]
OPERATIONS_LIST: list[MATH_OPERATIONS] = ["+", "-", "*", "/", "^"]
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

    def apply(self, number: "Number|Superposition") -> "Number|Superposition":
        if isinstance(number, Number):
            if self.value == "x":
                return Number(number.sign, number.value)
            return self.copy()
        return number.copy()

    def __add__(self, other: "Number|Superposition") -> "Number|Superposition":
        if isinstance(other, Number):
            if self.value == "x":
                raise TypeError("the variable x doesn't have a value")
            if other.value == "x":
                raise TypeError("the variable x doesn't have a value")
            if self.sign == other.sign:
                return Number(self.sign, self.value + other.value)
            elif self.value >= other.value:
                return Number(self.sign, self.value - other.value)
            return Number(other.sign, other.value - self.value)
        return other + self

    def __sub__(self, other: "Number|Superposition|Expression") -> "Number|Superposition":
        if isinstance(other, Expression):
            raise TypeError("an expression can't subtract")
        if isinstance(other, Number):
            if self.value == "x":
                raise TypeError("the variable x doesn't have a value")
            if other.value == "x":
                raise TypeError("the variable x doesn't have a value")
            if self.sign != other.sign:
                return Number(self.sign, self.value + other.value)
            if self.value >= other.value:
                return Number(self.sign, self.value - other.value)
            results: set[Number|Expression] = set()
            value = abs(self.value - other.value)
            for sign in SIGNS_LIST:
                if sign == self.sign:
                    continue
                results.add(Number(sign, value))
            return Superposition(results)
        results = set()
        for number in other.results:
            result = self - number
            if isinstance(result, Number):
                results.add(result)
            else:
                results.union(result.results)
        if len(results) == 1:
            number = next(iter(results))
            if isinstance(number, Expression):
                raise TypeError("an expression can't be the return of a subtract")
            return number
        return Superposition(results)

    def __mul__(self, other: "Number|Superposition") -> "Number|Superposition":
        if isinstance(other, Number):
            if self.value == "x":
                raise TypeError("the variable x doesn't have a value")
            if other.value == "x":
                raise TypeError("the variable x doesn't have a value")
            value = self.value * other.value
            return Number(MULTIPLICATION_TABLE[self.sign][other.sign], value)
        results: set[Number|Expression] = set()
        for number in other.results:
            if isinstance(number, Expression):
                raise TypeError("an expression can't multiply")
            result = self * number
            if isinstance(result, Number):
                results.add(result)
            else:
                results.union(result.results)
        if len(results) == 1:
            number = next(iter(results))
            if isinstance(number, Expression):
                raise TypeError("an expression can't be the return of a subtract")
            return number
        return Superposition(results)

    def __truediv__(self, other: "Number|Superposition") -> "Number|Superposition":
        if isinstance(other, Number):
            if other.value == "x":
                raise TypeError("the variable x doesn't have a value")
            return self * Number(other.sign, 1 / other.value)
        results: set[Number|Expression] = set()
        for number in other.results:
            if isinstance(number, Expression):
                raise TypeError("an expression can't divide")
            result = self / number
            if isinstance(result, Number):
                results.add(result)
            else:
                results.union(result.results)
        if len(results) == 1:
            number = next(iter(results))
            if isinstance(number, Expression):
                raise TypeError("an expression can't be the return of a subtract")
            return number
        return Superposition(results)

    def __pow__(self, other: "Number|Superposition") -> "Number|Superposition":
        if isinstance(other, Number):
            if other.sign != "+":
                raise TypeError("we only allow power to sign + for now")
            if isinstance(other.value, float) and not other.value.is_integer():
                raise TypeError("we only allow integer values for now")
            pot = 0
            pot = int(other.value)
            total: Number | Superposition = Number("+", 1)
            for _ in range(pot):
                total *= self
            return total
        results: set[Number|Expression] = set()
        for number in other.results:
            if isinstance(number, Expression):
                raise TypeError("an expression can't exponentiate")
            result = self**number
            if isinstance(result, Number):
                results.add(result)
            else:
                results.union(result.results)
        if len(results) == 1:
            number = next(iter(results))
            if isinstance(number, Expression):
                raise TypeError("an expression can't be the return of a subtract")
            return number
        return Superposition(results)

    def __str__(self) -> str:
        if self.value == "x":
            return f"{self.sign}{self.value}"
        if isinstance(self.value, float) and float.is_integer(self.value):
            return f"{self.sign}{int(self.value)}"
        return f"{self.sign}{self.value}"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Number):
            return False
        if self.sign != other.sign:
            return False
        return self.value == other.value

    def __ne__(self, other: object) -> bool:
        return not self == other

    def __hash__(self) -> int:
        return hash(str(self))

    def copy(self) -> "Number":
        return Number(self.sign, self.value)


class Superposition:
    def __init__(self, results: set["Number|Expression"]) -> None:
        self.results = results

    def apply(self, number: "Number|Superposition") -> "Superposition":
        results: set[Number | Expression] = set()
        for result in self.results:
            result.apply(number)
            results.add(result.copy())
        return Superposition(results)

    def solve(self) -> "Number|Superposition":
        results: set[Number|Expression] = set()
        for result in self.results:
            if isinstance(result, Expression):
                solution = result.solve()
                if isinstance(solution, Superposition):
                    results = results.union(solution.results)
                    continue
            results.add(result.copy())
        return Superposition(results)

    def __add__(self, other: "Number|Superposition") -> "Number|Superposition":
        raise NotImplementedError("not implemented yet")  # TODO

    def __sub__(self, other: "Number|Superposition") -> "Number|Superposition":
        raise NotImplementedError("not implemented yet")  # TODO

    def __mul__(self, other: "Number|Superposition") -> "Number|Superposition":
        raise NotImplementedError("not implemented yet")  # TODO

    def __truediv__(self, other: "Number|Superposition") -> "Number|Superposition":
        raise NotImplementedError("not implemented yet")  # TODO

    def __pow__(self, other: "Number|Superposition") -> "Number|Superposition":
        raise NotImplementedError("not implemented yet")  # TODO

    def copy(self) -> "Superposition":
        results: set[Number|Expression] = set()
        for result in self.results:
            results.add(result.copy())
        return Superposition(results)

    def __str__(self) -> str:
        terms = ",".join([str(r) for r in self.results])
        return f"{{{terms}}}"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Superposition):
            return False
        if len(self.results) != len(other.results):
            return False
        for r_01, r_02 in zip(self.results, other.results):
            if r_01 != r_02:
                return False
        return True

    def __ne__(self, other: object) -> bool:
        return not self == other


class Expression:
    def __init__(
        self,
        terms: list["Number|Superposition|Expression"],
        operations: list[MATH_OPERATIONS],
    ) -> None:
        self.terms = terms
        self.operations = operations
        if len(self.terms) != len(self.operations) + 1:
            raise TypeError("there must be exactly one less operation than terms")

    def apply(self, value: Number | Superposition) -> "Expression":
        new_terms: list[Expression | Number | Superposition] = []
        for term in self.terms:
            new_terms.append(term.apply(value))
        return Expression(new_terms, self.operations.copy())

    def solve(self) -> Number | Superposition:
        terms_solved: list[Number | Superposition] = []
        for term in self.terms:
            if not isinstance(term, Number):
                terms_solved.append(term.solve())
            else:
                terms_solved.append(term)
        if len(terms_solved) == 1:
            return terms_solved[0]
        terms_mult_or_add: list[Number | Superposition] = []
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
        terms_add: list[Number | Superposition] = []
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
        total: Number | Superposition = terms_add[0]
        for index, term in enumerate(terms_add):
            if index == 0:
                continue
            if self.operations[index - 1] == "+":
                total += term
            else:
                total -= term
        return total

    def apply_solve(self, value: Number | Superposition) -> Number | Superposition:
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
                results: set[Number] = set()
                if not isinstance(y, Superposition):
                    results.add(y)
                else:
                    results = y.results
                for result in results:
                    color = COLOR_TABLE[sign][result.sign]
                    ax.scatter(x_abs, result.value, c=color)  # type:ignore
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

    def copy(self) -> "Expression":
        terms = [t.copy() for t in self.terms]
        return Expression(terms, self.operations.copy())

    def __ne__(self, other: object) -> bool:
        return not self == other

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Expression):
            return False
        if len(self.operations) != len(other.operations):
            return False
        if len(self.terms) != len(other.terms):
            return False
        for op_01, op_02 in zip(self.operations, other.operations):
            if op_01 != op_02:
                return False
        for terms_01, terms_02 in zip(self.terms, other.terms):
            if terms_01 != terms_02:
                return False
        return True

    def __hash__(self) -> int:
        return hash(str(self))

def expression_builder(formula: str) -> Expression:
    if not formula:
        return Expression([], [])
    index = 0
    terms: list[Number | Superposition | Expression] = []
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

    terms: list[Number | Superposition | Expression] = []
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
equation = expression_builder("+1-+x+|2")
print(equation)
equation.plot(10, 0.01, str(equation))
