# -*- encoding: utf-8 -*-
"""Hokie House Swiper routes."""

from decimal import Decimal, InvalidOperation
from functools import wraps

import pymysql

from flask import abort, flash, g, redirect, render_template, request, session, url_for

from app import app
from app.db import execute, query, query_one, transaction


# The phone's bottom tab bar. More holds the Catalog and Students.
TABS = [('deck', 'Deck'), ('shortlist', 'Shortlist'), ('match', 'Match'), ('more', 'More')]
MORE = [('complexes', 'Complexes'), ('floor_plans', 'Floor plans'), ('students', 'Students')]
# Which section each screen belongs to, by endpoint prefix. Checked in order.
SECTION_OF = [('deck', 'deck'), ('swipe', 'deck'), ('reset', 'deck'), ('shortlist', 'shortlist'),
              ('match', 'match'), ('complex', 'complexes'), ('floor_plan', 'floor_plans'),
              ('student', 'students'), ('more', 'more'), ('settings', 'more')]
# Appearance choices, kept in a cookie for a year. System follows the device.
THEMES = [('light', 'Light'), ('dark', 'Dark'), ('system', 'System')]
THEME_COOKIE = 'theme'


def active_section(endpoint):
    return next((section for prefix, section in SECTION_OF if (endpoint or '').startswith(prefix)), None)


@app.context_processor
def inject_navigation():
    return {
        'tabs': TABS,
        'more_links': MORE,
        'active_section': active_section(request.endpoint),
        'all_students': query("SELECT student_id, display_name FROM student ORDER BY display_name"),
        'current_student': current_student(),
        'theme': current_theme(),
    }


def current_theme():
    theme = request.cookies.get(THEME_COOKIE)
    return theme if theme in dict(THEMES) else 'system'


@app.route('/more')
def more():
    return render_template('more.html')


@app.route('/settings')
def settings():
    return render_template('settings.html', themes=THEMES)


@app.route('/settings/appearance', methods=['POST'])
def settings_appearance():
    resp = redirect(url_for('settings'))
    theme = request.form.get('theme')
    if theme in dict(THEMES):
        resp.set_cookie(THEME_COOKIE, theme, max_age=365 * 24 * 3600, samesite='Lax')
    else:
        flash("Choose Light, Dark or System.", 'error')
    return resp


# ---------------------------------------------------------------- Current Student

def current_student():
    """The Student swiping in this browser session.

    With none chosen (a first visit, or the chosen Student was deleted), the first
    Student by name is picked automatically, so the app opens straight onto the deck.
    None only when there are no Students at all."""
    student_id = session.get('student_id')
    cached = g.get('current_student')
    if cached is None or cached[0] != student_id:
        student = None
        if student_id is not None:
            student = query_one("SELECT * FROM student WHERE student_id = %s", (student_id,))
        if student is None:
            student = query_one("SELECT * FROM student ORDER BY display_name, student_id LIMIT 1")
            if student:
                session['student_id'] = student['student_id']
            else:
                session.pop('student_id', None)
        cached = g.current_student = (session.get('student_id'), student)
    return cached[1]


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
    student = current_student()
    mine, likes, roommates = None, [], []
    if student:
        mine = student_stats(student['student_id'])
        roommates = query(
            "SELECT s.student_id, s.display_name, COUNT(mine.floor_plan_id) AS in_common"
            " FROM student s LEFT JOIN swipe theirs ON theirs.student_id = s.student_id AND theirs.verdict = 'Like'"
            " LEFT JOIN swipe mine ON mine.floor_plan_id = theirs.floor_plan_id AND mine.student_id = %s"
            "      AND mine.verdict = 'Like'"
            " WHERE s.student_id <> %s GROUP BY s.student_id, s.display_name"
            " ORDER BY in_common DESC, s.display_name", (student['student_id'], student['student_id']))
        likes = query(PLAN_COLUMNS + " JOIN swipe w ON w.floor_plan_id = f.floor_plan_id"
                      " WHERE w.student_id = %s AND w.verdict = 'Like'" + PLAN_GROUP + " ORDER BY f.rent, c.name, f.name"
                      " LIMIT 4", (student['student_id'],))
    cheapest = query(PLAN_COLUMNS + PLAN_GROUP + " ORDER BY f.rent, c.name, f.name LIMIT 4")
    commutes = query("SELECT c.commute, COUNT(f.floor_plan_id) AS plans, MIN(f.rent) AS from_rent"
                     " FROM complex c JOIN floor_plan f ON f.complex_id = c.complex_id"
                     " GROUP BY c.commute ORDER BY FIELD(c.commute, 'Walk to campus', 'Bus route', 'Car needed')")
    return render_template('index.html', counts=counts, mine=mine, likes=likes, cheapest=cheapest, roommates=roommates,
                           commutes=commutes, most=max((c['plans'] for c in commutes), default=1))


