# Résultats de la démo

[Prometheus indique UP](monitoring.json) pour la cible `api`. Le trafic atteint 2 requêtes par seconde. Sur 130 appels, 104 ont réussi et 26 ont renvoyé 422. Le script demande une espèce inconnue une fois sur cinq, ce qui explique le pic de 0,4 erreur par seconde.

Les courbes redescendent progressivement après le test car les débits sont calculés sur une minute. Au moment du relevé, le p95 est estimé à 12 ms. Cela signifie qu’environ 95 % des requêtes ont été traitées en 12 ms ou moins.

![Trafic, erreurs et latence après les appels](grafana.png)
