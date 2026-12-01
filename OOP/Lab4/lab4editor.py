import tkinter as tk
from tkinter import messagebox
from lab4shapes import Shape

N = 129


class MyEditor:
    def __init__(self, parent: tk.Widget):
        self.canvas = tk.Canvas(parent, bg="white")
        self.pcshape: list[Shape] = []
        self.prototype: Shape | None = None
        self.cur_shape: Shape | None = None

        self.is_draw = False
        self.x0 = 0
        self.y0 = 0

        self.canvas.bind("<ButtonPress-1>", self.on_lbutton_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_move)
        self.canvas.bind("<ButtonRelease-1>", self.on_lbutton_up)

    def start(self, shape: Shape) -> None:
        self.prototype = shape

    def on_lbutton_down(self, event):
        if self.prototype is None:
            return
        if len(self.pcshape) >= N:
            messagebox.showwarning("Помилка", f"Переповнення статичного масиву ({N} елементів)!")
            return

        self.x0 = event.x
        self.y0 = event.y
        self.cur_shape = self.prototype.clone()
        self.cur_shape.set_coords(self.x0, self.y0, self.x0, self.y0)

        if self.cur_shape.is_point():
            self.pcshape.append(self.cur_shape)
            self.cur_shape.show(self.canvas)
            self.cur_shape = None
            self.is_draw = False
            return

        self.is_draw = True

    def on_mouse_move(self, event):
        if not self.is_draw or self.cur_shape is None:
            return

        self.canvas.delete("trail")
        self.cur_shape.set_coords(self.x0, self.y0, event.x, event.y)
        self.cur_shape.show(self.canvas, trail=True)

    def on_lbutton_up(self, event):
        if not self.is_draw or self.cur_shape is None:
            return

        self.is_draw = False
        self.canvas.delete("trail")

        if len(self.pcshape) < N:
            self.cur_shape.set_coords(self.x0, self.y0, event.x, event.y)
            self.pcshape.append(self.cur_shape)

        self.cur_shape = None
        self.redraw_all()

    def redraw_all(self):
        self.canvas.delete("all")
        for s in self.pcshape:
            s.show(self.canvas)

    def clear(self):
        self.pcshape.clear()
        self.cur_shape = None
        self.is_draw = False
        self.canvas.delete("all")

    def destroy(self):
        self.clear()
        self.prototype = None
        if self.canvas.winfo_exists():
            self.canvas.unbind("<ButtonPress-1>")
            self.canvas.unbind("<B1-Motion>")
            self.canvas.unbind("<ButtonRelease-1>")
            self.canvas.destroy()
