"""
Structural models: parse equations, map their symbols to columns, and
turn the result into a fast numpy log-likelihood with exact gradients.

The pipeline is split so the expensive symbolic work happens once:

1. :func:`parse` (``structural_model`` node) -- text to sympy, syntax only.
2. :func:`compile_mapped` (``structural_map`` node) -- decide which symbol
   is data and which is a parameter, differentiate, run ``cse`` and emit
   **numpy source text**. Stored as a string so the object pickles (the
   engine's disk cache); compiled lazily with ``exec``.
3. :class:`Problem` (``structural_estimate``) -- bind a DataFrame and
   evaluate the log-likelihood/posterior for *C* parameter vectors at
   once (``(C, 1)`` parameters broadcast against ``(n,)`` data), so every
   chain or walker of a sampler costs one numpy call.

Each equation reads ``lhs = rhs + e``; its residual is ``r = lhs - rhs``
with the error term removed. The endogenous variables ``Y`` are the data
symbols on the left-hand sides, one per equation, and the likelihood of
the observed ``Y`` carries the change-of-variables term
``sum_t log|det dr/dY|`` (FIML), so a simultaneous system is estimated
consistently.
"""

from __future__ import annotations

import ast
import keyword
import math
import re
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from ruyso_app.structural import PARAMETER
ERROR_FAMILIES = ("normal", "normal_correlated", "student_t")
FUNCTIONS = ("exp", "log", "sqrt", "abs", "sin", "cos", "tanh")
#: Names that are error terms rather than data or parameters.
_ERROR_NAME = re.compile(r"^(?:e|eps|epsilon|u)(?:\d+|_\w+)?$")
_LOG_2PI = math.log(2.0 * math.pi)


class StructuralError(ValueError):
    """A problem with the equations, the mapping or the data, worded for the user."""


def is_error_name(name: str) -> bool:
    return bool(_ERROR_NAME.match(name))


# --------------------------------------------------------------------------
# 1. parse
# --------------------------------------------------------------------------


@dataclass
class Equation:
    line: int
    source: str
    lhs: Any  # sympy expression
    rhs: Any  # sympy expression, error term removed
    error: str | None


@dataclass
class StructuralSpec:
    """The parsed equations: syntax only, no data roles yet."""

    text: str
    errors: str
    equations: list[Equation]
    #: Every name except error terms, in order of first appearance.
    symbols: list[str]
    #: lag symbol name -> (base symbol, k)
    lags: dict[str, tuple[str, int]]

    @property
    def ruyso_symbols(self) -> list[str]:
        """Rows of ``structural_map``'s mapping table (read by the UI)."""
        return list(self.symbols)

    def __repr__(self) -> str:
        return f"StructuralSpec({len(self.equations)} equation(s), symbols={self.symbols}, errors={self.errors!r})"


def parse(text: str, errors: str = "normal") -> StructuralSpec:
    """
    Parse one equation per line (``#`` comments, ``^`` = power).

    The text is checked with :mod:`ast` against a whitelist -- names,
    numbers, ``+ - * / **`` and :data:`FUNCTIONS` / ``lag(x, k)`` -- and
    converted to sympy node by node, so nothing is ever ``eval``'d and a
    name like ``beta`` stays a symbol instead of becoming sympy's beta
    function.
    """
    if errors not in ERROR_FAMILIES:
        raise StructuralError(f"unknown error distribution {errors!r}")
    symbols: list[str] = []
    lags: dict[str, tuple[str, int]] = {}
    equations: list[Equation] = []
    used_errors: set[str] = set()
    for lineno, raw in enumerate(text.splitlines(), 1):
        src = raw.split("#", 1)[0].strip()
        if not src:
            continue
        sides = src.replace("^", "**").split("=")
        if len(sides) != 2:
            raise StructuralError(
                f"line {lineno}: an equation needs exactly one '=' (got {len(sides) - 1})."
            )
        lhs, rhs = (_to_sympy(_parse_side(s, lineno), lineno, symbols, lags) for s in sides)
        if any(is_error_name(s.name) for s in lhs.free_symbols):
            raise StructuralError(
                f"line {lineno}: the error term belongs on the right-hand side."
            )
        error, rhs = _strip_error(rhs, lineno)
        if error is not None:
            if error in used_errors:
                raise StructuralError(
                    f"line {lineno}: error term '{error}' is already used by another "
                    "equation; give each equation its own (e1, e2, ...)."
                )
            used_errors.add(error)
        equations.append(Equation(lineno, src, lhs, rhs, error))
    if not equations:
        raise StructuralError("no equations yet: write one per line, e.g. y = a + b*x + e")
    return StructuralSpec(text, errors, equations, symbols, lags)


def _parse_side(src: str, lineno: int) -> ast.AST:
    src = src.strip()
    if not src:
        raise StructuralError(f"line {lineno}: one side of the '=' is empty.")
    for word in re.findall(r"[A-Za-z_]\w*", src):
        if keyword.iskeyword(word):
            hint = " (use lam for lambda)" if word == "lambda" else ""
            raise StructuralError(
                f"line {lineno}: '{word}' is a reserved word and cannot be a name{hint}."
            )
    try:
        return ast.parse(src, mode="eval").body
    except SyntaxError as exc:
        raise StructuralError(
            f"line {lineno}, column {exc.offset or 0}: cannot read '{src}' ({exc.msg})."
        ) from None


