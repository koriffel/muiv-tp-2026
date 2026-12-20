"""Данные и статистика варианта 11."""
from pathlib import Path
import pandas as pd

HOME = Path(__file__).resolve().parent
df = pd.read_csv(HOME / "dataset.csv")
df.rename(columns={"Unnamed: 0": "record_id"}, inplace=True)
NUM = ["order_quantity", "sales", "discount", "discount_value"]
CAT = [c for c in df if c not in NUM]


def describe():
    lines = [f"Строк: {len(df)}, столбцов: {len(df.columns)}"]
    for c in df:
        s = df[c]
        lines.append(f"{c}: {s.dtype}, пропусков: {s.isna().sum()}")
    for c in NUM:
        s = df[c]
        lines.append(f"\n{c}: среднее {s.mean():.6f}, "
                     f"медиана {s.median():.6f}, "
                     f"стандартное отклонение {s.std(ddof=1):.6f}")
    for c in CAT:
        lines.append(f"\nЧастоты: {c}")
        counts = df[c].value_counts(dropna=False)
        lines.extend(f"{k}\t{v}" for k, v in counts.items())
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    text = describe()
    (HOME / "report.txt").write_text(text, encoding="utf-8")
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(text, end="")
