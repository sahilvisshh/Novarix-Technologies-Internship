#!/usr/bin/env python3
"""
Scientific Calculator - pure Python (tkinter, math, ast, re). No third-party packages.

Features
  * Trig / inverse trig with DEG and RAD modes, ln, log, exp, roots, powers, factorial
  * Safe expression evaluator (uses ast, never eval())
  * Live result preview, Ans, memory (MC MR M+ M- MS), history window
  * Full keyboard support (Enter, Backspace, Esc, digits, operators, p = pi)
Run:  python scientific_calculator.py
"""

import ast
import math
import operator
import re
import tkinter as tk
from tkinter import font as tkfont

# ----------------------------------------------------------------- evaluator
BIN_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
}
UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _factorial(x):
    if x < 0 or x != int(x) or x > 170:
        raise ValueError("factorial domain")
    return math.factorial(int(x))


def build_env(deg, ans):
    """Names the evaluator is allowed to use."""
    def clean(v):
        return 0.0 if abs(v) < 1e-14 else v

    def trig(f):
        def g(x):
            return clean(f(math.radians(x) if deg else x))
        return g

    def tan(x):
        if deg and (x - 90) % 180 == 0:
            raise ValueError("tan undefined")
        return clean(math.tan(math.radians(x) if deg else x))

    def inv(f):
        def g(x):
            r = f(x)
            return math.degrees(r) if deg else r
        return g

    return {
        "sin": trig(math.sin), "cos": trig(math.cos), "tan": tan,
        "asin": inv(math.asin), "acos": inv(math.acos), "atan": inv(math.atan),
        "ln": math.log, "log": math.log10, "exp": math.exp,
        "sqrt": math.sqrt, "cbrt": lambda x: math.copysign(abs(x) ** (1 / 3), x),
        "abs": abs, "fact": _factorial,
        "pi": math.pi, "e": math.e, "Ans": ans,
    }


def preprocess(expr):
    s = (expr.replace("×", "*").replace("÷", "/").replace("−", "-")
             .replace("^", "**").replace("%", "/100").replace("√", "sqrt"))
    s = s.replace("π", "pi")
    # auto-close open parentheses
    s += ")" * max(0, s.count("(") - s.count(")"))
    # implicit multiplication:  2pi, 2(3), )(  , )sin(
    s = re.sub(r"(\d|\)|pi|Ans)(?=\s*(\(|pi\b|Ans\b|[a-df-zA-Z]))", r"\1*", s)
    s = re.sub(r"(\d|\)|pi|Ans)\s*(?=e(?![\dA-Za-z]))", r"\1*", s)
    return s


def safe_eval(expr, deg=True, ans=0.0):
    env = build_env(deg, ans)
    tree = ast.parse(preprocess(expr), mode="eval")

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.Name) and n.id in env and not callable(env[n.id]):
            return env[n.id]
        if isinstance(n, ast.BinOp) and type(n.op) in BIN_OPS:
            a, b = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Pow) and abs(b) > 10000:
                raise OverflowError
            r = BIN_OPS[type(n.op)](a, b)
            if isinstance(r, complex):
                raise ValueError("complex")
            return r
        if isinstance(n, ast.UnaryOp) and type(n.op) in UNARY_OPS:
            return UNARY_OPS[type(n.op)](ev(n.operand))
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                and callable(env.get(n.func.id)) and len(n.args) == 1 and not n.keywords):
            return env[n.func.id](ev(n.args[0]))
        raise ValueError("unsupported")

    return ev(tree)


def fmt(v):
    if isinstance(v, float):
        if math.isnan(v) or math.isinf(v):
            raise OverflowError
        if abs(v) < 1e-12:
            return "0"
        if v == int(v) and abs(v) < 1e15:
            return str(int(v))
        return f"{v:.12g}"
    s = str(v)
    return s if len(s) < 20 else f"{float(v):.12g}"


# ----------------------------------------------------------------------- GUI
THEME = {
    "bg": "#1b1d23", "display": "#23262e", "fg": "#f2f4f8", "dim": "#8a90a0",
    "num": "#2f333d", "num_h": "#3a3f4b",
    "func": "#262a33", "func_h": "#323743",
    "op": "#3b4a6b", "op_h": "#4a5c83",
    "ctrl": "#5a3a3f", "ctrl_h": "#734a50",
    "mem": "#232730", "mem_h": "#2e333e",
    "eq": "#3d7cf0", "eq_h": "#5b92f5",
    "accent": "#ffb347",
}

