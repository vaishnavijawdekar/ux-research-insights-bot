import logging
from slack_bolt.adapter.socket_mode import SocketModeHandler
from src.bot import app
from src import config

logging.basicConfig(level=logging.INFO)

if __name__ == "__main__":
    handler = SocketModeHandler(app, config.SLACK_APP_TOKEN)
    handler.start()
