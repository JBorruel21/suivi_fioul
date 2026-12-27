# Suivi Fioul pour Home Assistant
[![version](https://img.shields.io/github/v/release/JBorruel21/suivi_fioul?label=version)](https://github.com/JBorruel21/suivi_fioul/releases)
[![Marketplace](https://img.shields.io/badge/Marketplace-Default-41BDF5.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=JBorruel21&repository=suivi_fioul&category=plugin)

Intégration personnalisée pour **Home Assistant** permettant de suivre précisément l'activité du brûleur d'une chaudière fioul, la consommation réelle de carburant, le niveau restant dans la cuve et les anomalies de démarrage directement à partir d'une pince ampéremétrique.

---

## Fonctionnalités

* **Détection native du brûleur** : création automatique d'un capteur binaire **Brûleur en marche** (`running`) piloté directement par la puissance électrique (en Watts) mesurée par votre pince ampéremétrique, sans entrée Template externe.
* **Calcul haute précision de la combustion** : soustraction configurable des phases de **pré-ventilation / pré-chauffage** et de **post-ventilation** pour ne comptabiliser que le temps réel d'ouverture de l'électrovanne fioul.
* **Alerte native de mise en sécurité** : création d'un capteur binaire **Anomalie brûleur** (`problem`) qui déclenche une alerte si un cycle s'interrompt prématurément (échec d'allumage), en tenant compte de l'intervalle d'échantillonnage de la sonde.
* **Suivi de la consommation** : calcul des litres consommés (cumul total et journalier avec remise à zéro à minuit) à partir du temps effectif de flamme et du débit du gicleur (L/h).
* **Gestion de la cuve et des livraisons** :
  * Suivi du volume restant en litres et en pourcentage par rapport à la capacité maximale de la cuve.
  * Saisie du niveau initial à l'installation et ajustement manuel possible à tout moment depuis les options de l'intégration.
  * Saisie d'un complément partiel ou remise à 100 % (« Déclarer cuve pleine »).
* **Configuration modifiable à chaud** : tous les paramètres (pince, seuil en Watts, durées de cycle, débit gicleur, capacité et niveau actuel de la cuve) sont modifiables à tout moment via le bouton **Configurer**.


---

## Comment ça fonctionne ?

Plutôt que de se connecter directement à l'électronique de la chaudière, l'intégration analyse sa consommation électrique :
1. Une pince ampéremétrique mesure en temps réel la puissance (en Watts) qui passe dans le fil de phase alimentant le brûleur.
2. Dès que la puissance dépasse le seuil configuré (par défaut `50 W`), le capteur **Brûleur en marche** passe à l'état `En cours`.
3. L'intégration attend la fin de la **pré-ventilation / pré-chauffage** (par défaut `15 s`) avant de démarrer le décompte du fioul consommé, et déduit l'éventuelle **post-ventilation** à l'arrêt.
4. Si la durée totale du cycle est inférieure au seuil de sécurité configuré (par défaut `45 s`, majoré de l'intervalle de rafraîchissement de la sonde), le capteur **Anomalie brûleur** passe à `Problème`.

---

## Prérequis

Avant de configurer l'intégration, assurez-vous d'avoir :
* Une pince ampéremétrique (ex. Shelly EM, module Zigbee, etc.) installée autour du fil de phase alimentant uniquement le brûleur.
* Une entité de puissance (`device_class: power`) remontant une valeur en **Watts (W)** dans Home Assistant.
* L'intégration installée dans Home Assistant et ce dernier redémarré.

---

## Installation

### Via Home Assistant Marketplace (Recommandé)

Allez dans **Paramètres** → **Marketplace**, cliquez sur **Ajouter grâce à un lien** et ajoutez l'URL `https://github.com`. Recherchez `suivi fioul`, cliquez sur **Installer**, puis rechargez votre navigateur.

[![Ouvrir dans Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=JBorruel21&repository=suivi_fioul&category=plugin)

### Via HACS

1. Ouvrez **HACS** dans votre interface Home Assistant.
2. Cliquez sur les trois points en haut à droite et sélectionnez **Dépôts personnalisés** (*Custom repositories*).
3. Ajoutez l'URL `https://github.com/JBorruel21/suivi_fioul` et choisissez la catégorie **Intégration** (*Integration*).
4. Recherchez **Suivi Fioul** dans HACS et cliquez sur **Télécharger**.
5. Redémarrez Home Assistant.

### Installation manuelle

1. Copiez le dossier `suivi_fioul` dans le répertoire `/config/custom_components/` de votre installation Home Assistant.
2. Redémarrez Home Assistant.

---

## Configuration

1. Allez dans **Paramètres > Appareils et services > Ajouter une intégration** et recherchez **Suivi Fioul**.
2. Renseignez les paramètres de votre installation :
   * **Capteur de puissance du brûleur (W)** : entité en Watts de votre pince ampéremétrique.
   * **Seuil de détection marche brûleur (W)** : puissance minimale indiquant l'activité du brûleur (par défaut `50 W`).
   * **Intervalle d'actualisation de la sonde (s)** : fréquence d'envoi des mesures de votre capteur MQTT/Zigbee (par défaut `10 s`).
   * **Durée pré-ventilation / pré-chauffage (s)** : durée avant l'ouverture de l'électrovanne fioul, exclue du calcul de consommation (par défaut `15 s`).
   * **Durée post-ventilation fin de cycle (s)** : durée éventuelle de ventilation après coupure de la flamme (par défaut `0 s`).
   * **Durée minimale avant alerte mise en sécurité (s)** : durée minimale d'un cycle normal ; en dessous de ce seuil (ajusté de l'intervalle sonde), une anomalie est signalée (par défaut `45 s`).
   * **Débit du gicleur (L/h)** : consommation horaire de votre brûleur selon le calibre du gicleur.
   * **Capacité maximale de la cuve (L)** : contenance totale physique de votre cuve.
   * **Niveau actuel de la cuve (L)** : volume de fioul présent dans la cuve à l'installation (modifiable ensuite à tout moment via **Configurer** pour recalibrer le capteur `Niveau de la cuve` après un jaugeage manuel).

---

## Entités créées

Une fois configuré, l'appareil **Cuve Fioul** met automatiquement à votre disposition les entités suivantes :

* **Capteurs binaires (`binary_sensor`)** :
  * **Brûleur en marche** (`running`) : indique en temps réel si le brûleur est en cours d'exécution.
  * **Anomalie brûleur** (`problem`) : passe à *Problème* si le dernier cycle s'est arrêté avant la durée minimale configurée (mise en sécurité). Expose en attributs la durée exacte du cycle (`duree_dernier_cycle_s`) et les seuils appliqués.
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
  * Vérifiez que le seuil configuré en Watts n'est pas supérieur à la puissance réelle du brûleur.
* **Des fausses alertes « Anomalie brûleur » se déclenchent** :
  * Vérifiez que **l'intervalle d'actualisation de la sonde (s)** correspond bien à la fréquence d'envoi configurée sur votre pince ampéremétrique, ou réduisez légèrement la durée minimale avant alerte dans **Configurer**.
