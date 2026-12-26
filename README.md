# Suivi Fioul pour Home Assistant
[![version](https://img.shields.io/github/v/release/JBorruel21/suivi_fioul?label=version)](https://github.com/JBorruel21/suivi_fioul/releases)
[![Marketplace](https://img.shields.io/badge/Marketplace-Default-41BDF5.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=JBorruel21&repository=suivi_fioul&category=plugin)


Intégration personnalisée pour **Home Assistant** permettant de suivre précisément l'activité du brûleur d'une chaudière fioul, la consommation de carburant, le niveau restant dans la cuve et le coût associé directement à partir d'une pince ampéremétrique.

---

## Fonctionnalités

* **Détection native du brûleur** : création automatique d'un capteur binaire **Brûleur en marche** (`running`) piloté directement par la puissance électrique (en Watts) mesurée par votre pince ampéremétrique, sans avoir besoin de créer d'entrée Template externe.
* **Suivi de la consommation** : calcul des litres consommés (cumul total et journalier avec remise à zéro à minuit) à partir du temps de fonctionnement réel du brûleur et du débit du gicleur (L/h).
* **Gestion de la cuve** : suivi du volume restant en litres et en pourcentage par rapport à la capacité maximale de la cuve.
* **Gestion des livraisons** :
  * Champ de saisie du volume livré et bouton de validation pour ajouter un complément partiel.
  * Bouton de remise à 100 % (« Déclarer cuve pleine »).
* **Suivi financier** : calcul du coût journalier et cumulé selon le prix du litre renseigné directement dans l'interface.
* **Configuration modifiable à chaud** : ajustement du capteur de puissance, du seuil de déclenchement (W), du débit du gicleur ou de la capacité de la cuve à tout moment via le bouton **Configurer** de l'intégration.

---

## Comment ça fonctionne ?

Plutôt que de se connecter directement à l'électronique de la chaudière, l'intégration observe sa consommation électrique :
1. Une pince ampéremétrique mesure en temps réel la puissance (en Watts) qui passe dans le fil de phase alimentant le brûleur.
2. L'intégration compare cette puissance au seuil configuré (par défaut `100 W`). Dès que la puissance dépasse ce seuil, le capteur binaire natif **Brûleur en marche** passe à l'état actif (`En cours d'exécution`). Dès qu'elle retombe sous ce seuil, il repasse à `Arrêté`.
3. À chaque cycle de chauffe, l'intégration enregistre la durée exacte de fonctionnement, déduit les litres consommés du niveau de la cuve et met à jour les compteurs financiers.

---

## Prérequis

Avant de configurer l'intégration, assurez-vous d'avoir :
* Une pince ampéremétrique (ex. Shelly EM, module Zigbee, etc.) installée autour du fil de phase alimentant uniquement le brûleur.
* Une entité de puissance (`device_class: power`) remontant une valeur en **Watts (W)** dans Home Assistant.
* L'intégration installée dans Home Assistant et ce dernier redémarré.

---

## Installation

### Via Home Assistant Marketplace (Recommandé)

Nous recommandons d'installer **Suivi Fioul** via le [Home Assistant Marketplace](https://home-assistant.io), disponible dans Home Assistant 2026.11 et versions ultérieures.

Allez dans **Paramètres** → **Marketplace**, cliquez sur **Ajouter grâce à un lien** et ajoutez l'URL `https://github.com`. Recherchez `suivi fioul`, cliquez sur **Installer**, puis rechargez votre navigateur.

[![Ouvrir dans Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=JBorruel21&repository=suivi_fioul&category=plugin)

### Via HACS

1. Ouvrez **HACS** dans votre interface Home Assistant.
2. Cliquez sur les trois points en haut à droite et sélectionnez **Dépôts personnalisés** (*Custom repositories*).
3. Ajoutez l'URL `https://github.com` et choisissez la catégorie **Intégration** (*Integration*).
4. Recherchez **Suivi Fioul** dans HACS et cliquez sur **Télécharger**.
5. Redémarrez Home Assistant.

### Installation manuelle

1. Copiez le dossier `suivi_fioul` dans le répertoire `/config/custom_components/` de votre installation Home Assistant.
2. Redémarrez Home Assistant.

---

## Configuration

1. Allez dans **Paramètres > Appareils et services > Ajouter une intégration** et recherchez **Suivi Fioul**.
2. Renseignez les paramètres de votre installation :
   * **Capteur de puissance du brûleur (W)** : sélectionnez l'entité en Watts de votre pince ampéremétrique.
   * **Seuil de détection marche brûleur (W)** : puissance minimale à partir de laquelle le brûleur est considéré comme allumé (par défaut `100 W`).
   * **Débit du gicleur (L/h)** : consommation horaire de votre brûleur selon le calibre du gicleur.
   * **Capacité maximale de la cuve (L)** : contenance totale de votre cuve.
   * **Niveau actuel de la cuve (L)** : volume estimé présent dans la cuve lors de la mise en service.
3. Validez pour créer l'appareil **Cuve Fioul** et toutes ses entités.

> **Astuce réglage du seuil :** Même à l'arrêt, l'électronique de la chaudière ou le circulateur peuvent consommer quelques dizaines de Watts. Réglez le seuil légèrement au-dessus de la consommation de veille de votre chaudière (généralement entre `50 W` et `100 W`, le brûleur en fonctionnement consommant souvent entre `120 W` et `250 W`). Vous pouvez ajuster cette valeur à tout moment en cliquant sur **Configurer** sur la carte de l'intégration.

---

## Mise à jour depuis la version 1.x (sans perte de données)

La version **2.0.0** intègre directement la gestion du capteur binaire du brûleur et supprime le besoin d'un capteur Template externe :
1. Mettez à jour l'intégration via **HACS** ou le **Marketplace**, puis **redémarrez Home Assistant** *(ne supprimez pas l'intégration existante afin de conserver vos compteurs et historiques)*.
2. Rendez-vous dans **Paramètres > Appareils et services > Suivi Fioul** et cliquez sur **Configurer**.
3. Sélectionnez votre **capteur de puissance (W)** et renseignez votre **seuil de détection (W)**, puis validez.
4. Vous pouvez ensuite supprimer l'ancien capteur binaire Template créé séparément.

---

## Entités créées

Une fois configuré, l'appareil **Cuve Fioul** met automatiquement à votre disposition les entités suivantes :

* **Capteur binaire (`binary_sensor`)** :
  * **Brûleur en marche** : indique en temps réel si le brûleur est en cours d'exécution (`En cours d'exécution` / `Arrêté`).
* **Capteurs (`sensor`)** :
  * **Consommation totale** (L) — compatible avec le tableau de bord Énergie
  * **Consommation quotidienne** (L)
  * **Niveau de la cuve** (L)
  * **Remplissage cuve** (%)
  * **Temps de fonctionnement brûleur** (h)
  * **Temps de fonctionnement quotidien** (h)
  * **Coût total** (€)
  * **Coût quotidien** (€)
* **Paramètres et actions (`number` et `button`)** :
  * **Quantité à ajouter** (L) et bouton **Valider le remplissage**
  * **Prix du litre** (€/L)
  * Bouton **Déclarer cuve pleine**

---

## Exemple de suivi

<p style="text-align: center"><img src="exemple.png" width="50%" height="50%"></p>

---

## Dépannage rapide

* **Le capteur « Brûleur en marche » reste toujours sur « Arrêté »** :
  * Vérifiez que votre pince ampéremétrique est bien placée autour d'un seul conducteur (la phase) et non autour du câble complet (phase + neutre), sinon la mesure restera à `0 W`.
  * Vérifiez que le seuil configuré en Watts n'est pas supérieur à la puissance réelle du brûleur en marche.
* **Le capteur s'active alors que le brûleur est éteint** :
  * Augmentez légèrement le **Seuil de détection marche brûleur (W)** dans les options de l'intégration (**Configurer**) pour couvrir la consommation du circulateur ou de la veille électronique.
