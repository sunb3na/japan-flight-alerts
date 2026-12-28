import os
import re
from datetime import datetime, timezone, timedelta
import requests
from telethon.sync import TelegramClient
from telethon.sessions import StringSession
from google import genai

API_ID = int(os.environ['API_ID'])
API_HASH = os.environ['API_HASH']
SESSION_STRING = os.environ['SESSION_STRING']
DISCORD_WEBHOOK = os.environ['DISCORD_WEBHOOK']
GEMINI_API_KEY = os.environ['GEMINI_API_KEY']
DISCORD_PING = "@everyone"  # Change to "<@YOUR_USER_ID>" if you only want to ping yourself

CHANNELS = {
    -1001748858412: {
        "name": "Flight Group 1",
        "keywords": r'\b(japan|osaka|tokyo|nrt|hnd|kix)\b'
    },
    -1001039973112: {
        "name": "Flight Group 2",
        "keywords": r'\b(japan|osaka|tokyo|nrt|hnd|kix)\b'
    }
}

ai_client = genai.Client(api_key=GEMINI_API_KEY)

def analyze_with_gemini(post_text, group_name):
    prompt = f"""
    Analyze this Telegram message from "{group_name}". Is it a genuine flight ticket deal or promotion to Japan, Tokyo, or Osaka?
    - If NO (e.g., general discussion, news, expired deal, or unrelated), reply strictly with: IGNORE
    - If YES, format the output strictly using these exact 5 bullet points (no extra intro or outro text):
    * **Airline:** [Airline Name or "Not specified"]
    * **Route:** [Origin to Destination]
    * **Price / Promo:** [Price or Promo details]
    * **Dates / Schedule:** [Travel dates or "Not specified"]
    * **Link / Source:** [Booking link if present, otherwise "Check Telegram post"]

    Message:
    {post_text}
    """
    response = ai_client.models.generate_content(
        model='gemini-3.5-flash-lite',
        contents=prompt,
    )
    return response.text.strip()

cutoff_time = datetime.now(timezone.utc) - timedelta(minutes=11)

with TelegramClient(StringSession(SESSION_STRING), API_ID, API_HASH) as client:
    for channel_id, config in CHANNELS.items():
        for message in client.iter_messages(channel_id, limit=15):
            if message.date < cutoff_time:
                break
            if message.raw_text and re.search(config["keywords"], message.raw_text, re.IGNORECASE):
                ai_summary = analyze_with_gemini(message.raw_text, config["name"])
                if ai_summary != "IGNORE":
                    requests.post(DISCORD_WEBHOOK, json={
                        "content": f"{DISCORD_PING}\n✈️ **JAPAN FLIGHT ALERT** | *Telegram: {config['name']}*\n\n{ai_summary}"
                    })