# (label, alt_label, action, alt_action, kind)   action = ("ins", text) | ("cmd", name)
I = lambda t: ("ins", t)
C = lambda n: ("cmd", n)
LAYOUT = [
    [("MC", None, C("mc"), None, "mem"), ("MR", None, C("mr"), None, "mem"),
     ("M+", None, C("m+"), None, "mem"), ("M−", None, C("m-"), None, "mem"),
     ("MS", None, C("ms"), None, "mem")],
    [("2nd", None, C("shift"), None, "func"), ("DEG", "RAD", C("deg"), None, "func"),
     ("History", None, C("hist"), None, "func"), ("C", None, C("clear"), None, "ctrl"),
     ("⌫", None, C("back"), None, "ctrl")],
    [("sin", "sin⁻¹", I("sin("), I("asin("), "func"), ("cos", "cos⁻¹", I("cos("), I("acos("), "func"),
     ("tan", "tan⁻¹", I("tan("), I("atan("), "func"), ("π", None, I("π"), None, "func"),
     ("e", None, I("e"), None, "func")],
    [("ln", "eˣ", I("ln("), I("exp("), "func"), ("log", "10ˣ", I("log("), I("10^("), "func"),
     ("√", "∛", I("√("), I("cbrt("), "func"), ("x²", "x³", I("^2"), I("^3"), "func"),
     ("xʸ", None, I("^"), None, "func")],
    [("x!", None, I("fact("), None, "func"), ("|x|", None, I("abs("), None, "func"),
     ("(", None, I("("), None, "func"), (")", None, I(")"), None, "func"),
     ("1/x", None, I("1/("), None, "func")],
    [("7", None, I("7"), None, "num"), ("8", None, I("8"), None, "num"),
     ("9", None, I("9"), None, "num"), ("÷", None, I("÷"), None, "op"),
     ("%", None, I("%"), None, "op")],
    [("4", None, I("4"), None, "num"), ("5", None, I("5"), None, "num"),
     ("6", None, I("6"), None, "num"), ("×", None, I("×"), None, "op"),
     ("−", None, I("−"), None, "op")],
    [("1", None, I("1"), None, "num"), ("2", None, I("2"), None, "num"),
     ("3", None, I("3"), None, "num"), ("+", None, I("+"), None, "op"),
     ("Ans", None, I("Ans"), None, "func")],
    [("±", None, C("neg"), None, "num"), ("0", None, I("0"), None, "num"),
     (".", None, I("."), None, "num"), ("EE", None, I("×10^("), None, "func"),
     ("=", None, C("eq"), None, "eq")],
]
OPERATORS = "+−×÷^%"


