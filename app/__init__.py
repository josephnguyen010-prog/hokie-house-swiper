# -*- encoding: utf-8 -*-
"""
Hokie House Swiper, built on the AppSeed Flask template.
"""

import os

from flask import Flask
import pymysql

app = Flask(__name__)

# Required for flash() and session to work
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key')

# Database settings come from environment variables. The defaults match the
# course's Docker setup: MySQL reachable from the container at port 3309.
dbConn = pymysql.connect(
    host=os.environ.get('DB_HOST', 'host.docker.internal'),
    port=int(os.environ.get('DB_PORT', '3309')),
    user=os.environ.get('DB_USER', 'root'),
    password=os.environ.get('DB_PASSWORD', 'change-me'),
    database=os.environ.get('DB_NAME', 'hokie_house_swiper'),
    cursorclass=pymysql.cursors.DictCursor,  # rows come back as dictionaries
    autocommit=True,  # every statement commits, so reads always see the latest data
)

from app import views  # noqa: E402,F401
