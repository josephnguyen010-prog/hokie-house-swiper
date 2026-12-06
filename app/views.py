# -*- encoding: utf-8 -*-
"""Hokie Food Swiper routes."""

import pymysql
from functools import wraps

from flask import abort, flash, g, redirect, render_template, request, session, url_for

from app import app
from app.db import execute, query, query_one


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
    return {
        'nav_links': [(e, label) for e, label in NAV if e in app.view_functions],
        'all_students': query("SELECT student_id, display_name FROM student ORDER BY display_name"),
        'current_student': current_student(),
    }


# ---------------------------------------------------------------- Current Student

def current_student():
    """The Student chosen in this browser session, or None.

    If the chosen Student has since been deleted, the session forgets them."""
    if 'current_student' not in g:
        student = None
        student_id = session.get('student_id')
        if student_id is not None:
            student = query_one("SELECT * FROM student WHERE student_id = %s", (student_id,))
            if student is None:
                session.pop('student_id', None)
        g.current_student = student
    return g.current_student


def requires_student(view):
    """For pages that only make sense for a chosen Student."""
    @wraps(view)
    def wrapper(*args, **kwargs):
        if current_student() is None:
            return render_template('choose_student.html')
        return view(*args, **kwargs)
    return wrapper


def safe_next(target):
    # Only redirect to paths inside this app, never to another site.
    if target and target.startswith('/') and not target.startswith('//'):
        return target
    return url_for('index')


@app.route('/current-student', methods=['POST'])
def choose_current_student():
    student_id = request.form.get('student_id', type=int)
    student = student_id and query_one("SELECT * FROM student WHERE student_id = %s", (student_id,))
    if student:
        session['student_id'] = student['student_id']
        flash(f"Now swiping as {student['display_name']}.", 'success')
    else:
        session.pop('student_id', None)
        flash("Please choose a Student from the list.", 'error')
    return redirect(safe_next(request.form.get('next')))


@app.route('/')
def index():
    counts = query_one(
        "SELECT (SELECT COUNT(*) FROM location) AS locations,"
        "       (SELECT COUNT(*) FROM dish) AS dishes,"
        "       (SELECT COUNT(*) FROM student) AS students"
    )
    return render_template('index.html', counts=counts)


# ---------------------------------------------------------------- Students

def validate_display_name(name, student_id=None):
    """Return a list of error messages for a Student display name."""
    if not name:
        return ["Please enter a display name."]
    if len(name) > 50:
        return ["Display names must be 50 characters or fewer."]
    clash = query_one(
        "SELECT student_id FROM student WHERE display_name = %s AND student_id <> %s",
        (name, student_id or 0),
    )
    if clash:
        return [f"The display name \"{name}\" is already taken. Please choose another."]
    return []


def get_or_404(sql, args):
    row = query_one(sql, args)
    if row is None:
        abort(404)
    return row


@app.route('/students')
def students():
    rows = query(
        "SELECT s.student_id, s.display_name,"
        "       SUM(w.verdict = 'Like') AS likes, COUNT(w.dish_id) AS swipes"
        " FROM student s LEFT JOIN swipe w ON w.student_id = s.student_id"
        " GROUP BY s.student_id, s.display_name ORDER BY s.display_name"
    )
    return render_template('students.html', students=rows)


@app.route('/students/new', methods=['GET', 'POST'])
def student_new():
    name = ''
    if request.method == 'POST':
        name = request.form.get('display_name', '').strip()
        errors = validate_display_name(name)
        if not errors:
            try:
                execute("INSERT INTO student (display_name) VALUES (%s)", (name,))
            except pymysql.err.IntegrityError:
                errors = [f"The display name \"{name}\" is already taken. Please choose another."]
        if not errors:
            flash(f"Welcome, {name}!", 'success')
            return redirect(url_for('students'))
        for e in errors:
            flash(e, 'error')
    return render_template('student_form.html', name=name, student=None)


