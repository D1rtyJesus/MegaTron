import tkinter as tk
from tkinter import ttk


class MyTable:
    def __init__(self, parent: tk.Widget, on_select=None, on_delete=None, on_close=None):
        self.on_select = on_select
        self.on_delete = on_delete
        self.on_close = on_close
        self._updating = False

        self.win = tk.Toplevel(parent)
        self.win.title("Таблиця об'єктів")
        self.win.geometry("600x300")
        self.win.protocol("WM_DELETE_WINDOW", self._handle_close)

        frame = tk.Frame(self.win)
        frame.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)

        cols = ("name", "x1", "y1", "x2", "y2")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="browse")

        headings = [
            ("name", "Name", 180, tk.W),
            ("x1", "x1", 75, tk.CENTER),
            ("y1", "y1", 75, tk.CENTER),
            ("x2", "x2", 75, tk.CENTER),
            ("y2", "y2", 75, tk.CENTER),
        ]
        for cid, title, w, anc in headings:
            self.tree.heading(cid, text=title)
            self.tree.column(cid, width=w, anchor=anc)

        scroll = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        btn_frame = tk.Frame(self.win)
        btn_frame.pack(fill=tk.X, padx=6, pady=(0, 6))

        self.btn_del = tk.Button(btn_frame, text="Видалити", command=self._handle_delete)
        self.btn_del.pack(side=tk.RIGHT)

        self.tree.bind("<<TreeviewSelect>>", self._handle_select)
        self.tree.bind("<Delete>", self._handle_delete)

    def update_rows(self, rows: list[tuple], selected_idx: int = -1):
        if not self.is_open():
            return
        self._updating = True
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)
            for i, row in enumerate(rows):
                self.tree.insert("", tk.END, iid=str(i), values=row)
            if 0 <= selected_idx < len(rows):
                self.tree.selection_set(str(selected_idx))
                self.tree.see(str(selected_idx))
        finally:
            self._updating = False

    def _get_selected_idx(self) -> int:
        sel = self.tree.selection()
        if not sel:
            return -1
        return int(sel[0])

    def _handle_select(self, event=None):
        if self._updating:
            return
        if self.on_select is not None:
            self.on_select(self._get_selected_idx())

    def _handle_delete(self, event=None):
        idx = self._get_selected_idx()
        if idx >= 0 and self.on_delete is not None:
            self.on_delete(idx)

    def _handle_close(self):
        if self.on_close is not None:
            self.on_close()
        self.close()

    def is_open(self) -> bool:
        return self.win is not None and self.win.winfo_exists()

    def close(self):
        if self.win is not None and self.win.winfo_exists():
            self.win.destroy()
        self.win = None
