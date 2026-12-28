import os
import requests
from bs4 import BeautifulSoup
from google import genai

GEMINI_API_KEY = os.environ['GEMINI_API_KEY']
DISCORD_WEBHOOK = os.environ['DISCORD_WEBHOOK']
DISCORD_PING = "@everyone"  # Change to "<@YOUR_USER_ID>" if you only want to ping yourself

client = genai.Client(api_key=GEMINI_API_KEY)

URLS_TO_CHECK = [
    ("ZIPAIR Official Press Releases", "https://prnewswire.com" + "/news/zipair-tokyo,-inc./"),
    ("Secret Flying Malaysia Deals", "https://secretflying.com" + "/malaysia-deals/"),
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

combined_text = ""
for name, url in URLS_TO_CHECK:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(resp.text, "html.parser")
        page_text = soup.get_text(separator=" ", strip=True)[:8000]
        combined_text += f"\n--- SOURCE: {name} ({url}) ---\n{page_text}\n"
    except Exception as e:
        print(f"Could not fetch {url}: {e}")

prompt = f'''
Analyze the scraped webpage text below from airline/deal sites. Look ONLY for:
1. ZIPAIR Tokyo announcements regarding Kuala Lumpur (KUL) flight schedules opening for 2027 (especially June 2027).
2. Active flight promotions or error fares from Kuala Lumpur (KUL) to Japan (Tokyo or Osaka).

Rules:
- Ignore old/unrelated news or flights departing outside Malaysia.
- If there are NO relevant ZIPAIR 2027 schedule announcements or KUL-Japan flight deals in the text, reply strictly with the single word: NONE
- If found, format the output strictly using these exact 5 bullet points (no extra intro or outro text):
* **Airline:** [Airline Name]
* **Route:** [Origin to Destination]
* **Price / Promo:** [Price in RM/currency or Promo Name]
* **Dates / Schedule:** [Travel period or Schedule release details]
* **Link / Source:** [Direct URL]

Scraped Content:
{combined_text}
'''

response = client.models.generate_content(
    model='gemini-3.5-flash-lite',
    contents=prompt,
)

result = response.text.strip()
result = "* **Airline:** Test Airline\n* **Route:** KUL to Tokyo (NRT)\n* **Price / Promo:** RM 888 Test Ping\n* **Dates / Schedule:** June 2027\n* **Link / Source:** System Test"

if result and result != "NONE":
    requests.post(DISCORD_WEBHOOK, json={
        "content": f"{DISCORD_PING}\n✈️ **JAPAN FLIGHT ALERT** | *Web & Schedule Monitor*\n\n{result}"
    })
