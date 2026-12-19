import pandas as pd
import re
import math
import datetime


GLOBAL_FUNCS = {
    # ---- Date/Time ----
    "today": lambda: pd.Timestamp.today().date(),
    "now": pd.Timestamp.now(),
    "date_add": lambda d, n: (pd.to_datetime(d) + pd.Timedelta(days=n)).date(),
    "date_diff": lambda d1, d2: (pd.to_datetime(d1) - pd.to_datetime(d2)).days,
    "year": lambda d: pd.to_datetime(d).year,
    "month": lambda d: pd.to_datetime(d).month,
    "day": lambda d: pd.to_datetime(d).day,
    "weekday": lambda d: pd.to_datetime(d).day_name(),
    "month_name": lambda d: pd.to_datetime(d).month_name(),
    "quarter": lambda d: pd.to_datetime(d).quarter,
    "day_of_week": lambda d: pd.to_datetime(d).dayofweek,
    "week": lambda d: pd.to_datetime(d).week,
    
    # ---- Math ----
    "ceil": math.ceil,
    "floor": math.floor,
    "sqrt": math.sqrt,
    "avg": lambda *args: sum(args) / len(args) if args else 0,

    # ---- String ----
    "concat": lambda *args, sep=" ": sep.join(str(a) for a in args),
    "left": lambda s, n: str(s)[:n],
    "right": lambda s, n: str(s)[-n:],
    "trim": lambda s: str(s).strip(),
    "upper": lambda s: str(s).upper(),
    "lower": lambda s: str(s).lower(),
    "title": lambda s: str(s).title(),
    "replace": lambda s, old, new: str(s).replace(old, new),
    "contains": lambda s, sub: sub in str(s),
    "starts_with": lambda s, pre: str(s).startswith(pre),
    "ends_with": lambda s, suf: str(s).endswith(suf),
    "pad_left": lambda s, width, ch="0": str(s).rjust(width, ch),
    "pad_right": lambda s, width, ch="0": str(s).ljust(width, ch),
    
    
    "is_numeric": lambda v: str(v).replace(".", "", 1).replace("-", "", 1).isdigit(),    
    "capped": lambda v, lo, hi: max(lo, min(v, hi)),
    "between": lambda v, lo, hi: lo <= v <= hi,
    
}

def _py_expr(expr: str) -> str:
    """
    Convert if(cond, true_val, false_val) -> python-eval-safe
    ternary: (true_val if cond else false_val)
    Handles nested if() calls too.
    Also converts single '=' comparison inside condition to '=='.
    """
    expr = expr.strip()

    # convert if( ... ) recursively, innermost first
    pattern = re.compile(r'if\s*\(', re.IGNORECASE)

    def find_matching_paren(s, start):
        depth = 0
        for i in range(start, len(s)):
            if s[i] == '(':
                depth += 1
            elif s[i] == ')':
                depth -= 1
                if depth == 0:
                    return i
        raise ValueError("Unmatched parenthesis in expression: " + s)

    def split_top_level_commas(s):
        parts, depth, current = [], 0, ''
        for ch in s:
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
            if ch == ',' and depth == 0:
                parts.append(current)
                current = ''
            else:
                current += ch
        parts.append(current)
        return [p.strip() for p in parts]

    def convert(s):
        m = pattern.search(s)
        if not m:
            return s
        start = m.end() - 1  # position of '('
        end = find_matching_paren(s, start)
        inner = s[start + 1:end]
        args = split_top_level_commas(inner)
        if len(args) != 3:
            raise ValueError(f"if() needs 3 args, got: {inner}")
        cond, true_val, false_val = args
        # recursively convert nested ifs inside each part
        cond = convert(cond)
        true_val = convert(true_val)
        false_val = convert(false_val)
        # single '=' -> '==' (avoid touching '==', '<=', '>=', '<>')
        cond = re.sub(r'(?<![=<>!])=(?!=)', '==', cond)
        cond = cond.replace('<>', '!=')
        replacement = f'({true_val} if {cond} else {false_val})'
        return s[:m.start()] + replacement + convert(s[end + 1:])

    return convert(expr)


def add_dynamic_fields(df: pd.DataFrame, field_defs, extra_funcs=None) -> pd.DataFrame:
    """
    Loop through a config table of {New Field, condition} and add each
    as a new column to df, evaluated row-wise.

    field_defs: list of dicts like
        [{"New Field": "amount", "condition": "rate*amt"},
         {"New Field": "qty", "condition": 'if(mode = "weight", pack*weight, pack*10)'}]
      or a DataFrame with columns 'New Field' and 'expression_editor'
      or a dict {new_field_name: condition_string}

    extra_funcs: optional dict of extra functions/constants to expose inside
        expressions, e.g. {"round": round, "abs": abs}
    """

    def safe_int(v, default=0):
        """int() that won't crash on '', None, NaN, or non-numeric text."""
        if v is None or v == "" or (isinstance(v, float) and pd.isna(v)):
            return default
        try:
            return int(float(v))
        except (ValueError, TypeError):
            return default

    def safe_float(v, default=0.0):
        """float() that won't crash on '', None, NaN, or non-numeric text."""
        if v is None or v == "" or (isinstance(v, float) and pd.isna(v)):
            return default
        try:
            return float(v)
        except (ValueError, TypeError):
            return default

    def safe_str(v, default=""):
        """str() that turns None/NaN into '' instead of the literal text 'None'/'nan'."""
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return default
        return str(v)

    def safe_len(v):
        """len() that treats None/NaN as length 0 instead of crashing."""
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return 0
        return len(v)
    
    def safe_isnull(v):
        """Works like pandas isnull() but on a single scalar value."""
        return v is None or v == "" or (isinstance(v, float) and pd.isna(v))    

    def safe_notnull(v):
        return not safe_isnull(v)
    
    safe_funcs = {
        "abs": abs, "round": round, "min": min, "max": max,"sum": sum,
        "len": safe_len, "str": safe_str, "int": safe_int, "float": safe_float,
        "isnull": safe_isnull,"notnull": safe_notnull   
    }
    safe_funcs.update(GLOBAL_FUNCS)
    if extra_funcs:
        RESERVED = {"len", "str", "int", "float", "abs", "round", "min", "max", "sum","isnull", "notnull"}
                    
        clashes = RESERVED & set(extra_funcs.keys())
        if clashes:
            raise ValueError(
                f"extra_funcs cannot override built-in names {clashes}. "
                f"Use a different key name for your custom function/value."
            )
        safe_funcs.update(extra_funcs)

    for row in field_defs:
        new_field = row["fieldname"]
        raw_condition = row["expression_editor"]
        py_expr = _py_expr(raw_condition)

        def _eval_row(r, expr=py_expr):
            local_ctx = dict(r)
            local_ctx.update(safe_funcs)
            return eval(expr, {"__builtins__": {}}, local_ctx)

        df[new_field] = df.apply(_eval_row, axis=1)

    return df
