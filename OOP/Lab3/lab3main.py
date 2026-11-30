import tkinter as tk
from tkinter import messagebox
from lab3shapes import Shape, PointShape, LineShape, RectShape, EllipseShape

N = 129


class ToolTip:
    def __init__(self, widget: tk.Widget, text: str):
        self.widget = widget
        self.text = text
        self.tip_win = None
        self.widget.bind("<Enter>", self.on_enter)
        self.widget.bind("<Leave>", self.on_leave)

    def on_enter(self, event=None):
        if self.tip_win or not self.text:
            return
        x = self.widget.winfo_rootx() + 10
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        self.tip_win = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        lbl = tk.Label(
            tw, text=self.text, background="#ffffe0",
            relief=tk.SOLID, borderwidth=1, font=("Segoe UI", 9)
        )
        lbl.pack(ipadx=4, ipady=2)

    def on_leave(self, event=None):
        if self.tip_win:
            self.tip_win.destroy()
            self.tip_win = None


class PaintApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.geometry("800x600")

        self.pcshape: list[Shape] = []
        self.tool = tk.StringVar(value="Крапка")

        self.is_draw = False
        self.x0 = 0
        self.y0 = 0
        self.temp_id = None

        self.icons: dict[str, tk.PhotoImage] = {}
        self.tb_buttons: dict[str, tk.Button] = {}
        self.tooltips: list[ToolTip] = []

        self._init_icons()
        self._create_menu()
        self._create_toolbar()
        self._create_canvas()
        self.sync_tool_ui()

    def _init_icons(self):
        img_pt = tk.PhotoImage(width=16, height=16)
        for x in range(6, 10):
            for y in range(6, 10):
                img_pt.put("#000000", (x, y))
        self.icons["Крапка"] = img_pt

        img_line = tk.PhotoImage(width=16, height=16)
        for i in range(2, 14):
            img_line.put("#000000", (i, 15 - i))
            img_line.put("#000000", (i, 14 - i))
        self.icons["Лінія"] = img_line

        img_rect = tk.PhotoImage(width=16, height=16)
        for x in range(2, 14):
            img_rect.put("#000000", (x, 3))
            img_rect.put("#000000", (x, 12))
        for y in range(3, 13):
            img_rect.put("#000000", (2, y))
            img_rect.put("#000000", (13, y))
        self.icons["Прямокутник"] = img_rect

        img_el = tk.PhotoImage(width=16, height=16)
        for x in range(2, 14):
            for y in range(3, 13):
                dx = (x - 7.5) / 5.5
                dy = (y - 7.5) / 4.5
                d = dx * dx + dy * dy
                if 0.65 <= d <= 1.05:
                    img_el.put("#000000", (x, y))
                elif d < 0.65:
                    img_el.put("#ffa500", (x, y))
        self.icons["Еліпс"] = img_el

    def _create_menu(self):
        menubar = tk.Menu(self.root)

        m_file = tk.Menu(menubar, tearoff=0)
        m_file.add_command(label="Очистити", command=self.clear)
        m_file.add_separator()
        m_file.add_command(label="Вихід", command=self.root.quit)
        menubar.add_cascade(label="Файл", menu=m_file)

        m_obj = tk.Menu(menubar, tearoff=0)
        for item in ["Крапка", "Лінія", "Прямокутник", "Еліпс"]:
            m_obj.add_radiobutton(
                label=item,
                variable=self.tool,
                value=item,
                command=self.sync_tool_ui
            )
        menubar.add_cascade(label="Об'єкти", menu=m_obj)

        m_help = tk.Menu(menubar, tearoff=0)
        m_help.add_command(label="Про програму", command=self.dialog_info)
        menubar.add_cascade(label="Довідка", menu=m_help)

        self.root.config(menu=menubar)

    def _create_toolbar(self):
        tb = tk.Frame(self.root, bd=1, relief=tk.RAISED)
        tb.pack(side=tk.TOP, fill=tk.X)

        for name in ["Крапка", "Лінія", "Прямокутник", "Еліпс"]:
            btn = tk.Button(
                tb,
                image=self.icons[name],
                relief=tk.RAISED,
                bd=1,
                command=lambda n=name: self.on_toolbar_click(n)
            )
            btn.pack(side=tk.LEFT, padx=2, pady=2)
            self.tb_buttons[name] = btn
            self.tooltips.append(ToolTip(btn, name))

    def _create_canvas(self):
        self.canvas = tk.Canvas(self.root, bg="white")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.canvas.bind("<ButtonPress-1>", self.on_lbutton_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_lbutton_up)

    def on_toolbar_click(self, name: str):
        self.tool.set(name)
        self.sync_tool_ui()

    def sync_tool_ui(self):
        cur = self.tool.get()
        self.root.title(f"OOP_lab3 - [{cur}]")
        for name, btn in self.tb_buttons.items():
            if name == cur:
                btn.config(relief=tk.SUNKEN, bg="#d9e8fb")
            else:
                btn.config(relief=tk.RAISED, bg="SystemButtonFace")

    def dialog_info(self):
        messagebox.showinfo(
            "Про програму",
            f"Лабораторна робота №3\nВаріант: 29\n"
            f"Максимум фігур у статичному масиві: {N}"
        )

    def on_lbutton_down(self, event):
        if len(self.pcshape) >= N:
            messagebox.showwarning("Помилка", f"Переповнення статичного масиву ({N} елементів)!")
            return

        self.is_draw = True
        self.x0 = event.x
        self.y0 = event.y

        if self.tool.get() == "Крапка":
            pt = PointShape()
            pt.set_coords(self.x0, self.y0, self.x0, self.y0)
            self.pcshape.append(pt)
            pt.show(self.canvas)
            self.is_draw = False

    def on_mouse_move(self, event):
        if not self.is_draw:
            return

        if self.temp_id is not None:
            self.canvas.delete(self.temp_id)

        t = self.tool.get()

        if t == "Лінія":
            self.temp_id = self.canvas.create_line(
                self.x0, self.y0, event.x, event.y,
                fill="red", width=1
            )
        elif t == "Прямокутник":
            a = abs(event.x - self.x0)
            b = abs(event.y - self.y0)
            self.temp_id = self.canvas.create_rectangle(
                self.x0 - a, self.y0 - b,
                self.x0 + a, self.y0 + b,
                outline="red", width=1
            )
        elif t == "Еліпс":
            self.temp_id = self.canvas.create_oval(
                self.x0, self.y0, event.x, event.y,
                outline="red", width=1
            )

    def on_lbutton_up(self, event):
        if not self.is_draw:
            return

        self.is_draw = False

        if self.temp_id is not None:
            self.canvas.delete(self.temp_id)
            self.temp_id = None

        if len(self.pcshape) >= N:
            return

        t = self.tool.get()
        item_1 = None

        if t == "Лінія":
            item_1 = LineShape()
        elif t == "Прямокутник":
            item_1 = RectShape()
        elif t == "Еліпс":
            item_1 = EllipseShape()

        if item_1:
            item_1.set_coords(self.x0, self.y0, event.x, event.y)
            self.pcshape.append(item_1)

        self.redraw_all()

    def redraw_all(self):
        self.canvas.delete("all")
        for s in self.pcshape:
            s.show(self.canvas)

    def clear(self):
        self.pcshape.clear()
        self.canvas.delete("all")


if __name__ == "__main__":
    tk_root = tk.Tk()
    app = PaintApp(tk_root)
    tk_root.mainloop()