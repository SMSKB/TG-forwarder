import os
import sys
import asyncio
from threading import Thread
from flask import Flask, render_template
from telethon import TelegramClient, sessions
from dotenv import load_dotenv

print("Starting the combined web and userbot service...")

# --- LOAD ENVIRONMENT VARIABLES ---
# Load from .env file for local development
load_dotenv()

# --- CONFIGURATION (READ FROM ENVIRONMENT) ---
# We make all settings configurable via environment variables for Render
API_ID = os.getenv('TELEGRAM_API_ID')
API_HASH = os.getenv('TELEGRAM_API_HASH')
SESSION_STRING = os.getenv('TELEGRAM_SESSION')
SOURCE_CHANNEL_ID = os.getenv('SOURCE_CHANNEL_ID')
DESTINATION_BOT_ID = os.getenv('DESTINATION_BOT_ID')

# --- VALIDATION ---
# Exit if crucial variables are not set
if not all([API_ID, API_HASH, SESSION_STRING, SOURCE_CHANNEL_ID, DESTINATION_BOT_ID]):
    print("FATAL ERROR: One or more environment variables are missing.")
    print("Please set TELEGRAM_API_ID, API_HASH, TELEGRAM_SESSION, SOURCE_CHANNEL_ID, and DESTINATION_BOT_ID.")
    sys.exit(1)

# Convert string IDs to integers where necessary
API_ID = int(API_ID)
SOURCE_CHANNEL_ID = int(SOURCE_CHANNEL_ID)


# --- FLASK WEB SERVER ---
app = Flask(__name__)

@app.route('/')
def status_page():
    return render_template('index.html')

def run_flask():
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)


# --- TELETHON POLLING CLIENT ---
# Use StringSession for headless deployment on Render
client = TelegramClient(sessions.StringSession(SESSION_STRING), API_ID, API_HASH)

async def run_telethon_polling():
    """The main polling logic for the userbot."""
    await client.start()
    print("Userbot client started successfully.")

    last_processed_id = 0
    
    print("Initializing... Finding the last message to set a starting point.")
    try:
        last_message = await client.get_messages(SOURCE_CHANNEL_ID, limit=1)
        if last_message:
            last_processed_id = last_message[0].id
            print(f"Starting point set. Will forward messages newer than ID {last_processed_id}.")
    except Exception as e:
        print(f"Could not fetch initial message (channel might be empty). Error: {e}")
    
    print("-" * 30)

    while True:
        try:
            new_messages = client.iter_messages(
                SOURCE_CHANNEL_ID, 
                offset_id=last_processed_id, 
                reverse=True
            )
            
            async for message in new_messages:
                await message.forward_to(DESTINATION_BOT_ID)
                last_processed_id = message.id
                print(f"Forwarded new message. Last ID is now {last_processed_id}.")
            
            await asyncio.sleep(1)

        except Exception as e:
            print(f"An error occurred in polling loop: {e}")
            await asyncio.sleep(10)


# --- STARTING THE APPLICATION ---
if __name__ == '__main__':
    # 1. Start the Flask web server in a separate background thread
    flask_thread = Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    print("Flask web server started in background thread.")

    # 2. Start the Telethon client polling in the main thread
    print("Starting Telethon polling client...")
    with client:
        client.loop.run_until_complete(run_telethon_polling())