def student_stats(student_id):
    """Swiped, Liked and roommate-match counts for one Student."""
    return query_one(
        "SELECT (SELECT COUNT(*) FROM floor_plan) AS total,"
        "       (SELECT COUNT(*) FROM swipe WHERE student_id = %s) AS swiped,"
        "       (SELECT COUNT(*) FROM swipe WHERE student_id = %s AND verdict = 'Like') AS likes,"
        "       (SELECT COUNT(DISTINCT theirs.student_id) FROM swipe mine JOIN swipe theirs"
        "          ON theirs.floor_plan_id = mine.floor_plan_id AND theirs.student_id <> mine.student_id"
        "         WHERE mine.student_id = %s AND mine.verdict = 'Like' AND theirs.verdict = 'Like') AS roommates",
        (student_id, student_id, student_id))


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
    plans = {}
    for p in query("SELECT floor_plan_id, complex_id, name, beds, baths, rent FROM floor_plan ORDER BY rent"):
        plans.setdefault(p['complex_id'], []).append(p)
    return render_template('complexes.html', complexes=rows, plans=plans)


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


# ---------------------------------------------------------------- Deck

VERDICTS = ('Like', 'Pass')


def read_deck_filters(source):
    """The deck's filters from a query string or form. Anything invalid is ignored."""
    valid = {a['amenity_id'] for a in all_amenities()}
    amenity = sorted({int(a) for a in source.getlist('amenity') if a.isdigit() and int(a) in valid})
    commute = source.get('commute', '')
    max_rent = source.get('max_rent', '').strip()
    beds = source.get('beds', '').strip()
    return {
        'amenity': amenity,
        'commute': commute if commute in COMMUTES else '',
        # Whole dollars only; anything else is ignored rather than refused.
        'max_rent': int(max_rent) if max_rent.isdigit() and int(max_rent) > 0 else None,
        'beds': int(beds) if beds.isdigit() and 1 <= int(beds) <= 6 else None,
    }


def filters_active(filters):
    return any(filters.values())


def filter_args(filters):
    """The filters as url_for arguments, leaving out the empty ones."""
    return {k: v for k, v in filters.items() if v}


def unswiped_plan_sql(student_id, filters):
    where = [" NOT EXISTS (SELECT 1 FROM swipe w WHERE w.floor_plan_id = f.floor_plan_id AND w.student_id = %s)"]
    args = [student_id]
    if filters.get('amenity'):
        marks = ', '.join(['%s'] * len(filters['amenity']))
        # Only Floor plans that offer every selected Amenity.
        where.append(f" f.floor_plan_id IN (SELECT floor_plan_id FROM floor_plan_amenity WHERE amenity_id IN ({marks})"
                     f" GROUP BY floor_plan_id HAVING COUNT(DISTINCT amenity_id) = %s)")
        args += filters['amenity'] + [len(filters['amenity'])]
    if filters.get('commute'):
        where.append(" c.commute = %s")
        args.append(filters['commute'])
    if filters.get('max_rent'):
        where.append(" f.rent <= %s")
        args.append(filters['max_rent'])
    if filters.get('beds'):
        where.append(" f.beds = %s")
        args.append(filters['beds'])
    return " WHERE" + " AND".join(where), args