def _to_sympy(node: ast.AST, lineno: int, symbols: list[str], lags: dict) -> Any:
    import sympy as sp

    def conv(n: ast.AST) -> Any:
        if isinstance(n, ast.BinOp):
            a, b = conv(n.left), conv(n.right)
            ops = {ast.Add: a + b, ast.Sub: a - b, ast.Mult: a * b}
            if type(n.op) in ops:
                return ops[type(n.op)]
            if isinstance(n.op, ast.Div):
                return a / b
            if isinstance(n.op, ast.Pow):
                return a**b
        elif isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            return -conv(n.operand) if isinstance(n.op, ast.USub) else conv(n.operand)
        elif isinstance(n, ast.Constant) and type(n.value) in (int, float):
            return sp.Integer(n.value) if isinstance(n.value, int) else sp.Float(n.value)
        elif isinstance(n, ast.Name):
            return name(n.id)
        elif isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and not n.keywords:
            return call(n.func.id, n.args)
        raise StructuralError(
            f"line {lineno}: '{ast.unparse(n)}' is not allowed in an equation "
            f"(use names, numbers, + - * / ^ and {', '.join(FUNCTIONS)}, lag)."
        )

    def name(ident: str) -> Any:
        if ident in FUNCTIONS or ident == "lag":
            raise StructuralError(f"line {lineno}: {ident} is a function: write {ident}(...).")
        if "__" in ident:
            raise StructuralError(f"line {lineno}: '{ident}': names cannot contain '__'.")
        if not is_error_name(ident) and ident not in symbols:
            symbols.append(ident)
        return sp.Symbol(ident, real=True)

    def call(fn: str, args: list[ast.AST]) -> Any:
        if fn == "lag":
            if (
                len(args) != 2
                or not isinstance(args[0], ast.Name)
                or not isinstance(args[1], ast.Constant)
                or type(args[1].value) is not int
                or args[1].value < 1
            ):
                raise StructuralError(
                    f"line {lineno}: lag takes a name and a whole number of rows, e.g. lag(y, 1)."
                )
            base, k = args[0].id, args[1].value
            if is_error_name(base):
                raise StructuralError(f"line {lineno}: an error term cannot be lagged.")
            name(base)
            lag_name = f"{base}__lag{k}"
            lags[lag_name] = (base, k)
            return sp.Symbol(lag_name, real=True)
        funcs = {
            "exp": sp.exp, "log": sp.log, "sqrt": sp.sqrt, "abs": sp.Abs,
            "sin": sp.sin, "cos": sp.cos, "tanh": sp.tanh,
        }
        if fn not in funcs:
            raise StructuralError(
                f"line {lineno}: unknown function '{fn}' (allowed: {', '.join(FUNCTIONS)}, lag)."
            )
        if len(args) != 1:
            raise StructuralError(f"line {lineno}: {fn} takes exactly one argument.")
        return funcs[fn](conv(args[0]))

    return conv(node)


def _strip_error(rhs: Any, lineno: int) -> tuple[str | None, Any]:
    """Remove the (optional) additive error term from a right-hand side."""
    import sympy as sp

    found = [s for s in rhs.free_symbols if is_error_name(s.name)]
    if not found:
        return None, rhs
    if len(found) > 1:
        names = ", ".join(sorted(s.name for s in found))
        raise StructuralError(f"line {lineno}: one error term per equation (found {names}).")
    err = found[0]
    slope = sp.diff(rhs, err)
    if slope.free_symbols or slope == 0:
        raise StructuralError(
            f"line {lineno}: the error term {err.name} must be added, not multiplied or "
            f"transformed; e.g. write log(y) = log(a) + b*log(x) + {err.name}."
        )
    return err.name, rhs.subs(err, 0)


# --------------------------------------------------------------------------
# 2. map + compile
# --------------------------------------------------------------------------


@dataclass
class MappedStructure:
    """Equations with data roles decided and the likelihood compiled to numpy source."""

    errors: str
    params: list[str]  # structural parameters
    noise: list[str]  # sigma_* / nu, decided by the error family
    endogenous: list[str]  # symbols, one per equation
    labels: list[str]  # one per equation, names its sigma
    targets: list[str]  # one per equation, names its fitted/residual columns
    columns: dict[str, str]  # variable symbol -> column
    lags: dict[str, tuple[str, int]]
    data: list[str]  # data symbol order the generated code expects
    j_class: str  # "const" | "theta" | "full"
    #: (row, col, param) of each dJ/dtheta entry that is not identically zero
    dj_index: list[tuple[int, int, int]]
    source: str
    equations: list[str]
    _fns: dict | None = field(default=None, init=False, repr=False, compare=False)

    @property
    def m(self) -> int:
        return len(self.endogenous)

    def __repr__(self) -> str:
        return (
            f"MappedStructure({len(self.equations)} equation(s), parameters={self.ruyso_parameters}, "
            f"data={self.columns}, errors={self.errors!r})"
        )

    @property
    def ruyso_parameters(self) -> list[str]:
        """Rows of ``structural_estimate``'s prior table (read by the UI)."""
        return self.params + self.noise

    def functions(self) -> dict:
        if self._fns is None:
            namespace: dict[str, Any] = {"numpy": np}
            exec(compile(self.source, "<structural>", "exec"), namespace)  # noqa: S102
            self._fns = namespace
        return self._fns

    def __getstate__(self) -> dict:
        state = dict(self.__dict__)
        state["_fns"] = None  # generated functions do not pickle; rebuilt on demand
        return state


