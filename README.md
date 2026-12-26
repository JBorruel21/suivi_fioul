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

Suivi d'activité du brûleur de chaudière

Ce composant permet de surveiller avec précision les cycles de fonctionnement (allumage et extinction) du brûleur de votre chaudière dans Home Assistant. Il s'appuie sur la consommation électrique mesurée par une pince ampèremétrique installée sur la phase d'alimentation du brûleur.

## Comment ça fonctionne ?

Plutôt que de se connecter directement à l'électronique de la chaudière, ce système observe sa consommation électrique :
1. La pince ampèremétrique mesure en temps réel la puissance (en Watts) qui passe dans le fil d'alimentation du brûleur.
2. Un capteur virtuel (entrée Template) surveille cette puissance. Dès qu'elle dépasse un certain seuil, il considère que le brûleur est allumé. Dès qu'elle retombe sous ce seuil, il considère que le brûleur est éteint.
3. Le composant utilise ce changement d'état pour enregistrer les heures de démarrages et d'arrêts, et calculer les durées de fonctionnement.

### Prérequis

Avant de configurer l'intégration, assurez-vous d'avoir :
- Une pince ampèremétrique (ex. Shelly EM, module Zigbee, etc.) installée autour du fil de phase alimentant uniquement le brûleur.
- L'entité de puissance (Power) de cette pince remonte bien une valeur en Watts (W) dans Home Assistant.
- Le dossier du composant copié dans custom_components/ et Home Assistant redémarré.

### Étape 1 : Créer le capteur binaire d'état du brûleur

Pour que le composant sache quand le brûleur démarre ou s'arrête, il faut d'abord créer une entrée « Template » de type capteur binaire dans Home Assistant.

#### Via l'interface graphique (Recommandé)

1. Dans Home Assistant, allez dans Paramètres > Appareils et services.
2. Cliquez sur l'onglet Entrées (en haut de l'écran).
3. Cliquez sur le bouton + Créer une entrée en bas à droite.
4. Choisissez Template dans la liste, puis sélectionnez Modéliser un capteur binaire.
5. Remplissez les champs suivants :
	- Nom : État Brûleur Chaudière (par exemple)
	- Modèle d'état : Copiez-collez la formule ci-dessous en remplaçant sensor.pince_bruleur_power par le nom exact de votre capteur de puissance :  
  ***{{ states('sensor.pince_bruleur_power') | float(0) > 10 }}***  
  *Utilisez le code avec précaution*.
	- Classe d'appareil : Choisissez Chaleur (heat) ou En marche (running).
6. Cliquez sur Valider.
Pourquoi > 10 ? Même à l'arrêt, l'électronique d'une chaudière ou le bruit de mesure d'une pince peuvent afficher 1 à 3 Watts. Mettre un seuil à 10 Watts évite les faux déclenchements tout en détectant immédiatement le démarrage réel du brûleur (qui consomme généralement entre 80 W et 250 W). N'hésitez pas à ajuster cette valeur selon votre matériel.

### Étape 2 : Configurer le composant

Une fois votre capteur binaire créé et fonctionnel :
1. Dans la fenêtre de configuration du composant, sélectionnez le capteur binaire que vous venez de créer (binary_sensor.etat_bruleur_chaudiere).
2. Saisissez la consommation du brûleur en litres par heures. La consommation est fonction de votre gicleur qui est donnée en kg ou US galons par heure.
3. Entrez le volume de votre cuve de fioul.
4. Validez pour terminer l'installation.


### Entités créées

Une fois configuré, le composant met automatiquement à votre disposition les informations suivantes :
- Heure du dernier démarrage : Enregistre le moment précis où le brûleur s'est allumé.
- Heure du dernier arrêt : Enregistre le moment précis où le brûleur s'est éteint.
- Consommation fioul 7 jours
- Consommation quotidienne
- Consommation totale
- Coût quotidien
- Coût total
- Niveau de la cuve
- Taux de remplissage cuve
- Temps total de fonctionnement brûleur
- Temps de fonctionnement quotidien

### Dépannage rapide

- Le capteur reste toujours sur « Éteint » : Vérifiez que votre pince ampèremétrique est bien placée autour d'un seul fil (la phase) et non autour du câble complet (phase + neutre), sinon la mesure restera à 0 W.
- Le capteur s'active/s'éteint sans arrêt : Augmentez légèrement le seuil dans la formule du capteur binaire (par exemple, passez de > 10 à > 20).

## Exemple de suivi

<p style="text-align: center"><img src="exemple.png" width="50%" height="50%"></p>

## Installation

### Via Home Assistant Marketplace (Recommandé)

Nous recommandons d'installer 'Suivi fioul' via le [Home Assistant Marketplace](https://www.home-assistant.io/integrations/marketplace/), disponible dans Home Assistant 2026.11 et versions ultérieures.

Allez dans **Paramètres** → **Marketplace**, cliquez sur **Ajouter grâce à un lien** et ajoutez l'URL `https://github.com/JBorruel21/suivi_fioul`. Recherchez `suivi fioul` et cliquez sur **Installer**. Ensuite, rechargez le navigateur. Vous pouvez utiliser le bouton ci-dessous pour l'ouvrir directement dans votre instance.

[![Ouvrir dans Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=JBorruel21&repository=suivi_fioul&category=plugin)

### Via HACS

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
