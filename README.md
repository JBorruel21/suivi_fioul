# Suivi Fioul pour Home Assistant
[![version](https://img.shields.io/github/v/release/JBorruel21/suivi_fioul?label=version)](https://github.com/JBorruel21/suivi_fioul/releases)
[![Marketplace](https://img.shields.io/badge/Marketplace-Default-41BDF5.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=JBorruel21&repository=suivi_fioul&category=plugin)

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

### Via Home Assistant Marketplace (Recommandé)

Nous recommandons d'installer MeteoalarmCard via le [Home Assistant Marketplace](https://www.home-assistant.io/integrations/marketplace/), disponible dans Home Assistant 2026.11 et versions ultérieures.

Allez dans **Paramètres** → **Marketplace**, cliquez sur **Ajouter grâce à un lien** et ajoutez l'URL `https://github.com/JBorruel21/suivi_fioul`. Recherchez `suivi fioul` et cliquez sur **Installer**. Ensuite, rechargez le navigateur. Vous pouvez utiliser le bouton ci-dessous pour l'ouvrir directement dans votre instance.

[![Ouvrir dans Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=JBorruel21&repository=suivi_fioul&category=plugin)

1. Ouvrez **HACS** dans votre interface Home Assistant.
2. Cliquez sur les trois points en haut à droite et sélectionnez **Dépôts personnalisés** (*Custom repositories*).
3. Ajoutez l'URL `https://github.com/JBorruel21/suivi_fioul` et choisissez la catégorie **Intégration** (*Integration*) [0.1.1].
4. Recherchez **Suivi Fioul** dans HACS et cliquez sur **Télécharger** [0.1.1].
5. Redémarrez Home Assistant [0.1.1].

### Installation manuelle

1. Copiez le dossier `suivi_fioul` dans le répertoire `/config/custom_components/` de votre installation Home Assistant.
2. Redémarrez Home Assistant.
3. Allez dans **Paramètres > Appareils et services > Ajouter une intégration** et recherchez **Suivi Fioul**.
4. Renseignez les paramètres de votre installation (capteur de marche du brûleur, débit en L/h, capacité de la cuve, niveau initial et prix du litre).

## Configuration recommandée (détection du brûleur)

Si le fonctionnement du brûleur est détecté via une pince ampèremétrique ou une prise connectée, il est conseillé d'appliquer un délai à l'allumage (`delay_on`) d'environ **15 secondes** sur le capteur binaire du brûleur afin d'exclure la phase de pré-ventilation/préchauffage avant l'ouverture de l'électrovanne fioul.
