# -*- encoding: utf-8 -*-
"""Hokie House Swiper routes."""

import pymysql
from functools import wraps

from flask import abort, flash, g, redirect, render_template, request, session, url_for

from app import app
from decimal import Decimal, InvalidOperation

from app.db import execute, query, query_one, transaction


NAV = [
    ('index', 'Home'),
    ('deck', 'Deck'),
    ('shortlist', 'Shortlist'),
    ('match', 'Match'),
    ('complexes', 'Complexes'),
    ('floor_plans', 'Floor plans'),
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
        "SELECT (SELECT COUNT(*) FROM complex) AS complexes,"
        "       (SELECT COUNT(*) FROM floor_plan) AS floor_plans,"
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
        "       SUM(w.verdict = 'Like') AS likes, COUNT(w.floor_plan_id) AS swipes"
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


# ---------------------------------------------------------------- Complexes

COMMUTES = ('Walk to campus', 'Bus route', 'Car needed')


def validate_complex(form):
    errors = []
    if not form['name']:
        errors.append("Please enter a name for the Complex.")
    elif len(form['name']) > 100:
        errors.append("Complex names must be 100 characters or fewer.")
    if not form['address']:
        errors.append("Please enter an address for the Complex.")
    elif len(form['address']) > 200:
        errors.append("Addresses must be 200 characters or fewer.")
    if form['commute'] not in COMMUTES:
        errors.append("Please choose a Commute: Walk to campus, Bus route or Car needed.")
    return errors


@app.route('/complexes')
def complexes():
    rows = query(
        "SELECT c.complex_id, c.name, c.address, c.commute, COUNT(f.floor_plan_id) AS plan_count,"
        "       MIN(f.rent) AS from_rent"
        " FROM complex c LEFT JOIN floor_plan f ON f.complex_id = c.complex_id"
        " GROUP BY c.complex_id, c.name, c.address, c.commute"
        " ORDER BY FIELD(c.commute, 'Walk to campus', 'Bus route', 'Car needed'), c.name"
    )
    return render_template('complexes.html', complexes=rows)


@app.route('/complexes/<int:complex_id>')
def complex_detail(complex_id):
    cx = get_or_404("SELECT * FROM complex WHERE complex_id = %s", (complex_id,))
    plans = query("SELECT * FROM floor_plan WHERE complex_id = %s ORDER BY rent, name", (complex_id,))
    return render_template('complex_detail.html', complex=cx, plans=plans)


def complex_form(cx=None):
    form = {'name': cx['name'] if cx else '', 'address': cx['address'] if cx else '',
            'commute': cx['commute'] if cx else ''}
    if request.method == 'POST':
        form = {k: request.form.get(k, '').strip() for k in ('name', 'address', 'commute')}
        errors = validate_complex(form)
        if not errors:
            values = (form['name'], form['address'], form['commute'])
            if cx:
                execute("UPDATE complex SET name = %s, address = %s, commute = %s WHERE complex_id = %s",
                        values + (cx['complex_id'],))
                complex_id = cx['complex_id']
            else:
                complex_id = execute("INSERT INTO complex (name, address, commute) VALUES (%s, %s, %s)", values)
            flash(f"Saved {form['name']}.", 'success')
            return redirect(url_for('complex_detail', complex_id=complex_id))
        for e in errors:
            flash(e, 'error')
    return render_template('complex_form.html', form=form, complex=cx, commutes=COMMUTES)


@app.route('/complexes/new', methods=['GET', 'POST'])
def complex_new():
    return complex_form()


@app.route('/complexes/<int:complex_id>/edit', methods=['GET', 'POST'])
def complex_edit(complex_id):
    return complex_form(get_or_404("SELECT * FROM complex WHERE complex_id = %s", (complex_id,)))


@app.route('/complexes/<int:complex_id>/delete', methods=['POST'])
def complex_delete(complex_id):
    cx = get_or_404("SELECT * FROM complex WHERE complex_id = %s", (complex_id,))
    n = query_one("SELECT COUNT(*) AS n FROM floor_plan WHERE complex_id = %s", (complex_id,))['n']
    refused = f"{cx['name']} still has {n} Floor plans. Remove its Floor plans first."
    if n:
        flash(refused, 'error')
        return redirect(url_for('complex_detail', complex_id=complex_id))
    try:
        execute("DELETE FROM complex WHERE complex_id = %s", (complex_id,))
    except pymysql.err.IntegrityError:
        # A Floor plan was added between the check and the delete; the foreign key refuses.
        flash(f"{cx['name']} still has Floor plans. Remove its Floor plans first.", 'error')
        return redirect(url_for('complex_detail', complex_id=complex_id))
    flash(f"Deleted {cx['name']}.", 'success')
    return redirect(url_for('complexes'))


# ---------------------------------------------------------------- Shared

@app.template_filter('money')
def money(value):
    """Whole dollars when there are no cents: $650, $1,150, $812.50."""
    if value == int(value):
        return f"${int(value):,}"
    return f"${value:,.2f}"


@app.template_filter('baths')
def baths(value):
    """2.0 -> 2, 2.5 -> 2.5"""
    return f"{value:g}"


@app.errorhandler(404)
def not_found(error):
    return render_template('page-404.html'), 404