class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Scientific Calculator")
        self.configure(bg=THEME["bg"])
        self.minsize(380, 560)
        self.geometry("420x640")

        self.expr = ""
        self.ans = 0.0
        self.memory = 0.0
        self.deg = True
        self.shift = False
        self.fresh = False          # True right after "=" was pressed
        self.history = []
        self.hist_win = None
        self.buttons = {}

        self._fonts()
        self._build_display()
        self._build_buttons()
        self._bind_keys()
        self.refresh()

    # ---- construction
    def _fonts(self):
        fam = "Segoe UI" if "Segoe UI" in tkfont.families() else "Helvetica"
        self.f_expr = tkfont.Font(family=fam, size=20)
        self.f_res = tkfont.Font(family=fam, size=34, weight="bold")
        self.f_small = tkfont.Font(family=fam, size=10, weight="bold")
        self.f_btn = tkfont.Font(family=fam, size=13)

    def _build_display(self):
        box = tk.Frame(self, bg=THEME["display"], padx=14, pady=10)
        box.pack(fill="x", padx=10, pady=(10, 6))
        top = tk.Frame(box, bg=THEME["display"])
        top.pack(fill="x")
        self.lbl_mode = tk.Label(top, text="DEG", bg=THEME["display"], fg=THEME["accent"],
                                 font=self.f_small)
        self.lbl_mode.pack(side="left")
        self.lbl_mem = tk.Label(top, text="", bg=THEME["display"], fg=THEME["accent"],
                                font=self.f_small)
        self.lbl_mem.pack(side="left", padx=10)
        self.lbl_expr = tk.Label(box, text="", bg=THEME["display"], fg=THEME["dim"],
                                 font=self.f_expr, anchor="e")
        self.lbl_expr.pack(fill="x", pady=(6, 0))
        self.lbl_res = tk.Label(box, text="0", bg=THEME["display"], fg=THEME["fg"],
                                font=self.f_res, anchor="e")
        self.lbl_res.pack(fill="x")

    def _build_buttons(self):
        grid = tk.Frame(self, bg=THEME["bg"])
        grid.pack(fill="both", expand=True, padx=8, pady=(0, 10))
        for r, row in enumerate(LAYOUT):
            grid.rowconfigure(r, weight=1, uniform="r")
            for c, spec in enumerate(row):
                grid.columnconfigure(c, weight=1, uniform="c")
                label, alt, act, alt_act, kind = spec
                bg, hov = THEME[kind], THEME[kind + "_h"]
                b = tk.Label(grid, text=label, bg=bg, fg=THEME["fg"], font=self.f_btn,
                             cursor="hand2")
                b.grid(row=r, column=c, sticky="nsew", padx=2, pady=2, ipady=6)
                b.bind("<Enter>", lambda e, w=b, h=hov: w.config(bg=h))
                b.bind("<Leave>", lambda e, w=b, k=kind, s=spec: self._leave(w, k, s))
                b.bind("<Button-1>", lambda e, s=spec: self.activate(s))
                self.buttons[label] = (b, spec)

    def _leave(self, widget, kind, spec):
        # keep "2nd" highlighted while active
        active = spec[0] == "2nd" and self.shift
        widget.config(bg=THEME["accent"] if active else THEME[kind])

    def _bind_keys(self):
        self.bind("<Key>", self.on_key)
        self.bind("<Return>", lambda e: self.equals())
        self.bind("<KP_Enter>", lambda e: self.equals())
        self.bind("<BackSpace>", lambda e: self.backspace())
        self.bind("<Escape>", lambda e: self.clear())

    # ---- actions
    def activate(self, spec):
        label, alt, act, alt_act, kind = spec
        if self.shift and alt_act:
            act = alt_act
        typ, val = act
        if typ == "ins":
            self.insert(val)
        else:
            {"mc": self.mem_clear, "mr": self.mem_recall, "m+": lambda: self.mem_add(1),
             "m-": lambda: self.mem_add(-1), "ms": self.mem_store,
             "shift": self.toggle_shift, "deg": self.toggle_deg, "hist": self.show_history,
             "clear": self.clear, "back": self.backspace, "neg": self.negate,
             "eq": self.equals}[val]()
        if typ == "ins" and self.shift and label not in ("2nd",):
            self.toggle_shift()   # 2nd is one-shot, like most calculators

    def insert(self, text):
        if self.fresh:
            if text[0] in OPERATORS:          # continue calculating with the result
                self.expr = "Ans"
            else:
                self.expr = ""
            self.fresh = False
        self.expr += text
        self.refresh()

    def backspace(self):
        if self.fresh:
            return self.clear()
        # remove a whole function token such as "sin(" at once
        m = re.search(r"(asin\(|acos\(|atan\(|sin\(|cos\(|tan\(|ln\(|log\(|exp\(|cbrt\(|"
                      r"sqrt\(|fact\(|abs\(|Ans)$", self.expr)
        self.expr = self.expr[:-len(m.group(0))] if m else self.expr[:-1]
        self.refresh()

    def clear(self):
        self.expr, self.fresh = "", False
        self.lbl_expr.config(text="")
        self.refresh()

    def negate(self):
        if not self.expr:
            self.expr = "−"
        elif self.expr.startswith("−"):
            self.expr = self.expr[1:]
        else:
            self.expr = "−" + self.expr
        self.fresh = False
        self.refresh()

    def equals(self):
        if not self.expr:
            return
        try:
            value = safe_eval(self.expr, self.deg, self.ans)
            text = fmt(value)
        except ZeroDivisionError:
            return self.show_error("Cannot divide by zero")
        except Exception:
            return self.show_error("Invalid input")
        self.history.append((self.expr, text))
        self.ans = float(value)
        self.lbl_expr.config(text=self.expr + " =")
        self.expr = text
        self.fresh = True
        self.lbl_res.config(text=text, fg=THEME["fg"])
        self.update_history()

    def show_error(self, msg):
        self.lbl_res.config(text=msg, fg="#ff6b6b", font=self.f_expr)

    # ---- memory
    def _current_value(self):
        try:
            return float(safe_eval(self.expr or "0", self.deg, self.ans))
        except Exception:
            return None

    def mem_store(self):
        v = self._current_value()
        if v is not None:
            self.memory = v
            self.refresh()

    def mem_add(self, sign):
        v = self._current_value()
        if v is not None:
            self.memory += sign * v
            self.refresh()

    def mem_recall(self):
        self.insert(fmt(self.memory))

    def mem_clear(self):
        self.memory = 0.0
        self.refresh()

    # ---- toggles
    def toggle_deg(self):
        self.deg = not self.deg
        self.refresh()

    def toggle_shift(self):
        self.shift = not self.shift
        for label, (btn, spec) in self.buttons.items():
            _, alt, _, _, kind = spec
            if label == "2nd":
                btn.config(bg=THEME["accent"] if self.shift else THEME["func"],
                           fg="#000" if self.shift else THEME["fg"])
            elif alt and label != "DEG":
                btn.config(text=alt if self.shift else label)

    # ---- display
    def refresh(self):
        self.lbl_mode.config(text="DEG" if self.deg else "RAD")
        b = self.buttons.get("DEG")
        if b:
            b[0].config(text="DEG" if self.deg else "RAD")
        self.lbl_mem.config(text="M" if self.memory else "")
        if not self.fresh:
            self.lbl_expr.config(text=self.expr[-40:])
            # live preview
            if self.expr:
                v = self._current_value()
                preview = fmt(v) if v is not None else ""
                self.lbl_res.config(text=preview or "…", fg=THEME["dim"], font=self.f_res)
            else:
                self.lbl_res.config(text="0", fg=THEME["fg"], font=self.f_res)
        else:
            self.lbl_res.config(font=self.f_res)

    # ---- history window
    def show_history(self):
        if self.hist_win and self.hist_win.winfo_exists():
            self.hist_win.destroy()
            return
        w = self.hist_win = tk.Toplevel(self, bg=THEME["bg"])
        w.title("History")
        w.geometry("320x380")
        tk.Label(w, text="Double-click an entry to reuse its result", bg=THEME["bg"],
                 fg=THEME["dim"], font=self.f_small).pack(pady=6)
        self.hist_list = tk.Listbox(w, bg=THEME["display"], fg=THEME["fg"],
                                    selectbackground=THEME["eq"], font=self.f_btn,
                                    bd=0, highlightthickness=0, activestyle="none")
        self.hist_list.pack(fill="both", expand=True, padx=10, pady=(0, 6))
        self.hist_list.bind("<Double-Button-1>", self.recall_history)
        tk.Button(w, text="Clear history", command=self.clear_history,
                  bg=THEME["ctrl"], fg=THEME["fg"], bd=0, pady=6).pack(pady=(0, 10))
        self.update_history()

    def update_history(self):
        if self.hist_win and self.hist_win.winfo_exists():
            self.hist_list.delete(0, "end")
            for ex, res in reversed(self.history):
                self.hist_list.insert("end", f"{ex} = {res}")

    def recall_history(self, _):
        sel = self.hist_list.curselection()
        if sel:
            ex, res = list(reversed(self.history))[sel[0]]
            self.fresh = False
            self.insert(res)

    def clear_history(self):
        self.history.clear()
        self.update_history()

    # ---- keyboard
    def on_key(self, e):
        ch = e.char
        if not ch:
            return
        keymap = {"*": "×", "/": "÷", "-": "−", "p": "π", "^": "^"}
        if ch in "0123456789.+()%^*/-p":
            self.insert(keymap.get(ch, ch))
        elif ch == "=":
            self.equals()
        elif ch == "!":
            self.insert("fact(")


if __name__ == "__main__":
    Calculator().mainloop()