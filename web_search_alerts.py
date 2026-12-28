import os
import requests
from google import genai
from google.genai import types

GEMINI_API_KEY = os.environ['GEMINI_API_KEY']
DISCORD_WEBHOOK = os.environ['DISCORD_WEBHOOK']

client = genai.Client(api_key=GEMINI_API_KEY)

prompt = '''
Search the web for the latest announcements (specifically from the last 24-48 hours) regarding:
1. ZIPAIR Tokyo flights to/from Malaysia (Kuala Lumpur KUL) - specifically any announcement about the June 2027 flight schedule release or ticket sales opening.
2. Major flight promotions, sales, or new route announcements from Kuala Lumpur (KUL) to Japan (Tokyo NRT/HND or Osaka KIX) on airlines like AirAsia X, Malaysia Airlines, ANA, JAL, or ZIPAIR.

Rules:
- Only report concrete, newly announced schedule releases or active flight promotions.
- If there are NO new announcements or active promotions found, reply strictly with the single word: NONE
- If found, summarize clearly in 3-5 bullet points with Airline, Route, Promo/Schedule Details, and Source URL.
'''

response = client.models.generate_content(
    model='gemini-3.5-flash-lite',
    contents=prompt,
    config=types.GenerateContentConfig(
        tools=[{"google_search": {}}],
        temperature=0.2,
    )
)

result = response.text.strip()

if result and result != "NONE":
    requests.post(DISCORD_WEBHOOK, json={
        "content": f"🌐 **Japan Flight Web & Schedule Alert!**\n\n{result}"
    })
