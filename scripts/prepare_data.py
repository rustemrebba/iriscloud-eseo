"""Reproduire le CSV livré à partir de la version corrigée de scikit-learn.
Optionnel : nécessite scikit-learn==1.8.0. Ne nécessite aucun jeton.
"""
import csv
from pathlib import Path
from sklearn.datasets import load_iris


def main():
    iris = load_iris()
    path = Path(__file__).resolve().parents[1] / "data" / "iris.csv"
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["species", "sepal_length_cm", "sepal_width_cm", "petal_length_cm", "petal_width_cm"])
        for row, target in zip(iris.data, iris.target):
            writer.writerow([iris.target_names[target], *(f"{v:.1f}" for v in row)])
    print(f"{len(iris.data)} observations écrites dans {path}")


if __name__ == "__main__":
    main()
