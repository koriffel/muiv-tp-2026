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
            if n > 60:
                from matplotlib.collections import PolyCollection
                angles = np.r_[0, counts.to_numpy().cumsum()] * (2*np.pi / len(df))
                angles += np.pi/2
                verts = []
                for i, (a, b) in enumerate(zip(angles, angles[1:])):
                    arc = np.linspace(a, b, max(2, int((b-a)*100)+2))
                    verts.append([(0, 0), *zip(np.cos(arc), np.sin(arc))])
                    if names[i]:
                        t = (a + b)/2
                        ax.text(1.09*np.cos(t), 1.09*np.sin(t), names[i],
                                ha="center", va="center", fontsize=8)
                ax.add_collection(PolyCollection(verts, facecolors=colors))
                ax.set(xlim=(-1.5, 1.5), ylim=(-1.2, 1.2), aspect="equal")
                ax.axis("off")
            else:
                ax.pie(counts, labels=names, colors=colors,
                       autopct="%1.2f%%" if n <= 8 else None, startangle=90)
            ax.set_title(key)
            return "Круговая диаграмма"
        if kind == "bar":
            if n > 60:
                from matplotlib.collections import PolyCollection
                verts = [[(i-.4, 0), (i+.4, 0), (i+.4, v), (i-.4, v)]
                         for i, v in enumerate(counts)]
                ax.add_collection(PolyCollection(verts, facecolors=colors))
                ax.autoscale_view()
                ax.set_ylim(bottom=0)
            else:
                ax.bar(range(n), counts, color=colors)
            ax.set(xlabel=key, ylabel="Число записей", title="Частоты")
            ax.set_xticks(range(0, n, step), labels[::step],
                          rotation=32 if n > 4 else 0, ha="right")
            return "Столбчатая диаграмма"
        if n > 60:
            dense_boxes(ax, x, key, counts, colors)
        else:
            groups = df.groupby(key)[x]
            samples = [groups.get_group(v).to_numpy() for v in counts.index]
            boxes = ax.boxplot(samples, orientation="horizontal",
                               patch_artist=True, manage_ticks=False)
            for b, color in zip(boxes["boxes"], colors):
                b.set_facecolor(color)
        ax.set_yticks(range(1, n + 1, step), labels[::step])
        ax.set(xlabel=x, ylabel=key, title="Распределение по группам")
        return "Коробочная диаграмма"


def dense_boxes(ax, x, key, counts, colors):
    """Те же квартили и правило 1,5 IQR, по одному набору примитивов."""
    from matplotlib.collections import LineCollection, PolyCollection
    groups = df.groupby(key)[x]
    q = groups.quantile([.25, .5, .75]).unstack().reindex(counts.index)
    lo, mid, hi = q.to_numpy().T
    pos = counts.index.get_indexer(df[key])
    values = df[x].to_numpy()
    span = 1.5 * (hi - lo)
    inside = ((values >= (lo - span)[pos]) &
              (values <= (hi + span)[pos]))
    left, right = lo.copy(), hi.copy()
    np.minimum.at(left, pos[inside], values[inside])
    np.maximum.at(right, pos[inside], values[inside])
    y = np.arange(1, len(counts) + 1)
    def points(a, b):
        return np.column_stack((a, b))
    def segment(a, b, c, d):
        return np.stack((points(a, b), points(c, d)), axis=1)
    verts = np.stack([points(lo, y-.3), points(hi, y-.3),
                      points(hi, y+.3), points(lo, y+.3)], axis=1)
    ax.add_collection(PolyCollection(verts, facecolors=colors,
                                     edgecolors="black", linewidths=.25))
    lines = [segment(left, y, lo, y), segment(hi, y, right, y),
             segment(left, y-.15, left, y+.15),
             segment(right, y-.15, right, y+.15)]
    ax.add_collection(LineCollection(np.vstack(lines), colors="black",
                                     linewidths=.35))
    ax.add_collection(LineCollection(segment(mid, y-.3, mid, y+.3),
                                     colors=colors, linewidths=1))
    ax.scatter(values[~inside], pos[~inside]+1, s=3, color="black")
    ax.autoscale_view()
    ax.set_ylim(.5, len(counts)+.5)


if __name__ == "__main__":
    run(Visual)
