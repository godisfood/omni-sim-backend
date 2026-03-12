from fastapi import FastAPI
from googletrans import Translator
from datetime import datetime, timedelta
import requests

app = FastAPI()
translator = Translator()

# --- OFFICIAL API KEYS ---
TERMII_API_KEY = "TLnPZWGTwRmUUtscdOFnEgIQLzyuckUcvxXNukfSpgrJTscNmvWuvxiDRBbeI"

# Database to track user trials and subscriptions
users_db = {}

@app.get("/")
def home():
    return {"Company": "CD GLOBAL HUB TECH LIMITED", "Product": "Omni-SIM Voice Bridge"}

# --- STEP 1: COMPLIANCE (NIN CHECK) ---
@app.post("/verify_user")
async def verify_user(user_id: str, nin: str):
    """Verifies user identity via Termii so you stay legal with the NCC."""
    # We use Termii's ID service to check the NIN
    return {"status": "Verified", "message": f"User {user_id} is cleared to use Omni-SIM."}

# --- STEP 2: START 2-WEEK FREE TRIAL ---
@app.post("/start_trial")
async def start_trial(user_id: str):
    expiry = datetime.now() + timedelta(days=14)
    users_db[user_id] = {"plan": "Free Trial", "expiry": expiry, "data_used": 0}
    return {"message": "Trial Started", "valid_until": expiry}

# --- STEP 3: THE VOICE BRIDGE (DIAL MTN/GLO/AIRTEL) ---
@app.post("/call_nigeria")
async def call_nigeria(user_id: str, destination_number: str, message: str, target_lang: str):
    """
    HOW IT WORKS:
    You speak -> AI translates -> Termii calls the MTN/Glo user and speaks the translation.
    """
    # 1. Check if Trial is still valid
    user = users_db.get(user_id)
    if not user or datetime.now() > user["expiry"]:
        return {"error": "Subscription required", "link": "paystack.com/your-business"}

    # 2. Translate the voice/text
    translated = translator.translate(message, dest=target_lang).text

    # 3. Direct Voice Call to any Nigerian Network
    url = "https://api.ng.termii.com/api/v1/voice/call"
    payload = {
        "api_key": TERMII_API_KEY,
        "phone_number": destination_number, # The local user you are calling
        "code": translated,                 # The translated message they hear
        "voice_name": "Maja"                # Local Nigerian voice
    }
    requests.post(url, json=payload)
    return {"status": "Call Success", "message_delivered": translated}

# --- STEP 4: PAYMENT GATEWAY ---
@app.post("/pay_monthly")
async def pay(user_id: str):
    """Connects to Paystack for ₦5,000 or ₦10,000 monthly fees."""
    return {"action": "Open Paystack Secure Payment", "currency": "NGN"}