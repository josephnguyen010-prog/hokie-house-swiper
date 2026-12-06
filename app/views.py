# -*- encoding: utf-8 -*-
"""Hokie House Swiper routes."""

from decimal import Decimal, InvalidOperation
from functools import wraps

import pymysql

from flask import abort, flash, g, redirect, render_template, request, session, url_for

from app import app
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


# ---------------------------------------------------------------- Floor plans

PLAN_COLUMNS = (
    "SELECT f.floor_plan_id, f.name, f.beds, f.baths, f.rent, f.description, f.complex_id,"
    "       c.name AS complex_name, c.address, c.commute,"
    "       GROUP_CONCAT(a.name ORDER BY a.amenity_id SEPARATOR ', ') AS amenities"
    " FROM floor_plan f"
    " JOIN complex c ON c.complex_id = f.complex_id"
    " LEFT JOIN floor_plan_amenity fa ON fa.floor_plan_id = f.floor_plan_id"
    " LEFT JOIN amenity a ON a.amenity_id = fa.amenity_id"
)
PLAN_GROUP = (" GROUP BY f.floor_plan_id, f.name, f.beds, f.baths, f.rent, f.description, f.complex_id,"
              " c.name, c.address, c.commute")


def all_amenities():
    return query("SELECT amenity_id, name FROM amenity ORDER BY amenity_id")


def parse_rent(raw):
    """Return (rent, error). Rent is per person per month, $200.00 to $2,500.00."""
    raw = (raw or '').strip().lstrip('$').replace(',', '')
    if not raw:
        return None, "Please enter the rent per person."
    try:
        rent = Decimal(raw)
    except InvalidOperation:
        return None, "Rent must be a number, like 650 or 812.50."
    if not rent.is_finite():
        return None, "Rent must be a number, like 650 or 812.50."
    if rent < 200 or rent > 2500:
        return None, "Rent must be between $200 and $2,500 per person per month."
    if rent != rent.quantize(Decimal('0.01')):
        return None, "Rent can have at most two decimal places."
    return rent.quantize(Decimal('0.01')), None


def parse_beds(raw):
    raw = (raw or '').strip()
    if raw.isdigit() and 1 <= int(raw) <= 6:
        return int(raw), None
    return None, "Beds must be a whole number from 1 to 6."


def parse_baths(raw):
    error = "Baths must be from 1 to 6, in half steps (1, 1.5, 2 ...)."
    try:
        value = Decimal((raw or '').strip())
    except InvalidOperation:
        return None, error
    if not value.is_finite() or value < 1 or value > 6 or (value * 2) != (value * 2).to_integral_value():
        return None, error
    return value.quantize(Decimal('0.1')), None


def validate_floor_plan(form, floor_plan_id=None):
    errors = []
    if not form['name']:
        errors.append("Please enter a name for the Floor plan.")
    elif len(form['name']) > 100:
        errors.append("Floor plan names must be 100 characters or fewer.")
    cx = None
    if form['complex_id'].isdigit():
        cx = query_one("SELECT * FROM complex WHERE complex_id = %s", (int(form['complex_id']),))
    if cx is None:
        errors.append("Please choose a Complex.")
    beds, e = parse_beds(form['beds'])
    errors += [e] if e else []
    baths_value, e = parse_baths(form['baths'])
    errors += [e] if e else []
    rent, e = parse_rent(form['rent'])
    errors += [e] if e else []
    if not form['description']:
        errors.append("Please enter a description: what is included, the lease length, anything notable.")
    elif len(form['description']) > 500:
        errors.append("Descriptions must be 500 characters or fewer.")
    if cx and form['name'] and query_one(
            "SELECT floor_plan_id FROM floor_plan WHERE complex_id = %s AND name = %s AND floor_plan_id <> %s",
            (cx['complex_id'], form['name'], floor_plan_id or 0)):
        errors.append(f"{cx['name']} already has a Floor plan called \"{form['name']}\".")
    return errors, {'beds': beds, 'baths': baths_value, 'rent': rent}


