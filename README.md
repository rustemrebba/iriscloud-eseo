# IrisCloud

Rustem REBBA · ESEO · Cloud Computing

IrisCloud permet de comparer les dimensions des fleurs de trois espèces d’iris. L’API lit les 150 observations du [jeu Iris de l’UCI](https://doi.org/10.24432/C56C76) au démarrage. Le [CSV fourni](data/README.md) est sous licence CC BY 4.0.

```text
Utilisateur → API FastAPI (8080) → données Iris
Grafana (3000) → Prometheus (9090) → API /metrics (toutes les 5 s)
```

## Démarrer

Installer Git et Docker avec Compose. Les ports 8080, 9090 et 3000 doivent être libres. Le premier lancement télécharge les images et les dépendances. Aucun jeton ni fichier .env requis pour la démo.

```sh
git clone https://github.com/rustemrebba/iriscloud-eseo.git
cd iriscloud-eseo
docker compose up --build -d
docker compose ps
curl http://127.0.0.1:8080/health
```

Quand l’API est prête, elle indique `{"status":"ok","records":150}`. Les routes sont décrites dans [Swagger](http://127.0.0.1:8080/docs).

## Tester l’API

```sh
curl -i 'http://127.0.0.1:8080/stats?species=setosa'
curl -i 'http://127.0.0.1:8080/flowers?species=inconnue'
```

Le premier appel renvoie 200 et les moyennes des 50 setosa, dont 1,462 cm pour la longueur des pétales. Le second renvoie 422 et les trois espèces acceptées. Voir les [réponses obtenues](docs/api.txt).

## Rejouer la démo

Vérifier que la cible `api` est UP dans [Prometheus](http://127.0.0.1:9090/targets), puis lancer les appels pendant 65 secondes.

```sh
docker compose exec -T api python scripts/traffic.py
docker compose exec -T api python scripts/check_stack.py
```

Ouvrir [Grafana](http://127.0.0.1:3000/d/iriscloud/iriscloud?from=now-5m&to=now). La source Prometheus et le tableau de bord sont configurés au démarrage. Voir les [mesures et leur interprétation](docs/interpretation.md).

Pour arrêter les trois services, lancer `docker compose down`.
