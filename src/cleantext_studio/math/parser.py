from __future__ import annotations

import re

from .ast import (
    Cases,
    FormulaNode,
    Fraction,
    Function,
    GreekLetter,
    Group,
    Identifier,
    Limit,
    MathAccent,
    MathDelimiter,
    MathStyled,
    Matrix,
    Nary,
    Number,
    Operator,
    Relation,
    Root,
    Sequence,
    Subscript,
    SubSuperscript,
    Superscript,
    Text,
    within_depth_limit,
)

GREEK = {
    "alpha": "\u03b1",
    "beta": "\u03b2",
    "gamma": "\u03b3",
    "Gamma": "\u0393",
    "delta": "\u03b4",
    "Delta": "\u0394",
    "epsilon": "\u03b5",
    "varepsilon": "\u03f5",
    "eta": "\u03b7",
    "lambda": "\u03bb",
    "Lambda": "\u039b",
    "mu": "\u03bc",
    "nu": "\u03bd",
    "kappa": "\u03ba",
    "Pi": "\u03a0",
    "pi": "\u03c0",
    "phi": "\u03c6",
    "varphi": "\u03d5",
    "sigma": "\u03c3",
    "Sigma": "\u03a3",
    "xi": "\u03be",
    "omega": "\u03c9",
    "Omega": "\u03a9",
    "theta": "\u03b8",
    "tau": "\u03c4",
    "nabla": "\u2207",
    "partial": "\u2202",
    "hbar": "\u210f",
    "infty": "\u221e",
}
OPERATORS = {
    "times": "\u00d7",
    "div": "\u00f7",
    "cdot": "\u00b7",
    "pm": "\u00b1",
    "mid": "|",
    "cap": "\u2229",
    "cup": "\u222a",
    "sim": "\u223c",
    "top": "\u22a4",
    "quad": " ",
    "qquad": "  ",
    "cdots": "\u22ef",
    "ldots": "\u2026",
    "langle": "\u27e8",
    "rangle": "\u27e9",
    ",": " ",
    ":": " ",
    ";": " ",
    "!": "",
}
RELATIONS = {
    "le": "\u2264",
    "leq": "\u2264",
    "ge": "\u2265",
    "geq": "\u2265",
    "ne": "\u2260",
    "neq": "\u2260",
    "approx": "\u2248",
    "propto": "\u221d",
    "in": "\u2208",
    "to": "\u2192",
    "Rightarrow": "\u21d2",
    "equiv": "\u2261",
}
FUNCTIONS = {"ln", "log", "exp", "sin", "cos", "tan", "max", "min", "zeta"}
FUNCTIONS.update({"softmax"})
STYLES = {
    "mathbf": "bold",
    "boldsymbol": "bold",
    "mathcal": "script",
    "mathrm": "roman",
    "mathit": "italic",
    "mathbb": "double-struck",
}
# Preserve accents in the shared formula AST instead of stripping them before
# export.  That avoids the partial-formula output caused by flat replacements.
ACCENTS = {
    "hat": "hat",
    "bar": "bar",
    "overline": "bar",
    "vec": "vec",
    "dot": "dot",
    "tilde": "tilde",
    "underline": "underline",
}
DELIMITER_COMMANDS = {
    ".": "",
    "lbrace": "{",
    "rbrace": "}",
    "langle": "\u27e8",
    "rangle": "\u27e9",
    "vert": "|",
}
ENVIRONMENT = re.compile(r"^\\begin\{([^}]+)\}([\s\S]*)\\end\{\1\}$")


class FormulaParseError(ValueError):
    pass


