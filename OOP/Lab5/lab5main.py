import tkinter as tk
from tkinter import filedialog, messagebox
from lab5shapes import (
    Shape,
    PointShape,
    LineShape,
    RectShape,
    EllipseShape,
    LineOOShape,
    CubeShape,
)
from lab5toolbar import Toolbar
from lab5editor import MyEditor, N
from my_table import MyTable


class PaintApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.geometry("1440x1080")
        self.shapes: dict[str, type[Shape]] = {
            "Крапка": PointShape,
            "Лінія": LineShape,
            "Прямокутник": RectShape,
            "Еліпс": EllipseShape,
            "Лінія з кружечками": LineOOShape,
            "Каркас куба": CubeShape,
        }
        self.tool = tk.StringVar(value="Крапка")
        self.table_win: MyTable | None = None

        self._create_menu()
        self.tb = Toolbar(self.root, list(self.shapes.keys()), self.on_tool_select)
        self.tb.pack(side=tk.TOP, fill=tk.X)

        self.editor = MyEditor.get_instance(self.root)
        self.editor.on_change_cb = self.refresh_table
        self.editor.canvas.pack(fill=tk.BOTH, expand=True)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.sync_ui()

    def _create_menu(self):
        menubar = tk.Menu(self.root)

        m_file = tk.Menu(menubar, tearoff=0)
        m_file.add_command(label="Очистити", command=self.on_clear)
        m_file.add_separator()
        m_file.add_command(label="Зберегти у CSV...", command=self.on_save_csv)
        m_file.add_command(label="Завантажити з CSV...", command=self.on_load_csv)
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

        menubar.add_command(label="Таблиця", command=self.toggle_table)

        m_help = tk.Menu(menubar, tearoff=0)
        m_help.add_command(label="Про програму", command=self.dialog_info)
        menubar.add_cascade(label="Довідка", menu=m_help)

        self.root.config(menu=menubar)

    def on_tool_select(self, name: str):
        self.tool.set(name)
        self.sync_ui()

    def sync_ui(self):
        cur = self.tool.get()
        self.editor.start(self.shapes[cur]())
        self.root.title(f"OOP_lab5 - [{cur}]")
        self.tb.set_active(cur)

    def on_clear(self):
        self.editor.clear()

    def on_save_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if path:
            self.editor.save_csv(path)

    def on_load_csv(self):
        path = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if path:
            self.editor.load_csv(path, self.shapes)

    def toggle_table(self):
        if self.table_win is not None and self.table_win.is_open():
            self.table_win.close()
            self.table_win = None
            self.editor.select_shape(-1)
        else:
            self.table_win = MyTable(
                self.root,
                on_select=self.on_table_select,
                on_delete=self.on_table_delete,
                on_close=self.on_table_close,
            )
            self.refresh_table()

    def on_table_select(self, idx: int):
        self.editor.select_shape(idx)

    def on_table_delete(self, idx: int):
        self.editor.remove_shape(idx)

    def on_table_close(self):
        self.table_win = None
        self.editor.select_shape(-1)

    def refresh_table(self):
        if self.table_win is not None and self.table_win.is_open():
            self.table_win.update_rows(
                self.editor.get_table_rows(),
                self.editor.selected_idx
            )

    def dialog_info(self):
        messagebox.showinfo(
            "Про програму",
            f"Лабораторна робота №5\nВаріант: 28(Default Singleton)\n"
            f"Max фігур у статичному масиві: {N}"
        )

    def on_close(self):
        if self.table_win is not None and self.table_win.is_open():
            self.table_win.close()
        self.table_win = None
        self.root.destroy()


if __name__ == "__main__":
    tk_root = tk.Tk()
    app = PaintApp(tk_root)
    tk_root.mainloop()
