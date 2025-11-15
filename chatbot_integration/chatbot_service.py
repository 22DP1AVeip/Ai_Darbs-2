import os
import requests

# --- API KEY LOADING (no errors during import) ---
HF_API_KEY = os.getenv("HF_API_KEY")
print("DEBUG (chatbot_service.py) HF_API_KEY =", HF_API_KEY)

API_URL = "https://api-inference.huggingface.co/models/katanemo/Arch-Router-1.5B"

# If HF_API_KEY is None, we still continue — raise ONLY during request
HEADERS = {"Authorization": f"Bearer {HF_API_KEY}"} if HF_API_KEY else {}


# --- SYSTEM INSTRUCTIONS FOR THE CHATBOT ---
SYSTEM_INSTRUCTIONS = (
    "Tu esi e-veikala asistents. Atbildi tikai uz jautājumiem, kas saistīti ar "
    "mūsu e-veikalu, precēm, pasūtījumiem, cenām un piegādi. "
    "Ja jautājums nav par e-veikalu, atbildi: "
    "'Es varu palīdzēt tikai ar jautājumiem par mūsu e-veikalu un precēm.'"
)

# Words that indicate off-topic question
OFF_TOPIC_WORDS = ["politika", "sports", "ziņas", "kara", "fizika", "vēsture"]


def is_off_topic(message: str) -> bool:
    """Returns True if message is outside allowed topics."""
    message = message.lower()
    return any(word in message for word in OFF_TOPIC_WORDS)


def format_products(products):
    """Builds product list for model context."""
    return "\n".join(
        f"{p['id']} - {p['name']} ({p['price']} EUR)"
        for p in products
    )


def get_chatbot_response(user_message, chat_history, product_list):
    """
    Main function that sends request to Hugging Face API.
    This function is only called AFTER app.py loads .env.
    """

    # 1) Off-topic filter (saves API calls)
    if is_off_topic(user_message):
        return "Es varu palīdzēt tikai ar jautājumiem par mūsu e-veikalu un precēm."

    # 2) Check if API KEY exists
    if HF_API_KEY is None:
        return "API atslēga nav iestatīta serverī (.env fails)."

    # 3) Format product context
    product_context = format_products(product_list)

    # 4) Build full prompt
    prompt = SYSTEM_INSTRUCTIONS + "\n\n"

    # Include last messages from history
    if chat_history:
        prompt += "Sarunas vēsture:\n"
        for msg in chat_history[-6:]:
            prompt += f"{msg['role'].upper()}: {msg['content']}\n"
        prompt += "\n"

    prompt += f"LIETOTĀJS: {user_message}\n\n"
    prompt += "Pieejamie produkti:\n" + product_context + "\n\n"
    prompt += "ATBILDE:"


    # 5) Prepare payload for HF API
    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 250,
            "temperature": 0.5
        }
    }

    try:
        response = requests.post(
            API_URL,
            headers={"Authorization": f"Bearer {HF_API_KEY}"},
            json=payload,
            timeout=30
        )
    except Exception:
        return "Neizdevās izveidot savienojumu ar MI serveri."

    if response.status_code != 200:
        return f"Kļūda no MI servera (status {response.status_code})."

    try:
        data = response.json()

        # Two possible HF formats:
        if isinstance(data, list) and "generated_text" in data[0]:
            return data[0]["generated_text"].strip()

        if isinstance(data, dict) and "generated_text" in data:
            return data["generated_text"].strip()

        return "Nevaru saprast MI atbildi: " + str(data)[:300]

    except Exception:
        return "Kļūda apstrādājot MI atbildi."