@app.route('/deck')
@requires_student
def deck():
    student_id = current_student()['student_id']
    filters = read_deck_filters(request.args)
    where, args = unswiped_plan_sql(student_id, filters)
    plan = query_one(PLAN_COLUMNS + where + PLAN_GROUP + " ORDER BY RAND() LIMIT 1", args)
    filtered_out = False
    if plan is None and filters_active(filters):
        where, args = unswiped_plan_sql(student_id, {})
        filtered_out = query_one("SELECT COUNT(*) AS n FROM floor_plan f JOIN complex c"
                                 " ON c.complex_id = f.complex_id" + where, args)['n'] > 0
    progress = student_stats(student_id)
    liked_by_commute = query("SELECT c.commute, COUNT(*) AS n FROM swipe w"
                             " JOIN floor_plan f ON f.floor_plan_id = w.floor_plan_id"
                             " JOIN complex c ON c.complex_id = f.complex_id"
                             " WHERE w.student_id = %s AND w.verdict = 'Like' GROUP BY c.commute", (student_id,))
    liked_by_commute = {r['commute']: r['n'] for r in liked_by_commute}
    top_likes = query(PLAN_COLUMNS + " JOIN swipe w ON w.floor_plan_id = f.floor_plan_id"
                      " WHERE w.student_id = %s AND w.verdict = 'Like'" + PLAN_GROUP + " ORDER BY f.rent, c.name, f.name"
                      " LIMIT 3", (student_id,))
    return render_template('deck.html', plan=plan, filters=filters, filtered_out=filtered_out,
                           amenities=all_amenities(), commutes=COMMUTES, progress=progress, top_likes=top_likes,
                           liked_by_commute=liked_by_commute)


@app.route('/deck/swipe', methods=['POST'])
def swipe():
    student = current_student()
    if student is None:
        flash("Add a Student before swiping.", 'error')
        return redirect(url_for('deck'))
    verdict = request.form.get('verdict')
    if verdict not in VERDICTS:
        abort(400)
    plan = get_or_404("SELECT floor_plan_id FROM floor_plan WHERE floor_plan_id = %s",
                      (request.form.get('floor_plan_id', type=int),))
    execute("INSERT INTO swipe (student_id, floor_plan_id, verdict) VALUES (%s, %s, %s)"
            " ON DUPLICATE KEY UPDATE verdict = VALUES(verdict)",
            (student['student_id'], plan['floor_plan_id'], verdict))
    return redirect(url_for('deck', **filter_args(read_deck_filters(request.form))))


@app.route('/deck/reset', methods=['POST'])
@requires_student
def reset_swipes():
    """Delete the current Student's Passes only; their Likes stay on the Shortlist."""
    student_id = current_student()['student_id']
    passes = query_one("SELECT COUNT(*) AS n FROM swipe WHERE student_id = %s AND verdict = 'Pass'",
                       (student_id,))['n']
    if not passes:
        flash("You have no Passes to reset.", 'info')
        return redirect(url_for('deck'))
    execute("DELETE FROM swipe WHERE student_id = %s AND verdict = 'Pass'", (student_id,))
    flash(f"Reset {passes} Passes. Those Floor plans are back in your deck; your Likes are still on your Shortlist.",
          'success')
    return redirect(url_for('deck'))


# ---------------------------------------------------------------- Shortlist

CHEAPEST_FIRST = " ORDER BY f.rent, c.name, f.name"


@app.route('/shortlist')
@requires_student
def shortlist():
    plans = query(PLAN_COLUMNS + " JOIN swipe w ON w.floor_plan_id = f.floor_plan_id"
                  " WHERE w.student_id = %s AND w.verdict = 'Like'" + PLAN_GROUP + CHEAPEST_FIRST,
                  (current_student()['student_id'],))
    return render_template('shortlist.html', plans=plans)


def my_like_or_404(floor_plan_id):
    """The current Student's Like on this plan; anything else is not on their Shortlist."""
    student = current_student()
    if student is None:
        abort(404)
    return get_or_404("SELECT w.student_id, w.floor_plan_id, f.name, c.name AS complex_name FROM swipe w"
                      " JOIN floor_plan f ON f.floor_plan_id = w.floor_plan_id"
                      " JOIN complex c ON c.complex_id = f.complex_id"
                      " WHERE w.student_id = %s AND w.floor_plan_id = %s AND w.verdict = 'Like'",
                      (student['student_id'], floor_plan_id))


