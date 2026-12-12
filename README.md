# PhishGuard AI
Prototype étudiant de détection du phishing — Python, Qt, SQLite et machine learning.

## Installation Windows (PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```
## Fonctionnement
Deux modèles TF-IDF caractères / régression logistique sont entraînés au lancement sur un petit corpus synthétique intégré. Le score combine 65 % de sortie du modèle et jusqu'à 35 points heuristiques. Ce score n'est pas une probabilité calibrée. Aucun lien n'est visité. SQLite conserve uniquement les métadonnées et indicateurs, pas les messages ni les URL. Export CSV disponible.

## Exemples de tests
- URL : `https://documentation.example/accueil`
- URL : `http://urgent-account-update.example/verify-password`
- Email : `Bonjour, le cours aura lieu demain.`
- Email : `Urgent, votre compte sera suspendu. Confirmez votre mot de passe.`

## Limites
Corpus synthétique réduit, pas de validation indépendante ni de mesure de performance représentative. Un score faible ne garantit pas la sécurité. Pas de réputation DNS, de consultation de liens, de pièces jointes ou d'analyse d'en-têtes. Projet pédagogique, pas un outil de production.

## Tests du moteur
`python -m unittest test_engine`
