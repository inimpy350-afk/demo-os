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
class Disk(dict):
    def pop(self, name, default=None):
        if name in self:
            trash[name] = self[name]
        return super().pop(name, default)


files = Disk({"welcome.txt": "Welcome to DemoOS!\nNothing here is saved to your real PC."})


def window(title, w=420, h=280):
    """A draggable window inside the desktop."""
    frame = tk.Frame(desk, bg="#dde3ea", bd=2, relief="raised")
    frame.app_name = title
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


# ---------- App Store: 500 extras ----------
import colorsys
import random


def output(title, message):
    tk.Label(window(title, 300, 320), text=message, font=("Consolas", 12), justify="left").pack(expand=True)


def theme(i):
    rgb = colorsys.hsv_to_rgb((i * 0.137) % 1, 0.6, 0.3 + (i % 5) * 0.1)
    desk.config(bg="#%02x%02x%02x" % tuple(int(v * 255) for v in rgb))


def timer(seconds):
    label = tk.Label(window(f"Timer {seconds}s", 220, 120), font=("Consolas", 24))
    label.pack(expand=True)

    def count(left):
        if label.winfo_exists():
            label.config(text=f"{left}s" if left else "Time's up!")
            if left:
                root.after(1000, count, left - 1)

    count(seconds)


def dice(sides):
    body = window(f"Dice d{sides}", 220, 150)
    label = tk.Label(body, text="?", font=("Consolas", 30))
    label.pack(expand=True)
    tk.Button(body, text="Roll", command=lambda: label.config(text=random.randint(1, sides))).pack()


def guess(top):
    body = window(f"Guess 1-{top}", 260, 150)
    secret = [random.randint(1, top)]
    info = tk.Label(body, text=f"Guess a number from 1 to {top}")
    info.pack(pady=8)
    entry = tk.Entry(body)
    entry.pack()

    def check(event=None):
        try:
            n = int(entry.get())
        except ValueError:
            info.config(text="Type a whole number")
            return
        entry.delete(0, "end")
        if n == secret[0]:
            info.config(text="Correct! New number picked.")
            secret[0] = random.randint(1, top)
        else:
            info.config(text="Higher" if n < secret[0] else "Lower")

    entry.bind("<Return>", check)
    tk.Button(body, text="Check", command=check).pack(pady=6)


def converter(name, factor):
    body = window(name, 280, 130)
    entry = tk.Entry(body)
    entry.pack(pady=10)
    result = tk.Label(body, font=("Consolas", 14))

    def convert():
        try:
            result.config(text=f"{float(entry.get().replace(',', '.')) * factor:.4g}")
        except ValueError:
            result.config(text="Type a number")

    tk.Button(body, text="Convert", command=convert).pack()
    result.pack()


UNITS = [("km", "miles", 0.621371), ("m", "feet", 3.28084), ("cm", "inches", 0.393701),
         ("kg", "pounds", 2.20462), ("g", "ounces", 0.035274), ("liters", "gallons", 0.264172),
         ("km/h", "mph", 0.621371), ("hours", "minutes", 60), ("days", "hours", 24),
         ("GB", "MB", 1024)]
store = {}
for i in range(1, 151):
    store[f"Wallpaper {i}"] = lambda i=i: theme(i)
for i in range(1, 101):
    table = "\n".join(f"{i} x {n} = {i * n}" for n in range(1, 13))
    store[f"Times table {i}"] = lambda i=i, t=table: output(f"Times table {i}", t)
    store[f"Timer {i} seconds"] = lambda i=i: timer(i)
for i in range(2, 101):
    store[f"Dice with {i} sides"] = lambda i=i: dice(i)
for a, b, f in UNITS:
    store[f"Convert {a} to {b}"] = lambda n=f"{a} to {b}", f=f: converter(n, f)
    store[f"Convert {b} to {a}"] = lambda n=f"{b} to {a}", f=f: converter(n, 1 / f)
for i in range(1, 32):
    store[f"Guess game 1-{i * 10}"] = lambda i=i: guess(i * 10)


def app_store():
    body = window(f"App Store ({len(store)} things)", 320, 400)
    search = tk.Entry(body)
    search.pack(fill="x")
    box = tk.Listbox(body)
    box.pack(fill="both", expand=True)

    def refresh(event=None):
        box.delete(0, "end")
        for name in store:
            if search.get().lower() in name.lower():
                box.insert("end", name)

    def open_item(event=None):
        for i in box.curselection():
            store[box.get(i)]()

    search.bind("<KeyRelease>", refresh)
    box.bind("<Double-Button-1>", open_item)
    tk.Button(body, text="Open", command=open_item).pack(fill="x")
    refresh()


tk.Button(desk, text="🛒 App Store", width=14, height=2, command=app_store).place(x=15, y=260)


# ---------- Things a real PC has ----------
import calendar

trash = {}


