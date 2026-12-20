"""Выбор представления по смыслу признаков."""
from tkinter import ttk
import numpy as np
from matplotlib import colormaps
from dataset import df, NUM
from data_scatter import Scatter, run

MAPS = (
    "viridis plasma inferno magma cividis Greys Purples Blues Greens "
    "Oranges Reds YlOrBr YlOrRd OrRd PuRd RdPu BuPu GnBu PuBu "
    "YlGnBu PuBuGn BuGn YlGn binary gist_yarg spring summer autumn winter"
).split()


def mode(x, y):
    if x == y:
        return "hist" if x in NUM else "pie"
    if x not in NUM:
        return "bar"
    return "scatter" if y in NUM else "box"


class Visual(Scatter):
    columns = list(df)

    def tools(self):
        self.palette = ttk.Combobox(self.top, values=MAPS,
                                    state="readonly", width=11)
        self.palette.set("YlOrBr")
        self.palette.pack(side="left", padx=6)
        self.palette.bind("<<ComboboxSelected>>", lambda e: self.refresh())

    def plot(self, ax):
        x, y = self.x, self.y
        cmap = colormaps[self.palette.get()]
        kind = mode(x, y)
        if kind == "scatter":
            return super().plot(ax, cmap(0.78))
        if kind == "hist":
            _, _, patches = ax.hist(df[x], bins=10, edgecolor="white")
            for p, color in zip(patches, cmap(np.linspace(.3, .95, 10))):
                p.set_facecolor(color)
            ax.set(xlabel=x, ylabel="Число записей", title="Распределение")
            return "Гистограмма"
        key = y if kind == "box" else x
        counts = df[key].value_counts()
        n = len(counts)
        colors = cmap(np.linspace(.32, .94, n))
        labels = list(map(str, counts.index))
        step = max(1, (n + 11) // 12)
        if kind == "pie":
            names = [s if i % step == 0 else "" for i, s in enumerate(labels)]
            ax.pie(counts, labels=names, colors=colors,
                   autopct="%1.2f%%" if n <= 8 else None, startangle=90)
            ax.set_title(key)
            return "Круговая диаграмма"
        if kind == "bar":
            ax.bar(range(n), counts, color=colors)
            ax.set(xlabel=key, ylabel="Число записей", title="Частоты")
            ax.set_xticks(range(0, n, step), labels[::step],
                          rotation=32 if n > 4 else 0, ha="right")
            return "Столбчатая диаграмма"
        groups = df.groupby(key)[x]
        samples = [groups.get_group(v).to_numpy() for v in counts.index]
        boxes = ax.boxplot(samples, orientation="horizontal",
                           patch_artist=True, manage_ticks=False)
        for b, color in zip(boxes["boxes"], colors):
            b.set_facecolor(color)
        ax.set_yticks(range(1, n + 1, step), labels[::step])
        ax.set(xlabel=x, ylabel=key, title="Распределение по группам")
        return "Коробочная диаграмма"


if __name__ == "__main__":
    run(Visual)
