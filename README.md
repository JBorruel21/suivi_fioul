# Suivi Fioul pour Home Assistant

Intégration personnalisée pour **Home Assistant** permettant de suivre précisément la consommation de fioul d'une chaudière, le niveau restant dans la cuve, le coût associé et l'autonomie estimée avant la prochaine commande.

## Fonctionnalités

* **Suivi de la consommation** : calcul des litres consommés (total, journalier, hebdomadaire sur 7 jours glissants) à partir du temps de fonctionnement du brûleur et du débit réglé (L/h).
* **Gestion de la cuve** : suivi du volume restant en litres et en pourcentage par rapport à la capacité totale de la cuve.
* **Gestion des livraisons** :
  * Champ de saisie du volume livré et bouton d'ajout à la cuve (idéal pour les compléments partiels).
  * Bouton de remise à 100 % (« Cuve pleine »).
* **Suivi financier** : calcul du coût journalier et cumulé selon le prix du litre renseigné.
* **Estimation d'autonomie** : calcul dynamique du nombre de jours restants et de la date conseillée pour recommander avant d'atteindre la réserve de sécurité (25 %).

## Exemple de suivi

![alt text](exemple.png)

## Installation

1. Copiez le dossier `suivi_fioul` dans le répertoire `/config/custom_components/` de votre installation Home Assistant.
2. Redémarrez Home Assistant.
3. Allez dans **Paramètres > Appareils et services > Ajouter une intégration** et recherchez **Suivi Fioul**.
4. Renseignez les paramètres de votre installation (capteur de marche du brûleur, débit en L/h, capacité de la cuve, niveau initial et prix du litre).

## Configuration recommandée (détection du brûleur)

Si le fonctionnement du brûleur est détecté via une pince ampèremétrique ou une prise connectée, il est conseillé d'appliquer un délai à l'allumage (`delay_on`) d'environ **15 secondes** sur le capteur binaire du brûleur afin d'exclure la phase de pré-ventilation/préchauffage avant l'ouverture de l'électrovanne fioul.
