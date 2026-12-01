import abc
import tkinter as tk


class Shape(abc.ABC):
    def __init__(self):
        self.xs1: int = 0
        self.ys1: int = 0
        self.xs2: int = 0
        self.ys2: int = 0

    def set_coords(self, x1: int, y1: int, x2: int, y2: int) -> None:
        self.xs1 = x1
        self.ys1 = y1
        self.xs2 = x2
        self.ys2 = y2

    def clone(self) -> "Shape":
        return type(self)()

    def is_point(self) -> bool:
        return False

    @abc.abstractmethod
    def show(self, c: tk.Canvas, trail: bool = False) -> None:
        pass


class PointShape(Shape):
    def is_point(self) -> bool:
        return True

    def show(self, c: tk.Canvas, trail: bool = False) -> None:
        c.create_oval(
            self.xs1 - 1, self.ys1 - 1, self.xs1 + 1, self.ys1 + 1,
            fill="black", outline="black"
        )


class LineShape(Shape):
    def show(self, c: tk.Canvas, trail: bool = False, color: str = "black") -> None:
        if trail:
            c.create_line(
                self.xs1, self.ys1, self.xs2, self.ys2,
                fill="red", width=1, dash=(5, 3), tags="trail"
            )
        else:
            c.create_line(
                self.xs1, self.ys1, self.xs2, self.ys2,
                fill=color, width=1
            )


class RectShape(Shape):
    def show(self, c: tk.Canvas, trail: bool = False, color: str = "black") -> None:
        a = abs(self.xs2 - self.xs1)
        b = abs(self.ys2 - self.ys1)
        x1, y1 = self.xs1 - a, self.ys1 - b
        x2, y2 = self.xs1 + a, self.ys1 + b
        if trail:
            c.create_rectangle(
                x1, y1, x2, y2,
                outline="red", fill="", width=1, dash=(5, 3), tags="trail"
            )
        else:
            c.create_rectangle(
                x1, y1, x2, y2,
                outline=color, fill="", width=1
            )


class EllipseShape(Shape):
    def show(
        self,
        c: tk.Canvas,
        trail: bool = False,
        fill_color: str = "orange",
        outline_color: str = "black"
    ) -> None:
        if trail:
            c.create_oval(
                self.xs1, self.ys1, self.xs2, self.ys2,
                outline="red", fill="", width=1, dash=(5, 3), tags="trail"
            )
        else:
            c.create_oval(
                self.xs1, self.ys1, self.xs2, self.ys2,
                outline=outline_color, fill=fill_color, width=1
            )


class LineOOShape(LineShape, EllipseShape):
    def show(self, c: tk.Canvas, trail: bool = False) -> None:
        x1, y1, x2, y2 = self.xs1, self.ys1, self.xs2, self.ys2
        LineShape.show(self, c, trail)
        r = 8
        self.set_coords(x1 - r, y1 - r, x1 + r, y1 + r)
        EllipseShape.show(self, c, trail, fill_color="#a8d8ff")
        self.set_coords(x2 - r, y2 - r, x2 + r, y2 + r)
        EllipseShape.show(self, c, trail, fill_color="#a8d8ff")
        self.set_coords(x1, y1, x2, y2)


class CubeShape(RectShape, LineShape):
    def show(self, c: tk.Canvas, trail: bool = False) -> None:
        x1, y1, x2, y2 = self.xs1, self.ys1, self.xs2, self.ys2
        a = abs(x2 - x1)
        b = abs(y2 - y1)
        dx = int(a * 0.5)
        dy = -int(b * 0.5)
        col = "#1f4e79"

        RectShape.show(self, c, trail, color=col)

        self.set_coords(x1 + dx, y1 + dy, x2 + dx, y2 + dy)
        RectShape.show(self, c, trail, color=col)

        corners = [
            (x1 - a, y1 - b),
            (x1 + a, y1 - b),
            (x1 + a, y1 + b),
            (x1 - a, y1 + b),
        ]
        for cx, cy in corners:
            self.set_coords(cx, cy, cx + dx, cy + dy)
            LineShape.show(self, c, trail, color=col)

        self.set_coords(x1, y1, x2, y2)