def recycle_bin():
    body = window("Recycle Bin", 320, 260)
    box = tk.Listbox(body)
    box.pack(fill="both", expand=True)

    def refresh():
        box.delete(0, "end")
        for name in sorted(trash):
            box.insert("end", name)

    def restore():
        for i in box.curselection():
            name = box.get(i)
            if name in trash:
                files[name] = trash.pop(name)
        refresh()

    def empty():
        trash.clear()
        refresh()

    tk.Button(body, text="Restore", command=restore).pack(side="left")
    tk.Button(body, text="Refresh", command=refresh).pack(side="left")
    tk.Button(body, text="Empty", command=empty).pack(side="right")
    refresh()


def paint():
    body = window("Paint", 520, 380)
    tools = tk.Frame(body)
    tools.pack(fill="x")
    canvas = tk.Canvas(body, bg="white")
    pen = {"color": "black", "last": None}
    for color in ("black", "red", "orange", "green", "blue", "purple", "white"):
        tk.Button(tools, bg=color, width=2, command=lambda c=color: pen.update(color=c)).pack(side="left")
    size = tk.Scale(tools, from_=1, to=30, orient="horizontal")
    size.pack(side="left", padx=8)
    tk.Button(tools, text="Clear", command=lambda: canvas.delete("all")).pack(side="right")
    canvas.pack(fill="both", expand=True)

    def draw(e):
        x, y = pen["last"] or (e.x, e.y)
        canvas.create_line(x, y, e.x, e.y, fill=pen["color"], width=size.get(), capstyle="round")
        pen["last"] = (e.x, e.y)

    canvas.bind("<Button-1>", draw)
    canvas.bind("<B1-Motion>", draw)
    canvas.bind("<ButtonRelease-1>", lambda e: pen.update(last=None))


def task_manager():
    body = window("Task Manager", 300, 280)
    box = tk.Listbox(body)
    box.pack(fill="both", expand=True)
    shown = []

    def refresh():
        shown[:] = [w for w in desk.winfo_children() if hasattr(w, "app_name")]
        box.delete(0, "end")
        for w in shown:
            box.insert("end", w.app_name)

    def end_task():
        for i in box.curselection():
            shown[i].destroy()
        if box.winfo_exists():
            refresh()

    tk.Button(body, text="End task", command=end_task).pack(side="right")
    tk.Button(body, text="Refresh", command=refresh).pack(side="left")
    refresh()


def calendar_app():
    body = window("Calendar", 260, 220)
    now = time.localtime()
    tk.Label(body, text=calendar.month(now.tm_year, now.tm_mon),
             font=("Consolas", 14), justify="left").pack(expand=True)


def browser():
    body = window("Web Browser (offline)", 480, 300)
    pages = {"demo.home": "Welcome! Try demo.news or demo.help",
             "demo.news": "Local computer declared 'very cool'.",
             "demo.help": "These pages are pretend. Nothing goes online."}
    address = tk.Entry(body)
    address.insert(0, "demo.home")
    address.pack(fill="x")
    page = tk.Label(body, font=("Arial", 13), wraplength=440)

    def go(event=None):
        page.config(text=pages.get(address.get().strip(), "404: page not found"))

    address.bind("<Return>", go)
    tk.Button(body, text="Go", command=go).pack()
    page.pack(expand=True)
    go()


def settings():
    body = window("Settings", 300, 240)
    tk.Label(body, text="Background").pack(pady=6)
    for name, color in (("Blue", "#1d3b5c"), ("Dark", "#15151c"), ("Green", "#1f4d3a"), ("Pink", "#8a3b66")):
        tk.Button(body, text=name, command=lambda c=color: desk.config(bg=c)).pack(fill="x", padx=30)
    tk.Label(body, text="DemoOS 2.0").pack(pady=8)


def boot():
    screen = tk.Frame(root, bg="black")
    screen.place(x=0, y=0, relwidth=1, relheight=1)
    tk.Label(screen, text="DemoOS\n\nStarting...", bg="black", fg="white",
             font=("Consolas", 24)).pack(expand=True)
    screen.lift()
    root.after(2500, screen.destroy)


def restart():
    for w in desk.winfo_children():
        if hasattr(w, "app_name"):
            w.destroy()
    boot()


more = {"🎨 Paint": paint, "🌐 Browser": browser, "📅 Calendar": calendar_app,
        "📊 Task Manager": task_manager, "⚙ Settings": settings, "🗑 Recycle Bin": recycle_bin}
for row, (label, app) in enumerate(more.items()):
    tk.Button(desk, text=label, width=14, height=2, command=app).place(x=140, y=20 + row * 60)

menu = tk.Menu(root, tearoff=0)
for label, app in {**apps, **more, "🛒 App Store": app_store}.items():
    menu.add_command(label=label, command=app)
menu.add_separator()
menu.add_command(label="Restart", command=restart)
menu.add_command(label="Shut down", command=root.destroy)


def open_menu(event):
    menu.tk_popup(event.x_root, event.y_root)


start_button = tk.Button(bar, text="⊞ Start")
start_button.pack(side="left", padx=4, before=bar.winfo_children()[0])
start_button.bind("<Button-1>", open_menu)
desk.bind("<Button-3>", open_menu)
boot()


tick()
root.mainloop()
