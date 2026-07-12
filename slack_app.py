# slack_app.py

import os
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from dotenv import load_dotenv

from chat_app import ask_for_help

load_dotenv()

# =========================
# INIT SLACK APP
# =========================
app = App(token=os.environ.get("SLACK_BOT_TOKEN"))


# =========================
# MESSAGE EVENT HANDLER
# =========================
@app.event("message")
def handle_message_events(message, say):
    if message.get("bot_id"):
        return
    user_text = message.get("text", "")
    session_id = message.get("channel") + "_" + message.get("user", "default")

    response = ask_for_help(
        query=user_text,
        session_id=session_id
    )
    print("RESPONSE:", response)
    say(response)


# =========================
# MENTION HANDLER (OPTIONAL)
# =========================
@app.event("app_mention")
def handle_mention(message, say):
    user_text = message.get("text", "")
    session_id = message.get("thread_ts") or "default_thread"

    response = ask_for_help(
        query=user_text,
        session_id=session_id
    )

    say(response)


# =========================
# RUN APP
# =========================
if __name__ == "__main__":
    SocketModeHandler(
        app,
        os.environ.get("SLACK_APP_TOKEN")
    ).start()