@app.route('/students/<int:student_id>/edit', methods=['GET', 'POST'])
def student_edit(student_id):
    student = get_or_404("SELECT * FROM student WHERE student_id = %s", (student_id,))
    name = student['display_name']
    if request.method == 'POST':
        name = request.form.get('display_name', '').strip()
        errors = validate_display_name(name, student_id)
        if not errors:
            try:
                execute("UPDATE student SET display_name = %s WHERE student_id = %s", (name, student_id))
            except pymysql.err.IntegrityError:
                errors = [f"The display name \"{name}\" is already taken. Please choose another."]
        if not errors:
            flash(f"Renamed to {name}.", 'success')
            return redirect(url_for('students'))
        for e in errors:
            flash(e, 'error')
    return render_template('student_form.html', name=name, student=student)


@app.route('/students/<int:student_id>/delete', methods=['POST'])
def student_delete(student_id):
    student = get_or_404("SELECT * FROM student WHERE student_id = %s", (student_id,))
    execute("DELETE FROM student WHERE student_id = %s", (student_id,))  # Swipes cascade
    if session.get('student_id') == student_id:
        session.pop('student_id', None)
    flash(f"Deleted {student['display_name']} and their Swipes.", 'success')
    return redirect(url_for('students'))


# ---------------------------------------------------------------- Locations

AREAS = ('On campus', 'Downtown')


@app.template_filter('money')
def money(value):
    return f"${value:,.2f}"


def validate_location(name, area):
    errors = []
    if not name:
        errors.append("Please enter a Location name.")
    elif len(name) > 100:
        errors.append("Location names must be 100 characters or fewer.")
    if area not in AREAS:
        errors.append("Please choose an Area: On campus or Downtown.")
    return errors


@app.route('/locations')
def locations():
    rows = query(
        "SELECT l.location_id, l.name, l.area, COUNT(d.dish_id) AS dish_count"
        " FROM location l LEFT JOIN dish d ON d.location_id = l.location_id"
        " GROUP BY l.location_id, l.name, l.area ORDER BY l.area DESC, l.name"
    )
    return render_template('locations.html', locations=rows)


@app.route('/locations/<int:location_id>')
def location_detail(location_id):
    location = get_or_404("SELECT * FROM location WHERE location_id = %s", (location_id,))
    dishes = query(
        "SELECT * FROM dish WHERE location_id = %s ORDER BY name", (location_id,)
    )
    return render_template('location_detail.html', location=location, dishes=dishes)


def location_form(location=None):
    form = {'name': location['name'] if location else '', 'area': location['area'] if location else ''}
    if request.method == 'POST':
        form = {'name': request.form.get('name', '').strip(), 'area': request.form.get('area', '')}
        errors = validate_location(form['name'], form['area'])
        if not errors:
            if location:
                execute("UPDATE location SET name = %s, area = %s WHERE location_id = %s",
                        (form['name'], form['area'], location['location_id']))
                location_id = location['location_id']
            else:
                location_id = execute("INSERT INTO location (name, area) VALUES (%s, %s)",
                                      (form['name'], form['area']))
            flash(f"Saved {form['name']}.", 'success')
            return redirect(url_for('location_detail', location_id=location_id))
        for e in errors:
            flash(e, 'error')
    return render_template('location_form.html', form=form, location=location, areas=AREAS)


@app.route('/locations/new', methods=['GET', 'POST'])
def location_new():
    return location_form()


@app.route('/locations/<int:location_id>/edit', methods=['GET', 'POST'])
def location_edit(location_id):
    return location_form(get_or_404("SELECT * FROM location WHERE location_id = %s", (location_id,)))


@app.route('/locations/<int:location_id>/delete', methods=['POST'])
def location_delete(location_id):
    location = get_or_404("SELECT * FROM location WHERE location_id = %s", (location_id,))
    dish_count = query_one("SELECT COUNT(*) AS n FROM dish WHERE location_id = %s", (location_id,))['n']
    if dish_count:
        flash(f"{location['name']} still has {dish_count} Dishes. Remove its Dishes first.", 'error')
        return redirect(url_for('location_detail', location_id=location_id))
    try:
        execute("DELETE FROM location WHERE location_id = %s", (location_id,))
    except pymysql.err.IntegrityError:
        # A Dish was added between the check and the delete; the foreign key refuses.
        flash(f"{location['name']} still has Dishes. Remove its Dishes first.", 'error')
        return redirect(url_for('location_detail', location_id=location_id))
    flash(f"Deleted {location['name']}.", 'success')
    return redirect(url_for('locations'))
