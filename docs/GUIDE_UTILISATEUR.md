# SAHEL-ENERGY AI — Guide utilisateur

**Prévoir la production solaire de demain en 3 clics**

Version 1.0 — Novembre 2026

## 1. Accéder à l’application

Ouvre le lien permanent : https://sahel-energy-ai.onrender.com

Sur téléphone, avec Safari ou Chrome : menu **Partager → Sur l’écran d’accueil** pour installer l’icône. L’application fonctionne alors comme une application native.

L’application est aussi incluse dans **Mali IA Suite** (onglet Énergie), téléchargeable ici : https://github.com/mamadoukolykeita-arch/mali-ia-apps/releases/latest

## 2. Prévoir la production

1. Choisis la **ville** du site (10 villes maliennes disponibles).
2. Indique la **puissance installée** en kWc (ex. 20 pour 20 panneaux de 1 kWc).
3. Choisis le **type de panneaux**.
4. Règle l’**inclinaison** (25° est un bon réglage au Mali), l’**orientation** (0° = plein sud) et les **pertes système** (8 % par défaut).
5. Clique sur **Prévoir la production de demain**.

Résultats affichés :

| Information | Ce que cela signifie |
|---|---|
| Énergie totale (kWh) | Ce que l’installation devrait produire sur la journée |
| Pic de production | La puissance maximale attendue et l’heure correspondante |
| Courbe horaire | Prévision, modèle physique et température heure par heure |
| Périodes à risque | Plages où nuages ou chaleur font baisser la production |
| Influence du climat | Effet mesuré de la température et de l’irradiance |

## 3. Comparer avec la réalité

1. Ouvre l’onglet **Comparaison**.
2. Saisis les valeurs réelles mesurées (kW) séparées par des virgules.
3. Clique sur **Comparer**.

L’application calcule **MAE**, **RMSE** et **MAPE**, et affiche un graphique prévu / réel. Le bouton **Générer un exemple** permet de voir le fonctionnement immédiatement.

## 4. Bien interpréter les résultats

- La prévision porte sur **la journée de demain**, heure locale de Bamako.
- Les valeurs sont des **estimations** : le temps réel peut varier, notamment en saison des pluies.
- Le modèle combine **60 % de physique** et **40 % d’apprentissage automatique**.
- Les indicateurs de qualité du modèle sont calculés sur des **simulations**, pas encore sur des compteurs réels.
- Si « Simulation locale » s’affiche, Open-Meteo est momentanément indisponible : les chiffres restent indicatifs.

## 5. Conseils pratiques

- Pour une installation au sol au Mali : inclinaison 20–30°, orientation sud, pertes 8–12 %.
- Sur toiture très chaude, privilégier des panneaux monocristallins (moins sensibles à la chaleur).
- Nettoyer les panneaux réduit les pertes : ajuste le paramètre « pertes système » en conséquence.
- Pour planifier des batteries, regarde surtout les **périodes à risque** et l’énergie totale.

## 6. Assistance

- Code source et signalements : https://github.com/mamadoukolykeita-arch/sahel-energy-ai
- Cahier des charges : fichier `CAHIER_DES_CHARGES_SAHEL-ENERGY_AI.pdf`
- Tests locaux : `cd backend && venv/bin/python -m unittest discover -s tests -v`