@app.route('/shortlist/<int:floor_plan_id>/pass', methods=['POST'])
def shortlist_pass(floor_plan_id):
    like = my_like_or_404(floor_plan_id)
    execute("UPDATE swipe SET verdict = 'Pass' WHERE student_id = %s AND floor_plan_id = %s",
            (like['student_id'], floor_plan_id))
    flash(f"Moved {like['complex_name']} {like['name']} to your Passes.", 'success')
    return redirect(url_for('shortlist'))


@app.route('/shortlist/<int:floor_plan_id>/undo', methods=['POST'])
def shortlist_undo(floor_plan_id):
    like = my_like_or_404(floor_plan_id)
    execute("DELETE FROM swipe WHERE student_id = %s AND floor_plan_id = %s",
            (like['student_id'], floor_plan_id))
    flash(f"{like['complex_name']} {like['name']} is back in your deck.", 'success')
    return redirect(url_for('shortlist'))


# ---------------------------------------------------------------- Roommate match

@app.route('/match')
@requires_student
def match():
    me = current_student()
    others = query("SELECT student_id, display_name FROM student WHERE student_id <> %s ORDER BY display_name",
                   (me['student_id'],))
    other, plans = None, []
    other_id = request.args.get('with', type=int)
    if other_id == me['student_id']:
        flash("Choose another Student. A Roommate match compares two people.", 'error')
        return redirect(url_for('match'))
    if other_id is not None:
        other = get_or_404("SELECT student_id, display_name FROM student WHERE student_id = %s", (other_id,))
        plans = query(PLAN_COLUMNS +
                      " JOIN swipe mine ON mine.floor_plan_id = f.floor_plan_id"
                      " AND mine.student_id = %s AND mine.verdict = 'Like'"
                      " JOIN swipe theirs ON theirs.floor_plan_id = f.floor_plan_id"
                      " AND theirs.student_id = %s AND theirs.verdict = 'Like'"
                      + PLAN_GROUP + CHEAPEST_FIRST, (me['student_id'], other_id))
    return render_template('match.html', others=others, other=other, plans=plans)


# ---------------------------------------------------------------- Floor plan drawings

PLAN_W, PLAN_H, WALL = 240, 150, 4


def _row(units, y, h):
    """Lay out (kind, label, weight) units left to right across the full width."""
    total = sum(weight for _, _, weight in units) or 1
    x, rooms = WALL, []
    inner = PLAN_W - 2 * WALL
    for kind, label, weight in units:
        w = inner * weight / total
        rooms.append({'kind': kind, 'label': label, 'x': round(x, 1), 'y': y, 'w': round(w, 1), 'h': h})
        x += w
    return rooms


@app.template_global()
def plan_rooms(beds, baths):
    """A schematic floor plan drawn from beds and baths: bedrooms on the top and bottom rows,
    the baths beside the bottom bedrooms, and the living room through the middle."""
    beds = int(beds)
    full = int(Decimal(baths))
    half = Decimal(baths) - full >= Decimal('0.5')
    top_beds = (beds + 1) // 2
    bottom_beds = beds - top_beds
    numbered = iter(range(1, beds + 1))
    top = [('bed', f"Bed {next(numbered)}", 1) for _ in range(top_beds)]
    bottom = [('bed', f"Bed {next(numbered)}", 1) for _ in range(bottom_beds)]
    bottom += [('bath', 'Bath', 0.55) for _ in range(full)]
    if half:
        bottom.append(('bath half', '½', 0.35))
    if not bottom_beds:
        bottom.insert(0, ('kitchen', 'Kitchen', 1))
    row_h = 52
    mid_h = PLAN_H - 2 * WALL - 2 * row_h
    rooms = _row(top, WALL, row_h)
    rooms += _row([('living', 'Living', 1)], WALL + row_h, mid_h)
    rooms += _row(bottom, WALL + row_h + mid_h, row_h)
    return rooms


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
    return f"{Decimal(value).normalize():f}"


@app.errorhandler(404)
def not_found(error):
    return render_template('page-404.html'), 404
