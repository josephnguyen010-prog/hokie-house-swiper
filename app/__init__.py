# -*- encoding: utf-8 -*-
"""
Copyright (c) 2019 - present AppSeed.us
"""

# Import core packages
import os

# Import Flask
from flask import Flask
import pymysql

# Inject Flask magic
app = Flask(__name__)

# Required for flash() and session to work
app.secret_key = 'dev-secret-key'

# set up a database connection
dbConn = pymysql.connect(
    host='host.docker.internal',   # the url/ip address of the mysql database server
    port=3309,
    user='root',
    password='change-me',
    database='northwind',
    cursorclass=pymysql.cursors.DictCursor  # allows a db query to return a list of dictionaries rather than a list
)

cursor = dbConn.cursor()  # initialize a cursor object (DictCursor)


# Import routing to render the pages
from app import views
