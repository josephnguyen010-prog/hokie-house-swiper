# -*- encoding: utf-8 -*-
"""Hokie Food Swiper routes."""

from flask import render_template

from app import app
from app.db import query_one


NAV = [
    ('index', 'Home'),
    ('deck', 'Deck'),
    ('shortlist', 'Shortlist'),
    ('dishes', 'Dishes'),
    ('locations', 'Locations'),
    ('students', 'Students'),
]


@app.context_processor
def inject_navigation():
    # Only link pages that exist, so the nav grows as features are added.
    return {'nav_links': [(e, label) for e, label in NAV if e in app.view_functions]}


@app.route('/')
def index():
    counts = query_one(
        "SELECT (SELECT COUNT(*) FROM location) AS locations,"
        "       (SELECT COUNT(*) FROM dish) AS dishes,"
        "       (SELECT COUNT(*) FROM student) AS students"
    )
    return render_template('index.html', counts=counts)
