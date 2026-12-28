import ast
import operator
import tkinter as tk
from tkinter import messagebox

BG = "#101b2d"
KEY = "#1b2c46"
OP = "#304466"
ACCENT = "#7667f5"
TEXT = "#edf3ff"

class CalculatorFrame(tk.Frame):
    """Calculatrice simple ; un callback est appelé après chaque calcul réussi."""
    def __init__(self, parent, on_calculation=None, on_error=None):
        super().__init__(parent, bg=BG)
        self.on_calculation = on_calculation
        self.on_error = on_error
        self.expression = tk.StringVar()
        display = tk.Entry(self, textvariable=self.expression, font=("Segoe UI", 25, "bold"),
                           justify="right", bg="#091423", fg=TEXT, insertbackground=TEXT,
                           relief="flat", borderwidth=0, highlightthickness=1, highlightbackground="#263b59")
        display.grid(row=0, column=0, columnspan=4, sticky="ew", ipady=14, pady=(0, 10))
        buttons = [
            ("7", "8", "9", "÷"),
            ("4", "5", "6", "×"),
            ("1", "2", "3", "−"),
            ("C", "0", ".", "+"),
            ("(", ")", "⌫", "=")
        ]
        for r, row in enumerate(buttons, start=1):
            for c, value in enumerate(row):
                bg = ACCENT if value == "=" else (OP if value in "÷×−+" else KEY)
                fg = "#ffffff" if value in "÷×−+=" else TEXT
                button = tk.Button(self, text=value, command=lambda v=value: self.press(v),
                                   bg=bg, fg=fg, activebackground="#9185ff", activeforeground="#ffffff",
                                   font=("Segoe UI", 13, "bold"), relief="flat", borderwidth=0,
                                   cursor="hand2", height=1)
                button.grid(row=r, column=c, sticky="ew", padx=4, pady=4, ipady=10)
        for c in range(4):
            self.columnconfigure(c, weight=1)

    @classmethod
    def _safe_evaluate(cls, expression):
        """Evaluate only numeric literals and basic arithmetic AST nodes."""
        operations = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
        }
        unary_operations = {ast.UAdd: operator.pos, ast.USub: operator.neg}

        def visit(node):
            if isinstance(node, ast.Expression):
                return visit(node.body)
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in operations:
                return operations[type(node.op)](visit(node.left), visit(node.right))
            if isinstance(node, ast.UnaryOp) and type(node.op) in unary_operations:
                return unary_operations[type(node.op)](visit(node.operand))
            raise ValueError("Expression mathématique invalide")

        tree = ast.parse(expression, mode="eval")
        return visit(tree)

    def press(self, value):
        current = self.expression.get()
        if value == "C":
            self.expression.set("")
        elif value == "⌫":
            self.expression.set(current[:-1])
        elif value == "=":
            try:
                expression = current.replace("÷", "/").replace("×", "*").replace("−", "-")
                result = self._safe_evaluate(expression)
                result_text = str(result)
                display_expression = current.strip()
                self.expression.set(result_text)
                if self.on_calculation is not None:
                    self.on_calculation(display_expression, result_text)
            except ZeroDivisionError:
                if self.on_error is not None:
                    self.on_error(current, "DIVISION_BY_ZERO")
                messagebox.showerror("Erreur", "Division par zéro impossible.")
            except Exception:
                if self.on_error is not None:
                    self.on_error(current, "INVALID_EXPRESSION")
                messagebox.showerror("Erreur", "Expression mathématique invalide.")
        else:
            mapping = {"÷": "/", "×": "*", "−": "-"}
            self.expression.set(current + mapping.get(value, value))
