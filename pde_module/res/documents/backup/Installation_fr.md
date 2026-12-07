# Guide d'installation et d'utilisation du logiciel

## Téléchargement
- Téléchargement pour Mac (Silicon) : [lien](https://randbatch.com:8443/source/download/pde_client_package/mac/UnitaryLab.zip) [Lien en attente](https://sjtueducn-my.sharepoint.com/:u:/g/personal/hjp3268_sjtu_edu_cn/EcBkLiXLScBFvGxHBJByQlMBSMMWuuSuJrwRdTBeu9naEg?e=Y9Uf1n)
- Téléchargement pour Windows : [lien](https://randbatch.com:8443/source/download/pde_client_package/windows/pdeClientSetup_1.0.0.exe) [Lien en attente](https://sjtueducn-my.sharepoint.com/:u:/g/personal/hjp3268_sjtu_edu_cn/EcBBFOQhEe1Lg5hlaqiQHw0BnVmvHi6lUB1GANjJ1W-Iqw?e=FAjctR)

## Installation
### Windows
- Exécutez le fichier .exe téléchargé.
- Cliquez sur "Oui" si une invite UAC apparaît.
- Suivez l'assistant d'installation (chemin par défaut : C:\Program Files\[pdeClient]).
- Optionnel : Cochez "Créer un raccourci sur le bureau".
- Cliquez sur "Installer" et attendez.

### MacOS
- Extrait le fichier .zip.
- Fait glisser le fichier .app dans le dossier ​​Applications​​.
- Si l'installation est bloquée :
    - Allez dans Paramètres système → Confidentialité et sécurité → Autoriser.

## Activation
⚠️ L'activation est requise lors du premier lancement.
- Copiez votre ID de dispositif à partir de la fenêtre contextuelle.
- Envoyez-le par e-mail à : hjp3268@sjtu.edu.cn avec l'objet : Demande d'activation de pdeClient.
- Vous recevrez le code d'activation dans les 24 heures.
- Collez le code pour débloquer toutes les fonctionnalités.

## Utilisation de base
### Opérations sur l'interface
- Changement de langue :
    - Sélectionnez Chinois/Anglais/Français dans le coin supérieur droit.
- Équations et paramètres :
    - Pour chaque type d'équations, les paramètres par défaut (conditions aux limites, conditions initiales, schémas de discrétisation) sont chargés automatiquement. Consultez les détails dans la [Référence des paramètres](https://randbatch.com/unitarylab/PARAMETER_REFERENCE.html).
    - Le panneau central affiche les équations et l'Hamiltonien [Schrödingerisé](https://randbatch.com/unitarylab/Quantum_Computing_Guide.html#basic-introduction-to-schrodingerization-method).
    - Implémentations prises en charge :
      - Classique
      - Lie-Trotter
      - Encodage par blocs (actuellement seulement pour l'équation de la chaleur)
    - Contrôles des paramètres :
      - Configurer les paramètres : Basculer entre les options pour utilisateurs moyens/avancés (termes sources personnalisés pour l'équation de la chaleur pour l'instant).
      - Enregistrer les paramètres : Exporter la configuration actuelle.
      - Télécharger des paramètres : Charger des fichiers prédéfinis.
- Calcul et résultats :
  - Cliquez sur "Exécuter" pour commencer le calcul (les journaux s'affichent dans la console ; cliquez sur "Arrêter" pour annuler).
  - Après le calcul : Le panneau de droite affiche les composantes de l'état quantique complet et les graphiques de la solution.
  - Utilisez le bouton "Télécharger" en haut à droite pour exporter les données/images.
  - La console affiche le circuit quantique généré.
- Système d'aide :
  - Bouton "?" à côté des paramètres : Passez la souris pour afficher des infobulles.
  - Cliquez sur les boutons "?" pour ouvrir la documentation.

## Désinstallation
- Windows
    - Panneau de configuration → Programmes → Désinstaller.
- MacOS
    - Faites glisser l'application dans la Corbeille → Vider la Corbeille.