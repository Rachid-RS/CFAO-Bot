# CFAO Mobility — WhatsApp Bot

Bot de test pour le scénario d'évaluations MYCS, via Twilio Sandbox + Render.com (100% gratuit).

---

## Déploiement en 4 étapes

### Étape 1 — Compte Twilio (gratuit)

1. Créez un compte sur https://www.twilio.com (pas de CB requise pour le Sandbox)
2. Dans la console Twilio, allez dans **Messaging → Try it out → Send a WhatsApp message**
3. Notez le **numéro sandbox** (ex: +1 415 523 8886) et le **code de jointure** (ex: `join silver-tiger`)
4. Chaque testeur envoie ce code au numéro depuis son WhatsApp pour rejoindre le sandbox

---

### Étape 2 — Déployer sur Render.com (gratuit)

1. Créez un compte sur https://render.com
2. Créez un **New Web Service**
3. Connectez ce dépôt GitHub (ou uploadez les fichiers)
4. Paramètres :
   - **Build Command** : `pip install -r requirements.txt`
   - **Start Command** : `gunicorn app:app`
   - **Plan** : Free
5. Déployez — Render vous fournit une URL publique : `https://votre-app.onrender.com`

---

### Étape 3 — Brancher Twilio sur votre webhook

1. Dans la console Twilio, retournez dans **WhatsApp Sandbox Settings**
2. Dans le champ **"When a message comes in"**, collez :
   ```
   https://votre-app.onrender.com/webhook
   ```
3. Méthode : **HTTP POST**
4. Sauvegardez

---

### Étape 4 — Personnaliser les contacts

Dans `app.py`, éditez le dictionnaire `CONTACTS` avec les numéros réels de vos prospects :

```python
CONTACTS = {
    "whatsapp:+33600000001": "Amadou",
    "whatsapp:+22500000002": "Kouassi",
    # ...
}
```

Le format du numéro doit inclure le préfixe `whatsapp:` et l'indicatif international.

---

## Scénario de la conversation

```
Bot  → Message d'introduction + question OUI/NON
User → OUI  → Félicitations + lien emycs → Message de clôture
User → NON  → Rappel deadline 25 juin + demande verbatim
           → User saisit commentaire → Message de clôture
User → Autre → Relance une fois "répondez OUI ou NON"
           → Si toujours incompréhensible → Message de clôture
```

---

## Structure des fichiers

```
cfao_whatsapp_bot/
├── app.py            # Logique principale du bot
├── requirements.txt  # Dépendances Python
├── Procfile          # Commande de démarrage pour Render
└── README.md         # Ce fichier
```

---

## Lancer en local (optionnel)

```bash
pip install -r requirements.txt
python app.py
# Puis exposez le port 5000 avec ngrok : ngrok http 5000
# Utilisez l'URL ngrok comme webhook Twilio pour tester en local
```
