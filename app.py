from flask import Flask, request
from twilio.twiml.messaging_response import MessagingResponse
import json
import os

app = Flask(__name__)

# --- Stockage des sessions en mémoire (simple, suffisant pour tests) ---
sessions = {}

# -----------------------------------------------------------------------
# Scénario CFAO Mobility
# -----------------------------------------------------------------------

MSG_INTRO = (
    "Bonjour {name} ! 👋\n"
    "Eric de CFAO Mobility m'a demandé de vérifier avec vous les remontées "
    "des évaluations MYCS de votre pays.\n\n"
    "Vos équipes les ont-elles adressé ? Répondez *OUI* ou *NON*."
)

MSG_OUI = (
    "Félicitations ! 🎉\n\n"
    "Elles sont donc déjà consultables sur emycs. Vous pouvez les consulter, "
    "ainsi que tous les membres autorisés de CFAO Mobility.\n\n"
    "Merci pour votre participation à cette conversation. "
    "Eric Pichon vous donne RDV le 30 juin pour le reporting global des évaluations. 📅"
)

MSG_NON = (
    "Bien noté. ✅\n\n"
    "Gardez en tête que la date limite de remise des évaluations est fixée au *25 juin*. ⏳\n\n"
    "Un commentaire particulier ?"
)

MSG_NOT_UNDERSTOOD = (
    "Je n'ai pas compris votre réponse, répondez-moi svp par *OUI* ou *NON* ?"
)

MSG_END = (
    "Merci pour votre participation à cette conversation. "
    "Eric Pichon vous donne RDV le 30 juin pour le reporting global des évaluations. 📅"
)

# -----------------------------------------------------------------------
# Logique de session
# -----------------------------------------------------------------------

def get_session(phone):
    if phone not in sessions:
        sessions[phone] = {"state": "new", "no_answer_count": 0}
    return sessions[phone]

def normalize(text):
    return text.strip().upper()

def handle_message(phone, body):
    session = get_session(phone)
    state = session["state"]
    text = normalize(body)

    # Première prise de contact
    if state == "new":
        # On peut personnaliser le nom par numéro si besoin
        # Ici on utilise un nom générique — à adapter via un dict de contacts
        name = CONTACTS.get(phone, "cher(e) partenaire")
        session["state"] = "waiting_yesno"
        session["no_answer_count"] = 0
        return MSG_INTRO.format(name=name)

    # Attente OUI / NON (première fois ou après relance)
    if state in ("waiting_yesno", "retry"):
        if text == "OUI":
            session["state"] = "ended"
            return MSG_OUI
        elif text == "NON":
            session["state"] = "waiting_comment"
            return MSG_NON
        else:
            session["no_answer_count"] += 1
            if session["no_answer_count"] == 1:
                session["state"] = "retry"
                return MSG_NOT_UNDERSTOOD
            else:
                session["state"] = "ended"
                return MSG_END

    # Attente du verbatim (commentaire après NON)
    if state == "waiting_comment":
        # On enregistre le verbatim (console / log)
        print(f"[VERBATIM] {phone}: {body}")
        session["state"] = "ended"
        return MSG_END

    # Conversation terminée
    if state == "ended":
        return "Cette conversation est terminée. Merci encore ! 🙏"

    return MSG_END


# -----------------------------------------------------------------------
# Annuaire de contacts (numéro WhatsApp → prénom)
# Ajoutez vos prospects ici : "whatsapp:+33XXXXXXXXX": "Prénom"
# -----------------------------------------------------------------------

CONTACTS = {
    "whatsapp:+33600000001": "Amadou",
    "whatsapp:+33600000002": "Sophie",
    "whatsapp:+33600000003": "Jean-Pierre",
    # Ajoutez autant de contacts que nécessaire
}

# -----------------------------------------------------------------------
# Endpoint Twilio
# -----------------------------------------------------------------------

@app.route("/webhook", methods=["POST"])
def webhook():
    phone = request.form.get("From", "unknown")
    body = request.form.get("Body", "").strip()

    print(f"[IN] {phone}: {body}")

    response_text = handle_message(phone, body)

    print(f"[OUT] {phone}: {response_text[:60]}...")

    resp = MessagingResponse()
    resp.message(response_text)
    return str(resp)


# Endpoint de santé pour Render
@app.route("/", methods=["GET"])
def health():
    return "CFAO Mobility WhatsApp Bot — OK ✅", 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
