from telethon import TelegramClient
import asyncio
from deep_translator import GoogleTranslator
import re
import requests
import os

api_id = 26595447
api_hash = "ee7558c56b69e786e0572bc2c2d0b1bc"

channels = [
    "@WarSaWitness",
    "rnintel",
    "@warmonitors"
]

BOT_TOKEN = "7771293288:AAEDME81zqMIks3TytE81yDX0FxcgUxOhLs"
TARGET_CHANNEL = "@livelinks24"

last_message_ids = {}

DOWNLOAD_PATH = "downloads"


def clean_text(text):
    text = re.sub(r'http\S+|www\.\S+', '', text)
    text = re.sub(r'@\w+', '', text)
    text = re.sub(r'[^\w\s\.,!?"\'\-:;()]+', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def translate_to_bangla(text):
    try:
        return GoogleTranslator(source='auto', target='bn').translate(text)
    except Exception as e:
        print(f"Translation error: {e}")
        return text


def send_text(bangla_text, date):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    msg = f"{date}\n\n{bangla_text}"
    payload = {"chat_id": TARGET_CHANNEL, "text": msg}
    requests.post(url, json=payload)


def send_photo(file_path, caption):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendPhoto"
    with open(file_path, "rb") as f:
        requests.post(url, data={"chat_id": TARGET_CHANNEL, "caption": caption}, files={"photo": f})


def send_video(file_path, caption):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendVideo"
    with open(file_path, "rb") as f:
        requests.post(url, data={"chat_id": TARGET_CHANNEL, "caption": caption}, files={"video": f})


async def fetch_posts(client, channel):
    global last_message_ids

    async for message in client.iter_messages(channel, limit=1):
        if not message.text and not message.media:
            return

        last_id = last_message_ids.get(channel)

        if message.id == last_id:
            print(f"No new post in {channel}")
            return

        last_message_ids[channel] = message.id

        text = message.text or ""
        cleaned = clean_text(text)
        bangla = translate_to_bangla(cleaned)

        caption = f"{message.date}\n\n{bangla}"

        # If media exists
        if message.media:
            if not os.path.exists(DOWNLOAD_PATH):
                os.makedirs(DOWNLOAD_PATH)

            file_path = await message.download_media(file=DOWNLOAD_PATH)

            print(f"Downloaded: {file_path}")

            if file_path.endswith((".jpg", ".jpeg", ".png")):
                send_photo(file_path, caption)

            elif file_path.endswith((".mp4", ".mov", ".mkv")):
                send_video(file_path, caption)

            else:
                print("Unsupported media type, sending text only")
                send_text(bangla, message.date)

            os.remove(file_path)

        else:
            send_text(bangla, message.date)

        print(f"Sent from {channel}")
        print("-" * 50)


async def main():
    async with TelegramClient("session", api_id, api_hash) as client:
        print("Session started...")

        while True:
            for ch in channels:
                await fetch_posts(client, ch)

            await asyncio.sleep(30)


asyncio.run(main())
