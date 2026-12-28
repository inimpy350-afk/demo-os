"""DemoOS: a pretend operating system. Everything lives in memory only."""
import ast
import operator
import time
import tkinter as tk

root = tk.Tk()
root.title("DemoOS")
root.geometry("1000x640")
desk = tk.Frame(root, bg="#1d3b5c")
desk.pack(fill="both", expand=True)
bar = tk.Frame(root, bg="#101820", height=36)
bar.pack(fill="x")
files = {"welcome.txt": "Welcome to DemoOS!\nNothing here is saved to your real PC."}


def window(title, w=420, h=280):
    """A draggable window inside the desktop."""
    frame = tk.Frame(desk, bg="#dde3ea", bd=2, relief="raised")
    head = tk.Frame(frame, bg="#2f6fed")
    head.pack(fill="x")
    tk.Label(head, text=title, bg="#2f6fed", fg="white").pack(side="left", padx=6)
    tk.Button(head, text="✕", command=frame.destroy, bd=0, bg="#e5484d", fg="white").pack(side="right")
    body = tk.Frame(frame)
    body.pack(fill="both", expand=True)
    offset = len(desk.winfo_children()) % 8 * 25
    frame.place(x=160 + offset, y=30 + offset, width=w, height=h)
    start = [0, 0]

    def press(e):
        start[:] = e.x_root - frame.winfo_x(), e.y_root - frame.winfo_y()
        frame.lift()

    head.bind("<Button-1>", press)
    head.bind("<B1-Motion>", lambda e: frame.place(x=e.x_root - start[0], y=e.y_root - start[1]))
    frame.lift()
    return body


def notepad(name="note.txt"):
    body = window("Notepad")
    top = tk.Frame(body)
    top.pack(fill="x")
    entry = tk.Entry(top)
    entry.insert(0, name)
    entry.pack(side="left", fill="x", expand=True)
    text = tk.Text(body)
    text.insert("1.0", files.get(name, ""))

    def save():
        files[entry.get().strip() or "note.txt"] = text.get("1.0", "end-1c")

    tk.Button(top, text="Save", command=save).pack(side="right")
    text.pack(fill="both", expand=True)


def explorer():
    body = window("Files", 300, 260)
    box = tk.Listbox(body)
    box.pack(fill="both", expand=True)

    def refresh():
        box.delete(0, "end")
        for name in sorted(files):
            box.insert("end", name)

    def delete():
        for i in box.curselection():
            files.pop(box.get(i), None)
        refresh()

    box.bind("<Double-Button-1>", lambda e: [notepad(box.get(i)) for i in box.curselection()])
    tk.Button(body, text="Refresh", command=refresh).pack(side="left")
    tk.Button(body, text="Delete", command=delete).pack(side="right")
    refresh()


OPS = {ast.Add: operator.add, ast.Sub: operator.sub,
       ast.Mult: operator.mul, ast.Div: operator.truediv}


def solve(node):
    """Safe maths: only numbers and + - * /, never runs real code."""
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return -solve(node.operand)
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](solve(node.left), solve(node.right))
    raise ValueError


def calc(expression):
    try:
        return str(solve(ast.parse(expression, mode="eval").body))
    except Exception:
        return "Error"


def calculator():
    body = window("Calculator", 260, 280)
    screen = tk.Entry(body, font=("Consolas", 18), justify="right")
    screen.grid(row=0, column=0, columnspan=4, sticky="nsew")

    def tap(key):
        value = screen.get()
        if key in ("C", "="):
            screen.delete(0, "end")
            if key == "=":
                screen.insert(0, calc(value))
        else:
            screen.insert("end", key)

    for i, key in enumerate("789/456*123-C0=+"):
        tk.Button(body, text=key, command=lambda k=key: tap(k)).grid(
            row=i // 4 + 1, column=i % 4, sticky="nsew")
    for i in range(4):
        body.columnconfigure(i, weight=1)
        body.rowconfigure(i + 1, weight=1)


def terminal():
    body = window("Terminal", 480, 300)
    out = tk.Text(body, bg="black", fg="#6dff8a", height=10)
    entry = tk.Entry(body, bg="black", fg="white", insertbackground="white")
    entry.pack(side="bottom", fill="x")
    out.pack(fill="both", expand=True)
    out.insert("end", "DemoOS terminal. Type help\n")

    def run(event):
        line = entry.get()
        entry.delete(0, "end")
        cmd, _, arg = line.strip().partition(" ")
        if cmd == "clear":
            out.delete("1.0", "end")
            return
        answers = {
            "help": "help, ls, cat NAME, rm NAME, echo TEXT, calc 2+2, time, clear",
            "ls": "  ".join(sorted(files)),
            "cat": files.get(arg, "No such file"),
            "rm": "Deleted" if cmd == "rm" and files.pop(arg, None) is not None else "No such file",
            "echo": arg,
            "calc": calc(arg),
            "time": time.strftime("%H:%M:%S"),
        }
        out.insert("end", f"> {line}\n{answers.get(cmd, 'Unknown command')}\n")
        out.see("end")

    entry.bind("<Return>", run)
    entry.focus()


apps = {"📝 Notepad": notepad, "📁 Files": explorer, "🧮 Calculator": calculator, "💻 Terminal": terminal}
for row, (label, app) in enumerate(apps.items()):
    tk.Button(desk, text=label, width=14, height=2, command=app).place(x=15, y=20 + row * 60)
    tk.Button(bar, text=label.split()[0], command=app).pack(side="left", padx=2, pady=3)
tk.Button(bar, text="⏻ Shut down", command=root.destroy).pack(side="right", padx=4)
clock = tk.Label(bar, bg="#101820", fg="white")
clock.pack(side="right", padx=10)


def tick():
    clock.config(text=time.strftime("%H:%M"))
    root.after(1000, tick)


tick()
root.mainloop()
