"""Рисование поверх текущего растра и одноуровневая отмена."""
import tkinter as tk
from tkinter.colorchooser import askcolor
from PIL import ImageDraw
from data_visual import Visual, run

COLOR = "#155b2a"
WIDTH = 9


class Draw(Visual):
    def tools(self):
        super().tools()
        self.active = False
        self.color = COLOR
        self.toggle = tk.Button(self.top, text="Draw",
                                command=lambda: self.switch(not self.active))
        self.toggle.pack(side="left", padx=6)
        self.width = tk.IntVar(value=WIDTH)
        tk.Scale(self.top, variable=self.width, from_=1, to=32,
                 orient="horizontal", length=120).pack(side="left")
        self.swatch = tk.Button(self.top, bg=COLOR, width=2,
                                command=self.pick)
        self.swatch.pack(side="left", padx=6)

    def __init__(self, root):
        super().__init__(root)
        self.canvas.bind("<Button-1>", self.start)
        self.canvas.bind("<B1-Motion>", self.move)
        root.bind("<ButtonRelease-1>", self.finish)
        root.bind("<Button-3>", lambda e: self.switch(False))
        root.bind("<Control-z>", self.undo)
        root.bind("<Control-Z>", self.undo)

    def pick(self):
        value = askcolor(color=self.color, parent=self.root)[1]
        if value:
            self.color = value
            self.swatch.config(bg=value)

    def switch(self, active):
        self.finish()
        self.active = active
        self.toggle.config(relief="sunken" if active else "raised")
        self.canvas.config(cursor="pencil" if active else "")

    def refresh(self):
        self.down = False
        self.previous = None
        self.switch(False)
        self.root.update_idletasks()
        super().refresh()

    def inside(self, e):
        return 0 <= e.x < self.image.width and 0 <= e.y < self.image.height

    def start(self, e):
        if self.active and self.inside(e):
            self.previous = self.image.copy()
            self.down = True
            self.last = None
            self.move(e)

    def move(self, e):
        if not self.down:
            return
        if not self.inside(e):
            self.last = None
            return
        pen = ImageDraw.Draw(self.image)
        w = self.width.get()
        if self.last is not None:
            pen.line([self.last, (e.x, e.y)], fill=self.color, width=w)
        x, y = e.x - w // 2, e.y - w // 2
        pen.rectangle((x, y, x + w - 1, y + w - 1), fill=self.color)
        self.last = e.x, e.y
        self.show()

    def finish(self, e=None):
        self.down = False

    def undo(self, e=None):
        if not self.down and self.previous is not None:
            self.image, self.previous = self.previous, None
            self.show()


if __name__ == "__main__":
    run(Draw)
