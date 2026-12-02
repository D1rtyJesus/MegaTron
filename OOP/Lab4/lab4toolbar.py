import tkinter as tk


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


class Toolbar(tk.Frame):
    def __init__(self, parent: tk.Widget, tools: list[str], on_select):
        super().__init__(parent, bd=1, relief=tk.RAISED)
        self.tools = tools
        self.on_select = on_select
        self.icons: dict[str, tk.PhotoImage] = {}
        self.btns: dict[str, tk.Button] = {}
        self.tips: list[ToolTip] = []

        self._make_icons()
        self._build()

    def _make_icons(self):
        img1 = tk.PhotoImage(width=16, height=16)
        for x in range(6, 10):
            for y in range(6, 10):
                img1.put("#000000", (x, y))
        self.icons["Крапка"] = img1

        img2 = tk.PhotoImage(width=16, height=16)
        for i in range(2, 14):
            img2.put("#000000", (i, 15 - i))
            img2.put("#000000", (i, 14 - i))
        self.icons["Лінія"] = img2

        img3 = tk.PhotoImage(width=16, height=16)
        for x in range(2, 14):
            img3.put("#000000", (x, 3))
            img3.put("#000000", (x, 12))
        for y in range(3, 13):
            img3.put("#000000", (2, y))
            img3.put("#000000", (13, y))
        self.icons["Прямокутник"] = img3

        img4 = tk.PhotoImage(width=16, height=16)
        for x in range(2, 14):
            for y in range(3, 13):
                a = (x - 7.5) / 5.5
                b = (y - 7.5) / 4.5
                d = a * a + b * b
                if 0.65 <= d <= 1.05:
                    img4.put("#000000", (x, y))
                elif d < 0.65:
                    img4.put("#ffa500", (x, y))
        self.icons["Еліпс"] = img4

        img5 = tk.PhotoImage(width=16, height=16)
        for i in range(4, 12):
            img5.put("#000000", (i, 15 - i))
        for cx, cy in [(3.5, 11.5), (11.5, 3.5)]:
            for x in range(1, 15):
                for y in range(1, 15):
                    d = (x - cx) ** 2 + (y - cy) ** 2
                    if 2.3 <= d <= 6.3:
                        img5.put("#000000", (x, y))
                    elif d < 2.3:
                        img5.put("#a8d8ff", (x, y))
        self.icons["Лінія з кружечками"] = img5

        img6 = tk.PhotoImage(width=16, height=16)
        col = "#1f4e79"
        for x in range(2, 11):
            img6.put(col, (x, 6))
            img6.put(col, (x, 14))
        for y in range(6, 15):
            img6.put(col, (2, y))
            img6.put(col, (10, y))
        for x in range(6, 15):
            img6.put(col, (x, 2))
            img6.put(col, (x, 10))
        for y in range(2, 11):
            img6.put(col, (6, y))
            img6.put(col, (14, y))
        for t in range(5):
            img6.put(col, (2 + t, 6 - t))
            img6.put(col, (10 + t, 6 - t))
            img6.put(col, (10 + t, 14 - t))
            img6.put(col, (2 + t, 14 - t))
        self.icons["Каркас куба"] = img6

    def _build(self):
        for name in self.tools:
            b = tk.Button(
                self,
                image=self.icons[name],
                relief=tk.RAISED,
                bd=1,
                command=lambda n=name: self.on_select(n)
            )
            b.pack(side=tk.LEFT, padx=2, pady=2)
            self.btns[name] = b
            self.tips.append(ToolTip(b, name))

    def set_active(self, active_name: str):
        for name, b in self.btns.items():
            if name == active_name:
                b.config(relief=tk.SUNKEN, bg="#d9e8fb")
            else:
                b.config(relief=tk.RAISED, bg="SystemButtonFace")
