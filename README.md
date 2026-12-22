# VoltCare

**Supervision et maintenance d’un réseau de bornes de recharge électrique avec Salesforce**

VoltCare vise à réduire le délai entre la détection d’une panne et sa prise en charge. L’objectif est de transmettre les incidents à Salesforce, d’affecter chaque intervention au technicien du secteur et de suivre la remise en service de la borne.

> **État du projet — Initialisation.** Le simulateur Python produit un incident local. Le projet Salesforce DX inclut un script de vérification de connexion. Les deux parties fonctionnent encore séparément.

## Du signalement à la réparation

Scénario cible pour la première démonstration :

1. La borne simulée **B001** signale un défaut de connecteur.
2. La passerelle vérifie le message et le transmet à Salesforce.
3. Apex identifie la borne et vérifie que le message n’a pas déjà été traité. Le passage à l’état **Hors service** déclenche un Flow qui ouvre un ticket de maintenance (`Case`).
4. Le technicien du secteur reçoit une alerte Telegram. Il retrouve le ticket dans **Mes interventions**, passe son état de **Nouveau** à **En cours**, puis consigne la réparation.
5. Une fois le ticket **Clôturé**, la borne redevient disponible si aucune autre intervention corrective ne reste ouverte. Le responsable suit ces changements dans son tableau de bord.

## Architecture cible

```mermaid
flowchart TD
    A[Bornes simulées en Python] -->|MQTT| B[Mosquitto]
    B --> C[Passerelle Python]
    C -->|REST et OAuth 2.0| D[Salesforce Platform Events]
    D --> E[Apex et données des bornes]
    E -->|Mesures| F[Service de prédiction FastAPI]
    F -->|Score de risque| G[Salesforce Flow]
    E -->|Panne détectée| G
    G --> H[Ticket de maintenance]
    H --> I[Vue du technicien]
    I -->|Mise à jour du statut| H
    H --> J[Queueable Apex et Telegram]
    H --> K[Tableau de bord du responsable]
```

La maintenance **corrective** répond à une panne constatée. La maintenance **préventive** devra ouvrir une intervention si le score de risque dépasse 70, avant qu’une panne ne soit signalée.

## Démarrage local

Depuis la racine du dépôt, avec Python 3 et sans dépendance externe :

```bash
python3 iot/simulator.py
```

Sous Windows, utiliser `py iot/simulator.py`. Chaque exécution affiche un seul événement JSON. Exemple abrégé :

```json
{
  "borne_id": "B001",
  "event_type": "FAULT",
  "status": "Hors service",
  "error_code": "SIMULATED_CONNECTOR_ERROR"
}
```

Le script génère aussi un identifiant unique et un horodatage UTC. Il ne publie encore aucun message MQTT et ne crée aucun ticket.

## Vérifier la connexion Salesforce

Prérequis : Salesforce CLI (`sf`) et une [organisation Salesforce Developer Edition](https://www.salesforce.com/products/free-trial/developer/).

```bash
cd salesforce
sf org login web --alias VoltCareDev
sf org open --target-org VoltCareDev
sf apex run --file scripts/apex/check.apex --target-org VoltCareDev
```

La dernière commande doit afficher `VoltCare : connexion Apex OK` dans les logs. Elle ne crée aucune donnée métier.

## Organisation du dépôt

| Dossier | Rôle | État |
| --- | --- | --- |
| [iot/](iot/simulator.py) | Génération des événements de borne | Simulation locale |
| [salesforce/](salesforce/) | Projet DX, objets, Apex, Flows et interfaces LWC | Structure et script de contrôle |
| `gateway/` | Validation et transmission des événements MQTT vers Salesforce | À développer |
| `ai-service/` | Calcul du risque de panne à partir des mesures | À développer |

Git ne conserve pas les dossiers vides. Ils apparaîtront sur GitHub dès leur premier fichier suivi.

## Feuille de route

- [x] Initialiser le projet Salesforce DX et le simulateur local.
- [ ] Créer les objets Station et Borne, relier les tickets aux bornes et tester le Flow avec une panne saisie manuellement.
- [ ] Connecter Mosquitto, la passerelle et Salesforce. Vérifier qu’un même message envoyé deux fois ne crée qu’un ticket.
- [ ] Ajouter la vue technicien, les alertes Telegram et le tableau de bord réseau.
- [ ] Simuler les sessions de recharge et intégrer le protocole OCPP.
- [ ] Développer le service de prédiction et évaluer ses résultats sur des données simulées.
- [ ] Ajouter le portail client Experience Cloud avec carte des bornes et historique des recharges.
- [ ] Vérifier les droits par rôle, tester les API et mesurer la couverture des tests Apex.

## Configuration et sécurité

Conserver les identifiants et jetons hors du dépôt. Avant chaque publication, vérifier les fichiers indexés avec `git diff --cached --name-only` et exclure notamment `.env`, `.sf/` et `.sfdx/`.