class FormulaParser:
    """Parse a bounded, non-executable LaTeX subset into a safe AST."""

    def parse(self, source: str) -> FormulaNode:
        source = source.strip()
        if not source:
            raise FormulaParseError("formula is empty")
        if len(source) > 20_000:
            raise FormulaParseError("formula exceeds the safe length limit")
        try:
            node = self._parse(source)
        except RecursionError as exc:
            raise FormulaParseError("formula nesting limit") from exc
        if len(source) >= 64 and not within_depth_limit(node):
            raise FormulaParseError("formula nesting limit")
        return node

    def _parse(self, source: str) -> FormulaNode:
        environment = ENVIRONMENT.fullmatch(source)
        if environment:
            return self._environment(environment.group(1), environment.group(2))
        self.source = source
        self.position = 0
        node = self._sequence()
        if self.position != len(self.source):
            raise FormulaParseError(f"unexpected formula input at {self.position}")
        return self._bind_semantic_operators(node)

    def _sequence(self, stop: str | None = None, stop_command: str | None = None) -> FormulaNode:
        children: list[FormulaNode] = []
        while self.position < len(self.source):
            char = self.source[self.position]
            if stop and char == stop:
                break
            if stop_command and self.source.startswith(f"\\{stop_command}", self.position):
                break
            if char.isspace():
                self.position += 1
                continue
            atom = self._atom()
            subscript: FormulaNode | None = None
            exponent: FormulaNode | None = None
            while self.position < len(self.source) and self.source[self.position] in "_^":
                marker = self.source[self.position]
                self.position += 1
                if (marker == "_" and subscript is not None) or (marker == "^" and exponent is not None):
                    raise FormulaParseError("duplicate script without an owner group")
                script = self._script()
                if marker == "_":
                    subscript = script
                else:
                    exponent = script
            if isinstance(atom, (Nary, Limit)):
                atom.lower = subscript
                atom.upper = exponent
            elif subscript and exponent:
                atom = SubSuperscript(atom, subscript, exponent)
            elif subscript:
                atom = Subscript(atom, subscript)
            elif exponent:
                atom = Superscript(atom, exponent)
            children.append(atom)
        return children[0] if len(children) == 1 else Sequence(children)

    def _script(self) -> FormulaNode:
        self._skip_spaces()
        if self.position >= len(self.source) or self.source[self.position] in "^_}":
            raise FormulaParseError("missing script value")
        if self.source[self.position] == "{":
            return self._group()
        return self._atom()

    def _group(self) -> FormulaNode:
        self.position += 1
        content = self._sequence("}")
        if self.position >= len(self.source) or self.source[self.position] != "}":
            raise FormulaParseError("unclosed formula group")
        self.position += 1
        return Group(content)

    def _required_group(self) -> FormulaNode:
        self._skip_spaces()
        if self.position >= len(self.source) or self.source[self.position] != "{":
            raise FormulaParseError("command requires a group")
        return self._group()

    def _required_argument(self) -> FormulaNode:
        """Read a TeX command argument that may be a group or one atom."""
        self._skip_spaces()
        if self.position >= len(self.source):
            raise FormulaParseError("command requires an argument")
        if self.source[self.position] == "{":
            return self._group()
        return self._atom()

    def _atom(self) -> FormulaNode:
        char = self.source[self.position]
        if char == "{":
            return self._group()
        if char == "\\":
            return self._command()
        number = re.match(r"\d+(?:\.\d+)?|\.\d+", self.source[self.position :])
        if number:
            self.position += len(number.group())
            return Number(number.group())
        if char.isalpha():
            end = self.position + 1
            while end < len(self.source) and self.source[end].isalpha():
                end += 1
            value = self.source[self.position : end]
            self.position = end
            return Identifier(value)
        if char in {"\u2211", "\u222b", "\u221e"}:
            self.position += 1
            return Identifier(char)
        self.position += 1
        if char in "=<>\u2264\u2265\u2260\u2248\u221d":
            return Relation(char)
        return Operator(char)

    def _command(self) -> FormulaNode:
        self.position += 1
        if self.position < len(self.source) and not self.source[self.position].isalpha():
            value = self.source[self.position]
            self.position += 1
            return Operator(OPERATORS.get(value, value))
        match = re.match(r"[A-Za-z]+", self.source[self.position :])
        if not match:
            raise FormulaParseError("invalid command")
        name = match.group()
        self.position += len(name)
        if name == "frac":
            return Fraction(self._required_group(), self._required_group())
        if name == "sqrt":
            degree = None
            self._skip_spaces()
            if self.position < len(self.source) and self.source[self.position] == "[":
                self.position += 1
                degree = self._sequence("]")
                if self.position >= len(self.source) or self.source[self.position] != "]":
                    raise FormulaParseError("unclosed root degree")
                self.position += 1
            return Root(self._required_group(), degree)
        if name in {"text", "operatorname"}:
            return Text(self._raw_group())
        if name in STYLES:
            return MathStyled(STYLES[name], self._required_group())
        if name in ACCENTS:
            return MathAccent(ACCENTS[name], self._required_argument())
        if name in GREEK:
            return GreekLetter(name, GREEK[name])
        if name in OPERATORS:
            return Operator(OPERATORS[name])
        if name in RELATIONS:
            return Relation(RELATIONS[name])
        if name == "lim":
            return Limit("lim", Sequence([]))
        if name in {"sum", "int", "iint", "prod"}:
            symbol = {
                "sum": "\u2211",
                "int": "\u222b",
                "iint": "\u222c",
                "prod": "\u220f",
            }[name]
            return Nary(symbol, Sequence([]))
        if name in FUNCTIONS:
            return Function(name)
        if name == "tag":
            # Equation numbers are also extracted into MathBlockData metadata;
            # keeping the command parseable prevents a valid formula from
            # falling back when it reaches the parser directly.
            return Text(f"({self._raw_group()})")
        if name == "left":
            begin = self._delimiter()
            content = self._sequence(stop_command="right")
            if not self.source.startswith("\\right", self.position):
                raise FormulaParseError("unclosed \\left delimiter")
            self.position += len("\\right")
            end = self._delimiter()
            return MathDelimiter(begin, content, end)
        if name == "right":
            raise FormulaParseError("unpaired \\right delimiter")
        raise FormulaParseError(f"unsupported command: {name}")

    def _delimiter(self) -> str:
        self._skip_spaces()
        if self.position >= len(self.source):
            raise FormulaParseError("missing delimiter")
        if self.source[self.position] != "\\":
            value = self.source[self.position]
            self.position += 1
            return "" if value == "." else value
        self.position += 1
        if self.position == len(self.source):
            raise FormulaParseError("missing escaped delimiter")
        match = re.match(r"[A-Za-z]+", self.source[self.position :])
        if not match:
            value = self.source[self.position]
            self.position += 1
            return value
        name = match.group()
        self.position += len(name)
        return DELIMITER_COMMANDS.get(name, name)

    def _raw_group(self) -> str:
        self._skip_spaces()
        if self.position >= len(self.source) or self.source[self.position] != "{":
            raise FormulaParseError("text requires a group")
        start = self.position + 1
        depth = 1
        index = start
        while index < len(self.source) and depth:
            if self.source[index] == "{":
                depth += 1
            elif self.source[index] == "}":
                depth -= 1
            index += 1
        if depth:
            raise FormulaParseError("unclosed text group")
        self.position = index
        return self.source[start : index - 1]

    def _environment(self, name: str, body: str) -> FormulaNode:
        if name in {"equation", "equation*"}:
            return self.parse(body.replace("&", "").replace(r"\\", " "))
        if name in {"align", "align*", "aligned", "gather", "gather*"}:
            # Keep each display row structural: emitting a matrix is safer than
            # treating TeX row separators as literal backslashes.
            return Matrix(self._rows(body), "")
        if name in {"matrix", "pmatrix", "bmatrix"}:
            delimiter = {"matrix": "", "pmatrix": "()", "bmatrix": "[]"}[name]
            return Matrix(self._rows(body), delimiter)
        if name == "cases":
            return Cases(self._rows(body))
        raise FormulaParseError(f"unsupported environment: {name}")

    def _rows(self, body: str) -> list[list[FormulaNode]]:
        return [
            [FormulaParser().parse(cell.strip()) for cell in row.split("&")]
            for row in re.split(r"\\\\", body.strip())
            if row.strip()
        ]

    def _skip_spaces(self) -> None:
        while self.position < len(self.source) and self.source[self.position].isspace():
            self.position += 1

    def _bind_semantic_operators(self, node: FormulaNode) -> FormulaNode:
        """Attach bounds and operands to semantic operators before returning the AST."""
        if isinstance(node, Group):
            node.content = self._bind_semantic_operators(node.content)
            return node
        if isinstance(node, MathStyled):
            node.content = self._bind_semantic_operators(node.content)
            return node
        if isinstance(node, MathAccent):
            node.content = self._bind_semantic_operators(node.content)
            return node
        if isinstance(node, MathDelimiter):
            node.content = self._bind_semantic_operators(node.content)
            return node
        if isinstance(node, Fraction):
            node.numerator = self._bind_semantic_operators(node.numerator)
            node.denominator = self._bind_semantic_operators(node.denominator)
            return node
        if isinstance(node, Root):
            node.radicand = self._bind_semantic_operators(node.radicand)
            if node.degree is not None:
                node.degree = self._bind_semantic_operators(node.degree)
            return node
        if isinstance(node, (Superscript, Subscript, SubSuperscript)):
            node.base = self._bind_semantic_operators(node.base)
            if isinstance(node, (Subscript, SubSuperscript)):
                node.subscript = self._bind_semantic_operators(node.subscript)
            if isinstance(node, (Superscript, SubSuperscript)):
                node.exponent = self._bind_semantic_operators(node.exponent)
            if isinstance(node.base, (Nary, Limit)):
                if isinstance(node, (Subscript, SubSuperscript)):
                    node.base.lower = node.subscript
                if isinstance(node, (Superscript, SubSuperscript)):
                    node.base.upper = node.exponent
                return node.base
            return node
        if isinstance(node, (Nary, Limit)):
            node.body = self._bind_semantic_operators(node.body)
            if node.lower is not None:
                node.lower = self._bind_semantic_operators(node.lower)
            if node.upper is not None:
                node.upper = self._bind_semantic_operators(node.upper)
            return node
        if isinstance(node, (Matrix, Cases)):
            node.rows = [
                [self._bind_semantic_operators(cell) for cell in row]
                for row in node.rows
            ]
            return node
        if not isinstance(node, Sequence):
            return node

        children = [self._bind_semantic_operators(child) for child in node.children]
        for index in range(len(children) - 1, -1, -1):
            operator = children[index]
            if not isinstance(operator, (Nary, Limit)) or not self._empty(operator.body):
                continue
            end = index + 1
            while end < len(children) and not self._operand_boundary(children[end]):
                end += 1
            if end == index + 1:
                continue
            operand = children[index + 1 : end]
            operator.body = operand[0] if len(operand) == 1 else Sequence(operand)
            del children[index + 1 : end]
        return children[0] if len(children) == 1 else Sequence(children)

    @staticmethod
    def _empty(node: FormulaNode) -> bool:
        return isinstance(node, Sequence) and not node.children

    @staticmethod
    def _operand_boundary(node: FormulaNode) -> bool:
        return isinstance(node, Relation) or (
            isinstance(node, Operator) and node.value in {"+", "-", "\u00b1"}
        )
