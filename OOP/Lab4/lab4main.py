import tkinter as tk
from tkinter import messagebox
from lab4shapes import (
    Shape,
    PointShape,
    LineShape,
    RectShape,
    EllipseShape,
    LineOOShape,
    CubeShape,
)
from lab4toolbar import Toolbar
from lab4editor import MyEditor, N


class PaintApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.geometry("1080x1080")
        self.shapes: dict[str, type[Shape]] = {
            "Крапка": PointShape,
            "Лінія": LineShape,
            "Прямокутник": RectShape,
            "Еліпс": EllipseShape,
            "Лінія з кружечками": LineOOShape,
            "Каркас куба": CubeShape,
        }
        self.tool = tk.StringVar(value="Крапка")
        self.editor: MyEditor | None = None

        self._create_menu()
        self.tb = Toolbar(self.root, list(self.shapes.keys()), self.on_tool_select)
        self.tb.pack(side=tk.TOP, fill=tk.X)

        self._create_editor()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.sync_ui()

    def _create_editor(self):
        self.editor = MyEditor(self.root)
        self.editor.canvas.pack(fill=tk.BOTH, expand=True)

    def _destroy_editor(self):
        if self.editor is not None:
            self.editor.destroy()
            self.editor = None

    def _create_menu(self):
        menubar = tk.Menu(self.root)

        m_file = tk.Menu(menubar, tearoff=0)
        m_file.add_command(label="Очистити", command=self.on_clear)
        m_file.add_separator()
        m_file.add_command(label="Вихід", command=self.on_close)
        menubar.add_cascade(label="Файл", menu=m_file)

        m_obj = tk.Menu(menubar, tearoff=0)
        for item in self.shapes:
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
        if self.editor is not None:
            self.editor.start(self.shapes[cur]())
        self.root.title(f"OOP_lab4 - [{cur}]")
        self.tb.set_active(cur)

    def on_clear(self):
        if self.editor is not None:
            self.editor.clear()

    def dialog_info(self):
        messagebox.showinfo(
            "Про програму",
            f"Лабораторна робота №4\nВаріант: 28 (динамічний MyEditor)\n"
            f"Максимум фігур у статичному масиві: {N}"
        )

    def on_close(self):
        self._destroy_editor()
        self.root.destroy()


if __name__ == "__main__":
    tk_root = tk.Tk()
    app = PaintApp(tk_root)
    tk_root.mainloop()
