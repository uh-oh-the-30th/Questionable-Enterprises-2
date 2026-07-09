import os
import random
import sys
import time
from datetime import datetime
from threading import Thread
from flask import Flask
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import requests

app = Flask(__name__)

# --- LOCKED FIXED PRODUCTION URL ---
URL = "https://www.roommatch.nl/aanbod/studentenwoningen#?gesorteerd-op=prijs%2B&toekenning=3&locatie=Regio%2BHaaglanden%252F%2BLeiden"

# Paste your Telegram credentials here
TELEGRAM_TOKEN = "8837300190:AAFhGTfzoo9-A6-apZejjG9U-T7waLIfn3Q"

TELEGRAM_CHAT_ID = "8749975471"


def send_telegram_notification(message):
    """Dispatches a priority push alert straight to your phone."""
    telegram_url = f"https://telegram.org{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message, "parse_mode": "Markdown"}
    try:
        requests.post(telegram_url, json=payload, timeout=10)
    except Exception as e:
        print(f"[!] Notification engine routing failure: {e}")


def is_sleeping_hours():
    """
    Returns True if current UTC time matches Dutch sleeping hours.
    Covers roughly 10 PM to 8 AM Dutch Time using Render's internal UTC clock.
    """
    current_utc_hour = datetime.utcnow().hour
    
    # In UTC, 21:00 to 06:00 covers the required 10 PM to 8 AM local timeframe.
    return current_utc_hour >= 21 or current_utc_hour < 6


def monitor_roommatch():
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )

    # Binaries directory parameters created via render-build.sh
    chrome_options.binary_location = "/opt/render/project/.render/chrome/chrome-linux64/chrome"
    service = Service(executable_path="/opt/render/project/.render/chromedriver/chromedriver-linux64/chromedriver")

    print("Booting localized Selenium web driver pipeline...")
    driver = webdriver.Chrome(service=service, options=chrome_options)
    already_notified = False

    while True:
        try:
            # 1. NIGHT SLEEP WINDOW (10 PM to 8 AM Dutch Time mapped to UTC)
            if is_sleeping_hours():
                print(f"[{datetime.utcnow().strftime('%H:%M:%S')} UTC] Night restriction active. Pausing loop for 30 minutes...")
                time.sleep(1800)
                continue

            current_time = datetime.now().strftime("%H:%M:%S")
            print(f"[{current_time}] Active Window. Processing live Roommatch filter configurations...")

            driver.get(URL)
            time.sleep(12)  # Buffer to allow dynamic layout scripts to parse grid objects cleanly

            # --- PARSING SCHEMATICS ---
            page_text = driver.page_source.lower()
            
            # Check for strings indicating zero results
            has_empty_notice = "0 result" in page_text or "no offerings" in page_text or "no match" in page_text or "no results" in page_text
            
            # Look for active layout artifacts (price signs or availability text inside the content grid)
            has_listing_indicators = "€" in page_text or "available" in page_text

            # Look specifically for structural listing item cards on Roommatch
            listing_elements = driver.find_elements(By.CLASS_NAME, "offering-item") or \
                               driver.find_elements(By.CLASS_NAME, "card")

            # TRIGGER CONDITIONS:
            if len(listing_elements) > 0 or (not has_empty_notice and has_listing_indicators):
                if not already_notified:
                    alert_msg = (
                        f"🚨 *ROOMMATCH DIRECT OFFER DISCOVERED!* 🚨\n"
                        f"A direct first-come-first-served room has dropped in the Den Haag/Leiden area!\n\n"
                        f"🔗 *Claim it immediately:* [Open Roommatch Filter Panel]({URL})"
                    )
                    send_telegram_notification(alert_msg)
                    already_notified = True
                    print("[✓] TARGET ACQUIRED: Alert fired to Telegram.")
            else:
                if already_notified:
                    print("[-] Property listing filled. Resetting state dashboard.")
                    already_notified = False
                print("[-] Grid layout verified empty. Safe.")

            # 2. RANDOM JITTER TIMING DELAY (5-8 minute randomized pattern matching during daytime)
            sleep_duration = 305 + random.randint(0, 180)
            print(f"Next background scan sequence scheduled in {sleep_duration // 60}m {sleep_duration % 60}s...\n")
            time.sleep(sleep_duration)

        except Exception as e:
            print(f"Scraper loop exception logged: {e}")
            time.sleep(60)


# Initialize our task inside an independent processing thread so Flask web port boots instantly
worker_thread = Thread(target=monitor_roommatch, daemon=True)
worker_thread.start()


@app.route("/")
def home():
    return "Roommatch Tracker Status: Online & Running in Cloud Background."


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
  