@app.route('/floor-plans')
def floor_plans():
    rows = query(PLAN_COLUMNS + PLAN_GROUP + " ORDER BY c.name, f.rent")
    return render_template('floor_plans.html', plans=rows)


def floor_plan_form(plan=None):
    fields = ('name', 'complex_id', 'beds', 'baths', 'rent', 'description')
    if plan:
        form = {'name': plan['name'], 'complex_id': str(plan['complex_id']), 'beds': str(plan['beds']),
                'baths': f"{plan['baths']:g}", 'rent': f"{plan['rent']:.2f}", 'description': plan['description'],
                'amenities': [str(r['amenity_id']) for r in query(
                    "SELECT amenity_id FROM floor_plan_amenity WHERE floor_plan_id = %s", (plan['floor_plan_id'],))]}
    else:
        form = {f: '' for f in fields}
        form.update({'complex_id': request.args.get('complex_id', ''), 'amenities': []})
    amenities = all_amenities()
    if request.method == 'POST':
        form = {f: request.form.get(f, '').strip() for f in fields}
        form['amenities'] = request.form.getlist('amenities')
        errors, parsed = validate_floor_plan(form, plan['floor_plan_id'] if plan else None)
        if not errors:
            valid = {a['amenity_id'] for a in amenities}
            amenity_ids = sorted({int(a) for a in form['amenities'] if a.isdigit() and int(a) in valid})
            values = (int(form['complex_id']), form['name'], parsed['beds'], parsed['baths'],
                      parsed['rent'], form['description'])
            try:
                with transaction():
                    if plan:
                        plan_id = plan['floor_plan_id']
                        execute("UPDATE floor_plan SET complex_id = %s, name = %s, beds = %s, baths = %s,"
                                " rent = %s, description = %s WHERE floor_plan_id = %s", values + (plan_id,))
                        execute("DELETE FROM floor_plan_amenity WHERE floor_plan_id = %s", (plan_id,))
                    else:
                        plan_id = execute("INSERT INTO floor_plan (complex_id, name, beds, baths, rent, description)"
                                          " VALUES (%s, %s, %s, %s, %s, %s)", values)
                    for amenity_id in amenity_ids:
                        execute("INSERT INTO floor_plan_amenity (floor_plan_id, amenity_id) VALUES (%s, %s)",
                                (plan_id, amenity_id))
            except pymysql.err.IntegrityError:
                errors = ["That Complex already has a Floor plan with this name."]
        if not errors:
            flash(f"Saved {form['name']}.", 'success')
            return redirect(url_for('complex_detail', complex_id=int(form['complex_id'])))
        for e in errors:
            flash(e, 'error')
    complexes_list = query("SELECT complex_id, name FROM complex ORDER BY name")
    return render_template('floor_plan_form.html', form=form, plan=plan, amenities=amenities,
                           complexes=complexes_list)


@app.route('/floor-plans/new', methods=['GET', 'POST'])
def floor_plan_new():
    return floor_plan_form()


@app.route('/floor-plans/<int:floor_plan_id>/edit', methods=['GET', 'POST'])
def floor_plan_edit(floor_plan_id):
    return floor_plan_form(get_or_404("SELECT * FROM floor_plan WHERE floor_plan_id = %s", (floor_plan_id,)))


@app.route('/floor-plans/<int:floor_plan_id>/delete', methods=['POST'])
def floor_plan_delete(floor_plan_id):
    plan = get_or_404("SELECT * FROM floor_plan WHERE floor_plan_id = %s", (floor_plan_id,))
    execute("DELETE FROM floor_plan WHERE floor_plan_id = %s", (floor_plan_id,))  # Amenity links and Swipes cascade
    flash(f"Deleted {plan['name']} and every Swipe on it.", 'success')
    return redirect(url_for('complex_detail', complex_id=plan['complex_id']))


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
