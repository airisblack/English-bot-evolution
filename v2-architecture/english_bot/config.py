import os
from dotenv import load_dotenv
load_dotenv()


TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    exit("Please set the BOT_TOKEN environment variable")
