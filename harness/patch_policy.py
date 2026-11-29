"""Restrict a generated patch to one function, allowed imports, and a small Python subset."""
import ast
import re

IMPORTS = {"datetime", "decimal", "unicodedata", "math", "typing", "collections"}
FORBIDDEN = {"open", "eval", "exec", "__import__", "compile", "getattr", "setattr", "delattr",
             "globals", "locals", "vars", "dir", "input", "breakpoint", "help", "type", "object",
             "super", "exit", "quit", "memoryview"}
ATTRIBUTES = {"append", "extend", "items", "keys", "values", "get", "copy", "fromkeys", "format",
              "strip", "lstrip", "rstrip", "casefold", "lower", "upper", "replace", "split", "join",
              "isdigit", "isalnum", "startswith", "endswith", "quantize", "fromisoformat", "astimezone",
              "tzinfo", "utc", "isoformat", "datetime", "timezone", "Decimal", "ROUND_HALF_UP",
              "normalize", "floor", "ceil", "isfinite", "defaultdict", "Counter",
              "add", "update", "discard", "pop", "insert", "remove", "reverse", "sort", "setdefault",
              "index", "count", "find", "isalpha", "isspace", "rsplit", "splitlines", "is_finite",
              "is_nan", "to_integral_value", "timedelta", "utcoffset", "strptime", "strftime"}
NODES = (
    ast.Module, ast.FunctionDef, ast.arguments, ast.arg, ast.Return, ast.Raise, ast.If, ast.IfExp,
    ast.For, ast.Break, ast.Continue, ast.Pass, ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Expr,
    ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, ast.comprehension, ast.List, ast.Tuple,
    ast.Dict, ast.Set, ast.Constant, ast.Name, ast.Load, ast.Store, ast.Attribute, ast.Subscript, ast.Slice,
    ast.BoolOp, ast.BinOp, ast.UnaryOp, ast.Compare, ast.operator, ast.unaryop, ast.boolop, ast.cmpop,
    ast.Call, ast.keyword, ast.Starred, ast.Import, ast.ImportFrom, ast.alias,
    ast.JoinedStr, ast.FormattedValue,
)


class PatchRejected(ValueError):
    pass


def parse_patch(text):
    match = re.fullmatch(r"\s*```python[ \t]*\r?\n(.*?)\r?\n```\s*", text, re.DOTALL)
    if match is None:
        raise PatchRejected("Cần đúng một khối Python chứa toàn bộ hàm")
    return match.group(1)


def apply_patch(source, patch):
    if len(patch) > 12_000:
        raise PatchRejected("Bản vá quá dài")
    try:
        original = ast.parse(source)
        replacement = ast.parse(patch)
    except (SyntaxError, RecursionError) as exc:
        raise PatchRejected("Cú pháp bản vá không hợp lệ") from exc
    targets = [node for node in original.body if isinstance(node, ast.FunctionDef)]
    functions = [node for node in ast.walk(replacement) if isinstance(node, ast.FunctionDef)]
    # Models usually repeat the module imports; the import allowlist below still applies to them.
    imports = replacement.body[:-1]
    if (len(targets) != 1 or len(functions) != 1 or replacement.body[-1:] != functions
            or not all(isinstance(node, (ast.Import, ast.ImportFrom)) for node in imports)):
        raise PatchRejected("Chỉ được thay đúng một hàm đích")
    target, fixed = targets[0], functions[0]
    if (target.name != fixed.name or ast.dump(target.args) != ast.dump(fixed.args)
            or fixed.decorator_list or fixed.returns is not None or getattr(fixed, "type_params", [])):
        raise PatchRejected("Chữ ký hàm đã thay đổi")
    for node in ast.walk(replacement):
        if not isinstance(node, NODES):
            raise PatchRejected(f"Cú pháp ngoài danh sách cho phép: {type(node).__name__}")
        if isinstance(node, ast.Name) and (node.id in FORBIDDEN or (node.id != "_" and node.id.startswith("_"))):
            raise PatchRejected("Tên Python ngoài danh sách cho phép")
        if isinstance(node, ast.Attribute) and node.attr not in ATTRIBUTES:
            raise PatchRejected("Thuộc tính Python ngoài danh sách cho phép")
        if isinstance(node, ast.Import) and any(alias.name not in IMPORTS for alias in node.names):
            raise PatchRejected("Import ngoài danh sách cho phép")
        if isinstance(node, ast.ImportFrom) and (
            node.level or node.module not in IMPORTS or any(alias.name == "*" or alias.name.startswith("_") for alias in node.names)
        ):
            raise PatchRejected("Import ngoài danh sách cho phép")
        if isinstance(node, ast.alias) and node.asname and (node.asname.startswith("_") or node.asname in FORBIDDEN):
            raise PatchRejected("Bí danh import ngoài danh sách cho phép")
    lines = source.splitlines(keepends=True)
    return "".join(lines[:target.lineno - 1]) + patch.rstrip() + "\n" + "".join(lines[target.end_lineno:])
