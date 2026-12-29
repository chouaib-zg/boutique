# Mini-projet : boutique en ligne en 3 microservices

## Lancement
    docker compose up --build        # ou : docker-compose up --build
    python test.py                   # dans un 2e terminal
    docker compose down              # ajouter -v pour effacer les données

## Architecture
    Client --> users   (5001)
    Client --> orders  (5002) --HTTP--> users
                              --HTTP--> payment (5003)

| Service | Routes | Rôle |
|---|---|---|
| users | POST /users, GET /users, GET /users/{id} | comptes |
| orders | POST /orders, GET /orders, GET /orders/{id}, POST /orders/{id}/pay | commandes |
| payment | POST /payments | paiement simulé (refus > 100 000 DA) |

## Choix de conception
- Communication REST/HTTP avec JSON, synchrone.
- Une base SQLite par service : pas de mémoire ni de base partagée.
- Résolution de noms : Docker Compose fournit un DNS interne (http://users:5000).
- Pannes : délai maximal de 3 s, réponse 503, la commande reste PENDING.
- Idempotence : un seul paiement par commande (clé primaire), donc réessayer est sûr.
- Concurrence : la contrainte est appliquée par la base du service paiement. Ce n'est pas un algorithme d'exclusion mutuelle répartie (Lamport, Ricart-Agrawala).

## Démonstration de panne
    docker compose stop payment      # payer une commande -> 503
    docker compose start payment     # réessayer -> PAID

## Limites
Pas d'authentification, pas d'API gateway, ports exposés pour les tests, pas de gestion de stock.