def compile_mapped(
    spec: StructuralSpec, mapping: dict[str, str], columns: list[str] | None = None
) -> MappedStructure:
    """
    Decide each symbol's role and generate the likelihood code.

    ``mapping`` is ``{symbol: column | PARAMETER}``; an unmapped symbol
    named exactly like one of ``columns`` is that column, any other
    unmapped symbol is a parameter.
    """
    import sympy as sp

    roles: dict[str, str | None] = {}
    for sym in spec.symbols:
        choice = mapping.get(sym)
        if choice == PARAMETER:
            roles[sym] = None
        elif choice:
            if columns is not None and choice not in columns:
                raise StructuralError(f"{sym} is mapped to '{choice}', which is not in the input table.")
            roles[sym] = choice
        else:
            roles[sym] = sym if columns is not None and sym in columns else None
    for lag_name, (base, k) in spec.lags.items():
        if roles[base] is None:
            raise StructuralError(f"lag({base}, {k}): {base} is a parameter; lag() applies to data.")

    params = [s for s in spec.symbols if roles[s] is None]
    variables = [s for s in spec.symbols if roles[s] is not None]
    endogenous: list[str] = []
    for eq in spec.equations:
        on_lhs = {s.name for s in eq.lhs.free_symbols}
        endogenous += [v for v in variables if v in on_lhs and v not in endogenous]
    m = len(spec.equations)
    if len(endogenous) != m:
        found = ", ".join(endogenous) or "none"
        raise StructuralError(
            f"{m} equation(s) need {m} dependent variable(s) on the left-hand sides, "
            f"found {len(endogenous)} ({found}). Map each left-hand side's variable to a column."
        )

    labels: list[str] = []
    for i, eq in enumerate(spec.equations):
        own = [s.name for s in eq.lhs.free_symbols if s.name in endogenous]
        label = eq.error or (own[0] if len(own) == 1 else f"eq{i + 1}")
        labels.append(label if label not in labels else f"eq{i + 1}")
    noise: list[str] = []
    if spec.errors in ("normal", "student_t"):
        noise = [f"sigma_{label}" for label in labels]
    if spec.errors == "student_t":
        noise.append("nu")
    clash = set(noise) & set(params)
    if clash:
        raise StructuralError(f"{', '.join(sorted(clash))} is reserved for the error scale; rename it.")

    data = variables + list(spec.lags)
    P = [sp.Symbol(p, real=True) for p in params]
    Y = [sp.Symbol(y, real=True) for y in endogenous]
    data_syms = {sp.Symbol(d, real=True) for d in data}
    r = [eq.lhs - eq.rhs for eq in spec.equations]
    lhs = [eq.lhs for eq in spec.equations]
    J = [sp.diff(ri, y) for ri in r for y in Y]
    if sp.Matrix(m, m, J).det() == 0:
        raise StructuralError(
            f"the equations cannot be solved for ({', '.join(endogenous)}): "
            "check each dependent variable really appears in its equation."
        )
    dr = [sp.diff(ri, p) for ri in r for p in P]
    if not any(Jab.free_symbols & set(P) for Jab in J):
        j_class = "const"
    elif not any(Jab.free_symbols & data_syms for Jab in J):
        j_class = "theta"
    else:
        j_class = "full"
    # Only the non-zero dJ/dtheta entries are generated: a linear system has
    # 2 of 24, and building the zero ones dominated each gradient call.
    dJ_pairs = [] if j_class == "const" else [
        (idx, j, sp.diff(Jab, p)) for idx, Jab in enumerate(J) for j, p in enumerate(P)
    ]
    dJ_pairs = [t for t in dJ_pairs if t[2] != 0]
    dJ = [e for _, _, e in dJ_pairs]
    j_live = [] if j_class == "const" else J

    source = "\n".join(
        [
            _codegen("fast", r + lhs + j_live, params, data),
            _codegen("grad", r + dr + j_live + dJ, params, data),
            _codegen("pred", r + J, params, data),
        ]
    )
    return MappedStructure(
        errors=spec.errors,
        params=params,
        noise=noise,
        endogenous=endogenous,
        labels=labels,
        targets=[
            roles[eq.lhs.name] if eq.lhs.is_Symbol and eq.lhs.name in variables else f"eq{i + 1}"
            for i, eq in enumerate(spec.equations)
        ],
        columns={s: roles[s] for s in variables},
        lags=dict(spec.lags),
        data=data,
        j_class=j_class,
        dj_index=[(idx // m, idx % m, j) for idx, j, _ in dJ_pairs],
        source=source,
        equations=[eq.source for eq in spec.equations],
    )


def _codegen(name: str, exprs: list, params: list[str], data: list[str]) -> str:
    """
    Emit ``{name}_pre(D)`` and ``{name}_main(P, D, H)`` evaluating ``exprs``.

    Common subexpressions are shared (``cse``), and every piece that
    depends on data only (``log(x)``, ``x**2``, a derivative like
    ``-x``) moves to ``_pre``, computed once per bound DataFrame rather
    than on every sampler step.
    """
    import sympy as sp
    from sympy.printing.numpy import NumPyPrinter

    printer = NumPyPrinter()
    safe = {sp.Symbol(p, real=True): sp.Symbol(f"_p{i}", real=True) for i, p in enumerate(params)}
    dsafe = {sp.Symbol(d, real=True): sp.Symbol(f"_d{i}", real=True) for i, d in enumerate(data)}
    exprs = [sp.sympify(e).xreplace({**safe, **dsafe}) for e in exprs]
    repl, reduced = sp.cse(exprs, symbols=sp.numbered_symbols("_c", real=True))

    hoisted = set(dsafe.values())
    pre_names: list[str] = []
    pre_lines: list[str] = []
    main_lines: list[str] = []
    for sym, expr in repl:
        if expr.free_symbols <= hoisted:
            pre_lines.append(f"    {sym} = {printer.doprint(expr)}")
            pre_names.append(str(sym))
            hoisted.add(sym)
        else:
            main_lines.append(f"    {sym} = {printer.doprint(expr)}")
    outputs: list[str] = []
    for i, expr in enumerate(reduced):
        if expr.free_symbols and expr.free_symbols <= hoisted and not expr.is_Symbol:
            h = f"_h{i}"
            pre_lines.append(f"    {h} = {printer.doprint(expr)}")
            pre_names.append(h)
            outputs.append(h)
        else:
            outputs.append(printer.doprint(expr))

    def unpack(names: list[str], source: str) -> list[str]:
        return [f"    {', '.join(names)}, = {source}"] if names else []

    d_names = [f"_d{i}" for i in range(len(data))]
    p_names = [f"_p{i}" for i in range(len(params))]
    return "\n".join(
        [
            f"def {name}_pre(D):",
            *unpack(d_names, "D"),
            *pre_lines,
            f"    return ({', '.join(pre_names)}{',' if pre_names else ''})",
            f"def {name}_main(P, D, H):",
            *unpack(p_names, "P"),
            *unpack(d_names, "D"),
            *unpack(pre_names, "H"),
            *main_lines,
            f"    return ({', '.join(outputs)}{',' if outputs else ''})",
            "",
        ]
    )


# --------------------------------------------------------------------------
# priors and parameter transforms
# --------------------------------------------------------------------------

#: dist -> (label of a, label of b, support). Uniform's support is (a, b).
DISTRIBUTIONS: dict[str, tuple[str | None, str | None, tuple[float, float]]] = {
    "flat": (None, None, (-math.inf, math.inf)),
    "normal": ("mu", "sigma", (-math.inf, math.inf)),
    "cauchy": ("loc", "scale", (-math.inf, math.inf)),
    "laplace": ("loc", "scale", (-math.inf, math.inf)),
    "uniform": ("lower", "upper", (-math.inf, math.inf)),
    "half_normal": ("sigma", None, (0.0, math.inf)),
    "half_cauchy": ("scale", None, (0.0, math.inf)),
    "exponential": ("rate", None, (0.0, math.inf)),
    "gamma": ("shape", "rate", (0.0, math.inf)),
    "inverse_gamma": ("shape", "scale", (0.0, math.inf)),
    "lognormal": ("mu", "sigma", (0.0, math.inf)),
    "beta": ("a", "b", (0.0, 1.0)),
}


#: Arguments a distribution starts with when picked in the prior table.
DEFAULT_ARGS: dict[str, tuple[float, float]] = {
    "flat": (0.0, 0.0), "normal": (0.0, 10.0), "cauchy": (0.0, 5.0), "laplace": (0.0, 1.0),
    "uniform": (0.0, 1.0), "half_normal": (1.0, 0.0), "half_cauchy": (1.0, 0.0),
    "exponential": (1.0, 0.0), "gamma": (2.0, 0.1), "inverse_gamma": (2.0, 1.0),
    "lognormal": (0.0, 1.0), "beta": (2.0, 2.0),
}


def default_prior(name: str) -> dict:
    """Unset priors are flat; ``nu`` gets gamma(2, 0.1) because flat nu is improper."""
    if name == "nu":
        return {"dist": "gamma", "a": 2.0, "b": 0.1}
    return {"dist": "flat"}


class Prior:
    """One parameter's prior and its bounds (support intersected with the user's)."""

    def __init__(self, name: str, spec: dict | None = None, positive: bool = False):
        spec = spec or default_prior(name)
        self.name = name
        self.dist = str(spec.get("dist") or "flat")
        if self.dist not in DISTRIBUTIONS:
            raise StructuralError(f"{name}: unknown prior distribution '{self.dist}'.")
        a_label, b_label, (lo, hi) = DISTRIBUTIONS[self.dist]
        self.a = _number(spec.get("a"), name, a_label) if a_label else None
        self.b = _number(spec.get("b"), name, b_label) if b_label else None
        for label, value in ((a_label, self.a), (b_label, self.b)):
            if label in ("sigma", "scale", "rate", "shape", "a", "b") and value is not None and value <= 0:
                raise StructuralError(f"{name}: the prior's {label} must be > 0.")
        if self.dist == "uniform":
            lo, hi = self.a, self.b
        lower, upper = spec.get("lower"), spec.get("upper")
        if lower is not None and lower != "":
            lo = max(lo, float(lower))
        if upper is not None and upper != "":
            hi = min(hi, float(upper))
        if positive:
            lo = max(lo, 0.0)
        if not lo < hi:
            raise StructuralError(f"{name}: the lower bound must be below the upper bound.")
        self.lo, self.hi = lo, hi

    def logpdf(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Log-density (up to a constant) and its derivative, for ``x`` of shape (C,)."""
        a, b, d = self.a, self.b, self.dist
        if d in ("flat", "uniform"):
            return np.zeros_like(x), np.zeros_like(x)
        if d == "normal":
            z = (x - a) / b
            return -0.5 * z * z, -z / b
        if d in ("cauchy", "half_cauchy"):
            loc, s = (a, b) if d == "cauchy" else (0.0, a)
            z = (x - loc) / s
            return -np.log1p(z * z), -2.0 * z / (s * (1.0 + z * z))
        if d == "laplace":
            return -np.abs(x - a) / b, -np.sign(x - a) / b
        if d == "half_normal":
            return -0.5 * (x / a) ** 2, -x / (a * a)
        if d == "exponential":
            return -a * x, np.full_like(x, -a)
        if d == "gamma":
            return (a - 1.0) * np.log(x) - b * x, (a - 1.0) / x - b
        if d == "inverse_gamma":
            return -(a + 1.0) * np.log(x) - b / x, -(a + 1.0) / x + b / (x * x)
        if d == "lognormal":
            lx = np.log(x)
            return -lx - 0.5 * ((lx - a) / b) ** 2, -1.0 / x - (lx - a) / (b * b * x)
        # beta
        return (a - 1.0) * np.log(x) + (b - 1.0) * np.log1p(-x), (a - 1.0) / x - (b - 1.0) / (1.0 - x)

    def describe(self) -> str:
        args = ", ".join(f"{v:g}" for v in (self.a, self.b) if v is not None)
        bounds = "" if (self.lo, self.hi) == DISTRIBUTIONS[self.dist][2] else f" on [{self.lo:g}, {self.hi:g}]"
        return f"{self.dist}({args}){bounds}" if args else f"{self.dist}{bounds}"


def _number(value: Any, name: str, label: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        raise StructuralError(f"{name}: the prior needs a number for {label}.") from None


def _sigmoid(u: np.ndarray) -> np.ndarray:
    return 0.5 * (1.0 + np.tanh(0.5 * u))


# --------------------------------------------------------------------------
# 3. bind data
# --------------------------------------------------------------------------


class Problem:
    """
    A mapped structure bound to data: the log-likelihood / log-posterior
    of a batch of parameter vectors.

    Samplers work in an unconstrained space ``u`` (bounded parameters go
    through log / logit), ``x`` is the parameters themselves. With
    ``priors=None`` this is the plain likelihood (maximum likelihood):
    no prior and no transform Jacobian.
    """

    def __init__(self, mapped: MappedStructure, df: Any, priors: dict | None = None):
        import pandas as pd

        self.mapped = mapped
        self.names = mapped.ruyso_parameters
        self.kt = len(mapped.params)
        self.k = len(self.names)
        self.m = mapped.m
        self.bayes = priors is not None
        self.fns = mapped.functions()

        frame: dict[str, Any] = {}
        for sym in mapped.data:
            base, k = mapped.lags.get(sym, (sym, 0))
            col = mapped.columns[base]
            if col not in df.columns:
                raise StructuralError(f"column '{col}' (mapped to {base}) is not in the input table.")
            series = df[col]
            if not pd.api.types.is_numeric_dtype(series):
                raise StructuralError(f"column '{col}' (mapped to {base}) is not numeric.")
            series = series.astype("float64")
            frame[sym] = series.shift(k) if k else series
        values = pd.DataFrame(frame, index=df.index).to_numpy(dtype="float64")
        mask = np.isfinite(values).all(axis=1)
        self.index = df.index[mask]
        self.n = int(mask.sum())
        if self.n <= self.k:
            raise StructuralError(
                f"only {self.n} complete row(s) for {self.k} parameter(s); "
                "rows with a missing value (or lost to lag) are dropped."
            )
        self.D = [np.ascontiguousarray(values[mask, j]) for j in range(len(mapped.data))]
        with np.errstate(all="ignore"):
            self.H = {kind: self.fns[f"{kind}_pre"](self.D) for kind in ("fast", "grad", "pred")}

        self.jconst = 0.0
        if mapped.j_class == "const":
            with np.errstate(all="ignore"):
                out = self._call("pred", np.ones((1, self.k)))
            J = self._jacobian(out[self.m :], 1, full=True)[0]
            sign, logdet = np.linalg.slogdet(J)
            with np.errstate(all="ignore"):
                lhs = self._call("fast", np.ones((1, self.k)))[self.m : 2 * self.m]
            lhs_ok = np.all([np.isfinite(np.broadcast_to(v, (1, self.n))[0]) for v in lhs], axis=0)
            bad = int((~np.isfinite(logdet) | (sign == 0) | ~lhs_ok).sum())
            if bad:
                raise StructuralError(
                    f"the left-hand side is undefined or flat on {bad} row(s) "
                    "(e.g. log of a value <= 0); filter those rows first."
                )
            self.jconst = float(logdet.sum())

        # Noise scales are positive whatever prior is chosen; MLE uses flat
        # "priors" only for those bounds.
        positive = set(mapped.noise)
        user = priors or {}
        self.priors = [
            Prior(nm, user.get(nm) if self.bayes else {"dist": "flat"}, positive=nm in positive)
            for nm in self.names
        ]
        self.lo = np.array([p.lo for p in self.priors])
        self.hi = np.array([p.hi for p in self.priors])
        # Precomputed so a log-density call does no per-parameter Python work.
        lo_ok, hi_ok = np.isfinite(self.lo), np.isfinite(self.hi)
        self._both = np.flatnonzero(lo_ok & hi_ok)
        self._lower = np.flatnonzero(lo_ok & ~hi_ok)
        self._upper = np.flatnonzero(~lo_ok & hi_ok)
        self._width = self.hi[self._both] - self.lo[self._both]
        self._log_width = float(np.log(self._width).sum())
        self._active_priors = [
            (j, p) for j, p in enumerate(self.priors) if self.bayes and p.dist not in ("flat", "uniform")
        ]

    # -- generated code -----------------------------------------------------

    def _call(self, kind: str, X: np.ndarray) -> tuple:
        P = [X[:, j : j + 1] for j in range(self.kt)]
        return self.fns[f"{kind}_main"](P, self.D, self.H[kind])

    def _jacobian(self, values: tuple, C: int, full: bool) -> np.ndarray:
        """Stack generated entries (scalar, (n,), (C, 1) or (C, n)) into J."""
        m = self.m
        J = np.empty((C, self.n, m, m) if full else (C, m, m))
        for idx, v in enumerate(values[: m * m]):
            if full:
                J[:, :, idx // m, idx % m] = v
            else:
                J[:, idx // m, idx % m] = np.reshape(v, -1) if np.ndim(v) else v
        return J

    # -- likelihood ---------------------------------------------------------

    def loglik(self, X: np.ndarray, grad: bool = True) -> tuple[np.ndarray, np.ndarray | None]:
        """Log-likelihood ``(C,)`` and its gradient ``(C, k)`` at parameters ``X (C, k)``."""
        with np.errstate(all="ignore"):
            return self._loglik(X, grad)

    def _loglik(self, X: np.ndarray, grad: bool) -> tuple[np.ndarray, np.ndarray | None]:
        C, n, m, kt = X.shape[0], self.n, self.m, self.kt
        out = self._call("grad" if grad else "fast", X)
        R = [np.broadcast_to(np.asarray(out[i], dtype="float64"), (C, n)) for i in range(m)]
        g = np.zeros((C, self.k)) if grad else None
        W: list[np.ndarray] = []
        fam = self.mapped.errors
        if fam == "normal":
            ll = np.full(C, -0.5 * n * m * _LOG_2PI)
            for i, r in enumerate(R):
                s = X[:, kt + i]
                ss = np.einsum("ct,ct->c", r, r)
                ll += -n * np.log(s) - 0.5 * ss / (s * s)
                if grad:
                    W.append(-r / (s * s)[:, None])
                    g[:, kt + i] = -n / s + ss / s**3
        elif fam == "student_t":
            from scipy.special import digamma, gammaln

            nu = X[:, -1]
            ll = n * m * (gammaln((nu + 1) / 2) - gammaln(nu / 2) - 0.5 * np.log(nu * math.pi))
            for i, r in enumerate(R):
                s = X[:, kt + i][:, None]
                nuc = nu[:, None]
                q = (r / s) ** 2 / nuc
                ll += -n * np.log(s[:, 0]) - 0.5 * (nu + 1) * np.log1p(q).sum(-1)
                if grad:
                    denom = nuc * s * s + r * r
                    W.append(-(nuc + 1) * r / denom)
                    g[:, kt + i] = -n / s[:, 0] + ((nuc + 1) * r * r / (s * denom)).sum(-1)
                    g[:, -1] += (-0.5 * np.log1p(q) + (nuc + 1) * q / (2 * nuc * (1 + q))).sum(-1)
            if grad:
                g[:, -1] += n * m * (0.5 * digamma((nu + 1) / 2) - 0.5 * digamma(nu / 2) - 0.5 / nu)
        else:  # normal_correlated: Sigma concentrated / integrated out
            Rm = np.stack(R, axis=-1)
            S = np.einsum("cti,ctj->cij", Rm, Rm)
            sign, logdet = np.linalg.slogdet(S / n)
            ll = -0.5 * n * (m * (_LOG_2PI + 1.0) + logdet)
            ll[sign <= 0] = -np.inf
            if grad:
                S[sign <= 0] = np.eye(m)
                Wm = -n * Rm @ np.linalg.inv(S)
                W = [Wm[..., i] for i in range(m)]

        if grad:
            base = m
            for i in range(m):
                for j in range(kt):
                    g[:, j] += (W[i] * out[base + i * kt + j]).sum(-1)

        jc = self.mapped.j_class
        if jc == "const":
            ll = ll + self.jconst
        else:
            start = m + (m * kt if grad else m)
            full = jc == "full"
            J = self._jacobian(out[start:], C, full)
            sign, logdet = np.linalg.slogdet(J)
            ll = ll + (logdet.sum(-1) if full else n * logdet)
            singular = sign == 0
            if singular.any():
                J[singular] = np.eye(m)
                ll[singular.any(-1) if full else singular] = -np.inf
            if grad:
                # d log|det J| / d theta_j = tr(J^-1 dJ/dtheta_j) = sum_ab Jinv[b, a] dJ[a, b]
                Jinv = np.linalg.inv(J)
                for (a, b, j), v in zip(self.mapped.dj_index, out[start + m * m :]):
                    if full:
                        g[:, j] += (Jinv[:, :, b, a] * v).sum(-1)
                    else:
                        g[:, j] += n * Jinv[:, b, a] * (np.reshape(v, -1) if np.ndim(v) else v)

        bad = ~np.isfinite(ll)
        ll[bad] = -np.inf
        if grad:
            g[bad | ~np.isfinite(g).all(-1)] = 0.0
        return ll, g

    # -- transforms and posterior -------------------------------------------

    def to_x(self, U: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Parameters, dx/du, log|dx/du| ``(C,)`` and its derivative, for ``U (C, k)``."""
        X = U.copy()
        dxdu = np.ones_like(U)
        dlogj = np.zeros_like(U)
        logj = np.zeros(U.shape[0])
        if self._both.size:
            u = U[:, self._both]
            s = _sigmoid(u)
            X[:, self._both] = self.lo[self._both] + self._width * s
            dxdu[:, self._both] = self._width * s * (1 - s)
            logj += self._log_width - (np.logaddexp(0, -u) + np.logaddexp(0, u)).sum(-1)
            dlogj[:, self._both] = 1 - 2 * s
        for idx, sign, edge in ((self._lower, 1.0, self.lo), (self._upper, -1.0, self.hi)):
            if idx.size:
                u = U[:, idx]
                e = np.exp(u)
                X[:, idx] = edge[idx] + sign * e
                dxdu[:, idx] = sign * e
                logj += u.sum(-1)
                dlogj[:, idx] = 1.0
        return X, dxdu, logj, dlogj

    def to_u(self, X: np.ndarray) -> np.ndarray:
        U = np.array(X, dtype="float64", copy=True)
        for j, (lo, hi) in enumerate(zip(self.lo, self.hi)):
            x = U[..., j]
            if np.isfinite(lo) and np.isfinite(hi):
                p = np.clip((x - lo) / (hi - lo), 1e-12, 1 - 1e-12)
                U[..., j] = np.log(p) - np.log1p(-p)
            elif np.isfinite(lo):
                U[..., j] = np.log(np.maximum(x - lo, 1e-300))
            elif np.isfinite(hi):
                U[..., j] = np.log(np.maximum(hi - x, 1e-300))
        return U

    def logp(self, U: np.ndarray, grad: bool = True) -> tuple[np.ndarray, np.ndarray | None]:
        """Objective in ``u``: log-posterior (Bayes) or log-likelihood (MLE)."""
        with np.errstate(all="ignore"):
            X, dxdu, logj, dlogj = self.to_x(U)
            ll, g = self._loglik(X, grad)
            for j, prior in self._active_priors:
                lp, dlp = prior.logpdf(X[:, j])
                ll = ll + lp
                if grad:
                    g[:, j] += dlp
            if self.bayes:
                ll = ll + logj
            ll = np.where(np.isfinite(ll), ll, -np.inf)
            if not grad:
                return ll, None
            gu = g * dxdu + dlogj if self.bayes else g * dxdu
            gu[~np.isfinite(gu).all(-1)] = 0.0
            return ll, gu

    def initial_x(self) -> np.ndarray:
        """A starting point: prior locations / interior of bounds, sigmas from the residual scale."""
        x = np.zeros(self.k)
        for j, p in enumerate(self.priors):
            lo, hi = p.lo, p.hi
            if p.dist in ("normal", "cauchy", "laplace") and lo < p.a < hi:
                x[j] = p.a
            elif np.isfinite(lo) and np.isfinite(hi):
                x[j] = 0.5 * (lo + hi)
            elif np.isfinite(lo):
                x[j] = lo + 1.0
            elif np.isfinite(hi):
                x[j] = hi - 1.0
            else:
                x[j] = 0.1
        if "nu" in self.names:
            x[self.names.index("nu")] = 10.0
        kt = self.kt
        with np.errstate(all="ignore"):
            out = self._call("fast", x[None, :])
            for i in range(self.m):
                name = f"sigma_{self.mapped.labels[i]}"
                if name in self.names:
                    r = np.broadcast_to(np.asarray(out[i], dtype="float64"), (1, self.n))
                    sd = float(np.nanstd(r))
                    x[kt + i] = sd if np.isfinite(sd) and sd > 0 else 1.0
        with np.errstate(all="ignore"):
            lo = np.where(np.isfinite(self.lo), self.lo + 1e-6 * (1 + np.abs(self.lo)), -np.inf)
            hi = np.where(np.isfinite(self.hi), self.hi - 1e-6 * (1 + np.abs(self.hi)), np.inf)
        return np.clip(x, lo, hi)

    def evaluate(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Residuals and left-hand-side values ``(n, m)`` at one parameter vector."""
        with np.errstate(all="ignore"):
            out = self._call("fast", np.asarray(x, dtype="float64")[None, :])
        m = self.m
        cols = [np.broadcast_to(np.asarray(v, dtype="float64"), (1, self.n))[0] for v in out[: 2 * m]]
        return np.column_stack(cols[:m]), np.column_stack(cols[m:])

    def residual_cov(self, X: np.ndarray) -> np.ndarray:
        """``R'R`` ``(C, m, m)`` for each parameter vector, chunked to bound memory."""
        chunks = max(1, int(np.ceil(X.shape[0] * self.n / 2_000_000)))
        parts = []
        with np.errstate(all="ignore"):
            for chunk in np.array_split(X, chunks):
                out = self._call("fast", chunk)
                R = np.stack([np.broadcast_to(np.asarray(v, dtype="float64"), (len(chunk), self.n)) for v in out[: self.m]], -1)
                parts.append(np.einsum("cti,ctj->cij", R, R))
        return np.concatenate(parts)


# --------------------------------------------------------------------------
# fitted model
# --------------------------------------------------------------------------


@dataclass
class FittedStructure:
    """
    The estimated structure. Quacks like a scikit-learn regressor so the
    existing ``predict`` node works: ``feature_names_in_`` names the
    columns it reads, ``predict(df)`` solves the system for the
    endogenous variables (batched Newton on the compiled Jacobian; a
    model linear in them converges in one step).
    """

    mapped: MappedStructure
    estimates: dict[str, float]
    method: str
    y_start: list[float]

    @property
    def ruyso_names(self) -> list[str]:
        return [self.mapped.columns[y] for y in self.mapped.endogenous]

    def __repr__(self) -> str:
        estimates = ", ".join(f"{k}={v:.4g}" for k, v in self.estimates.items())
        return f"FittedStructure({self.method}: {estimates})"

    @property
    def feature_names_in_(self) -> np.ndarray:
        mp = self.mapped
        needed = [mp.columns[s] for s in mp.columns if s not in mp.endogenous]
        needed += [mp.columns[base] for base, _ in mp.lags.values()]
        return np.array(list(dict.fromkeys(needed)), dtype=object)

    def predict(self, df: Any) -> np.ndarray:
        import pandas as pd

        mp = self.mapped
        n = len(df)
        D: list[np.ndarray] = []
        y_slots: list[int] = []
        for j, sym in enumerate(mp.data):
            if sym in mp.endogenous:
                y_slots.append(j)
                D.append(np.full(n, self.y_start[mp.endogenous.index(sym)]))
                continue
            base, k = mp.lags.get(sym, (sym, 0))
            col = mp.columns[base]
            if col not in df.columns:
                raise StructuralError(f"predict: column '{col}' (mapped to {base}) is missing.")
            series = pd.to_numeric(df[col], errors="coerce").astype("float64")
            D.append((series.shift(k) if k else series).to_numpy())
        P = [np.array([[self.estimates[p]]]) for p in mp.params]
        fns = mp.functions()
        m = mp.m
        with np.errstate(all="ignore"):
            for _ in range(100):
                out = fns["pred_main"](P, D, fns["pred_pre"](D))
                R = np.column_stack([np.broadcast_to(np.asarray(v, dtype="float64"), (1, n))[0] for v in out[:m]])
                J = np.empty((n, m, m))
                for idx, v in enumerate(out[m:]):
                    J[:, idx // m, idx % m] = np.broadcast_to(np.asarray(v, dtype="float64"), (1, n))[0]
                ok = np.isfinite(R).all(1) & np.isfinite(J).all((1, 2))
                step = np.full((n, m), np.nan)
                if ok.any():
                    try:
                        step[ok] = np.linalg.solve(J[ok], R[ok][..., None])[..., 0]
                    except np.linalg.LinAlgError:
                        break
                Y = np.column_stack([D[j] for j in y_slots]) - step
                for i, j in enumerate(y_slots):
                    D[j] = Y[:, i]
                if not np.any(np.abs(step[ok]) > 1e-10 * (1 + np.abs(Y[ok]))):
                    break
        Y = np.column_stack([D[j] for j in y_slots])
        return Y[:, 0] if m == 1 else Y
