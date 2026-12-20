"""Базовое окно с двумя группами переключателей."""
import numpy as np
import tkinter as tk
from datetime import datetime
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from PIL import Image, ImageTk
from dataset import HOME, NUM, df

MARKER = "H"  # вариант 8, шестиугольник с горизонтальным верхом


class Scatter:
    columns = NUM

    def __init__(self, root):
        self.root = root
        root.title("Анализ заказов  •  Вариант 11")
        root.configure(bg="#e9eff3")
        self.x, self.y = NUM[:2]
        self.top = tk.Frame(root, bg="#15384a", pady=6)
        self.top.pack(fill="x")
        tk.Label(self.top, text="  ORDERS   /   11  ", fg="white",
                 bg="#15384a", font=("Arial", 11, "bold")).pack(side="left")
        self.tools()
        self.save_button = tk.Button(self.top, text="Save PNG",
                                     command=self.save)
        self.save_button.pack(side="right", padx=8)
        self.status = tk.StringVar(value="Select X below and Y on the left")
        tk.Label(root, textvariable=self.status, anchor="w", padx=8,
                 bg="#e9eff3").pack(side="bottom", fill="x")
        self.buttons = {}
        for axis, side in [("x", "bottom"), ("y", "left")]:
            box = tk.Frame(root, bg="#e9eff3")
            box.pack(side=side, padx=4, pady=4)
            for i, c in enumerate(self.columns):
                b = tk.Button(box, text=c, font=("Arial", 10),
                              command=lambda a=axis, k=c: self.choose(a, k))
                row, col = divmod(i, 5) if axis == "x" else (i, 0)
                b.grid(row=row, column=col, sticky="ew", padx=1, pady=2)
                self.buttons[axis, c] = b
        self.canvas = tk.Canvas(root, width=740, height=430,
                                highlightthickness=0, bg="white")
        self.canvas.pack(padx=6, pady=6)
        self.item = self.canvas.create_image(0, 0, anchor="nw")
        self.refresh()

    def tools(self):
        pass

    def choose(self, axis, name):
        setattr(self, axis, name)
        self.refresh()

    def plot(self, ax, color="#146e88"):
        ax.scatter(df[self.x], df[self.y], marker=MARKER,
                   s=23, alpha=0.56, color=color, linewidths=0)
        ax.set(xlabel=self.x, ylabel=self.y, title="Пары наблюдений")
        ax.grid(alpha=0.18)
        return "Точечная диаграмма"

    def refresh(self):
        for (axis, c), b in self.buttons.items():
            active = getattr(self, axis) == c
            b.config(relief="sunken" if active else "raised",
                     bg="#adddd9" if active else "#f5f7fa")
        fig = Figure(figsize=(7.4, 4.3), dpi=100, layout="constrained")
        engine = FigureCanvasAgg(fig)
        self.kind = self.plot(fig.subplots())
        engine.draw()
        self.image = Image.fromarray(np.asarray(
            engine.buffer_rgba())).convert("RGB")
        self.show()
        self.status.set(f"X: {self.x}    Y: {self.y}")

    def show(self):
        self.photo = ImageTk.PhotoImage(self.image)
        self.canvas.itemconfigure(self.item, image=self.photo)

    def save(self):
        path = HOME / datetime.now().strftime("graph%H_%M_%S.png")
        self.image.save(path)
        self.status.set(f"Saved: {path.name}")
        return path


def run(cls):
    root = tk.Tk()
    cls(root)
    root.mainloop()


if __name__ == "__main__":
    run(Scatter)
