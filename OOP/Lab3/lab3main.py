import tkinter as tk
from tkinter import messagebox
from lab3toolbar import Toolbar
from lab3editor import ShapeEditor, N


class PaintApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.geometry("1080x1080")
        self.tool = tk.StringVar(value="Крапка")

        self._create_menu()
        self.tb = Toolbar(self.root, self.on_tool_select)
        self.tb.pack(side=tk.TOP, fill=tk.X)

        self.editor = ShapeEditor(self.root)
        self.editor.canvas.pack(fill=tk.BOTH, expand=True)

        self.sync_ui()

    def _create_menu(self):
        menubar = tk.Menu(self.root)

        m_file = tk.Menu(menubar, tearoff=0)
        m_file.add_command(label="Очистити", command=self.on_clear)
        m_file.add_separator()
        m_file.add_command(label="Вихід", command=self.root.quit)
        menubar.add_cascade(label="Файл", menu=m_file)

        m_obj = tk.Menu(menubar, tearoff=0)
        for item in ["Крапка", "Лінія", "Прямокутник", "Еліпс"]:
            m_obj.add_radiobutton(
                label=item,
                variable=self.tool,
                value=item,
                command=self.sync_ui
            )
        menubar.add_cascade(label="Об'єкти", menu=m_obj)

        m_help = tk.Menu(menubar, tearoff=0)
        m_help.add_command(label="Про програму", command=self.dialog_info)
        menubar.add_cascade(label="Довідка", menu=m_help)

        self.root.config(menu=menubar)

    def on_tool_select(self, name: str):
        self.tool.set(name)
        self.sync_ui()

    def sync_ui(self):
        cur = self.tool.get()
        self.editor.current_tool = cur
        self.root.title(f"OOP_lab3 - [{cur}]")
        self.tb.set_active(cur)

    def on_clear(self):
        self.editor.clear()

    def dialog_info(self):
        messagebox.showinfo(
            "Про програму",
            f"Лабораторна робота №3\nВаріант: 29\n"
            f"Максимум фігур у статичному масиві: {N}"
        )


if __name__ == "__main__":
    tk_root = tk.Tk()
    app = PaintApp(tk_root)
    tk_root.mainloop()