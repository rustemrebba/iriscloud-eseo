# Données Iris

- Source originale : Fisher, R. A. (1936), *Iris* [jeu de données], UCI Machine Learning Repository. DOI : https://doi.org/10.24432/C56C76 ; fiche : https://archive.ics.uci.edu/dataset/53/iris
- Licence indiquée par UCI : Creative Commons Attribution 4.0 International (CC BY 4.0), https://creativecommons.org/licenses/by/4.0/ ; attribution ci-dessus. La licence concerne les données, pas automatiquement le code du projet.
- Copie utilisée : `sklearn.datasets.load_iris`, scikit-learn 1.8.0, https://scikit-learn.org/1.8/modules/generated/sklearn.datasets.load_iris.html ; cette variante corrige deux points de l'ancien fichier UCI conformément à l'article de Fisher. Le CSV est exporté à partir de cette copie (noms d'espèces en minuscules, ajout des noms de colonnes et des unités, ordre conservé).
- Mode démo : les 150 observations réelles du jeu de données complet (50 par espèce) sont redistribuées avec attribution. Ce ne sont pas des données synthétiques. Aucun compte, téléchargement ou jeton n'est nécessaire pour l'exécution.
- Schéma : `species`, `sepal_length_cm`, `sepal_width_cm`, `petal_length_cm`, `petal_width_cm` ; toutes les mesures sont en cm. Pas de donnée personnelle.
- Régénération facultative depuis la racine, dans un environnement Python séparé : `python -m pip install scikit-learn==1.8.0` puis `python scripts/prepare_data.py`. Ce n'est pas nécessaire pour Docker Compose.
da4b3333ccfb46f3ab3507eada9a57d717b3b3fea2ad59a0142346902371fe48  iris.csv
