# app/__init__.py

from flask import Flask
import logging
from app.config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    logging.basicConfig(level=Config.LOG_LEVEL)

    app.logger.info('Email to Task Automator starting up')

    return app
