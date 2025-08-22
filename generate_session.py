from telethon.sync import TelegramClient
from telethon.sessions import StringSession

# Enter your API_ID and API_HASH from .env file or directly
API_ID = int(input("Please enter your API ID: "))
API_HASH = input("Please enter your API HASH: ")

with TelegramClient(StringSession(), API_ID, API_HASH) as client:
    session_string = client.session.save()
    print("\nYour session string is (copy all of this):\n")
    print(session_string)
    print("\nAdd this as an Environment Variable named TELEGRAM_SESSION on Render.")