# -*- encoding: utf-8 -*-
"""Hokie House Swiper routes."""

import math
import os
from decimal import Decimal, InvalidOperation
from functools import lru_cache, wraps

import pymysql

from flask import abort, flash, g, redirect, render_template, request, session, url_for

from app import app
from app.db import execute, query, query_one, transaction


# The phone's bottom tab bar. More holds the Catalog and Students.
# Deck sits in the middle of the tabs: it is the main screen.
TABS = [('likes', 'Likes'), ('deck', 'Deck'), ('match', 'Match')]
# Everything else lives in the menu under the current Student's name.
MENU = [('complexes', 'Complexes'), ('floor_plans', 'Floor plans'), ('students', 'Students'), ('settings', 'Settings')]
# Which section each screen belongs to, by endpoint prefix. Checked in order.
SECTION_OF = [('deck', 'deck'), ('swipe', 'deck'), ('reset', 'deck'), ('likes', 'likes'),
              ('match', 'match'), ('group', 'match'), ('complex', 'complexes'), ('floor_plan', 'floor_plans'),
              ('student', 'students'), ('settings', 'settings')]
# Appearance choices, kept in a cookie for a year. System follows the device.
THEMES = [('light', 'Light'), ('dark', 'Dark'), ('system', 'System')]
THEME_COOKIE = 'theme'


def active_section(endpoint):
    return next((section for prefix, section in SECTION_OF if (endpoint or '').startswith(prefix)), None)


@app.template_global()
def asset(path):
    """A static file's URL stamped with when it last changed, so browsers fetch a new copy after an edit."""
    try:
        stamp = int(os.path.getmtime(os.path.join(app.static_folder, path)))
    except OSError:
        stamp = 0
    return url_for('static', filename=path, v=stamp)


@app.context_processor
def inject_navigation():
    return {
        'tabs': TABS,
        'menu_links': MENU,
        'active_section': active_section(request.endpoint),
        'all_students': query("SELECT student_id, display_name FROM student ORDER BY display_name"),
        'current_student': current_student(),
        'theme': current_theme(),
    }


def current_theme():
    theme = request.cookies.get(THEME_COOKIE)
    return theme if theme in dict(THEMES) else 'system'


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
                      " LIMIT 3", (student['student_id'],))
    cheapest = query(PLAN_COLUMNS + PLAN_GROUP + " ORDER BY f.rent, c.name, f.name LIMIT 3")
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
HOME_TYPES = ('Apartment', 'Townhouse', 'House', 'Duplex')


# The middle of campus: distances are measured from the Drillfield, as the crow flies.
CAMPUS = {'name': 'the Drillfield', 'lat': 37.2273, 'lng': -80.4224}


def miles_between(lat1, lng1, lat2, lng2):
    """Straight-line miles between two points (haversine)."""
    p1, p2 = math.radians(float(lat1)), math.radians(float(lat2))
    dp, dl = p2 - p1, math.radians(float(lng2) - float(lng1))
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 3958.8 * math.asin(math.sqrt(h))


def miles_to_campus(lat, lng):
    """Straight-line miles from the Drillfield, or None for a place with no coordinates."""
    if lat is None or lng is None:
        return None
    return miles_between(CAMPUS['lat'], CAMPUS['lng'], lat, lng)


STOP_RADIUS_MILES = 0.5     # about a ten-minute walk
WALK_METRES_PER_MIN = 80


def nearest_stops(lat, lng, stops, limit=3):
    """The bus stops closest to a place, within half a mile, with their walk in metres and minutes."""
    found = []
    for st in stops:
        d = miles_between(lat, lng, st['lat'], st['lng'])
        if d <= STOP_RADIUS_MILES:
            metres = round(d * 1609.34)
            found.append({'name': st['name'], 'lat': float(st['lat']), 'lng': float(st['lng']),
                          'metres': metres, 'minutes': max(1, round(metres / WALK_METRES_PER_MIN))})
    return sorted(found, key=lambda x: x['metres'])[:limit]


@app.template_filter('distance')
def distance(place):
    """'0.4 mi' for anything with lat and lng, else ''."""
    d = miles_to_campus(place.get('lat'), place.get('lng'))
    return '' if d is None else f"{d:.1f} mi"


TRAVEL_MODES = {'Walk to campus': 'walking', 'Bus route': 'transit', 'Car needed': 'driving'}


@app.template_filter('directions')
def directions(place):
    """A Google Maps link with directions from wherever you are to the place, by its Commute; '' if unmapped."""
    if place.get('lat') is None or place.get('lng') is None:
        return ''
    return ("https://www.google.com/maps/dir/?api=1&destination="
            f"{float(place['lat']):.6f},{float(place['lng']):.6f}"
            f"&travelmode={TRAVEL_MODES.get(place.get('commute'), 'walking')}")


def read_coordinate(raw, low, high):
    """A latitude or longitude from the form: a number in range, None when blank, False when invalid."""
    if raw == '':
        return None
    try:
        value = float(raw)
    except ValueError:
        return False
    return round(value, 6) if low <= value <= high else False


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
    if form['home_type'] not in HOME_TYPES:
        errors.append("Please choose a type: Apartment, Townhouse, House or Duplex.")
    lat, lng = read_coordinate(form['lat'], -90, 90), read_coordinate(form['lng'], -180, 180)
    if lat is False or lng is False:
        errors.append("Latitude must be between -90 and 90 and longitude between -180 and 180, or leave both blank.")
    elif (lat is None) != (lng is None):
        errors.append("Enter both latitude and longitude, or leave both blank.")
    return errors


@app.route('/complexes')
def complexes():
    rows = query(
        "SELECT c.complex_id, c.name, c.address, c.commute, c.home_type, c.lat, c.lng, COUNT(f.floor_plan_id) AS plan_count,"
        "       MIN(f.rent) AS from_rent"
        " FROM complex c LEFT JOIN floor_plan f ON f.complex_id = c.complex_id"
        " GROUP BY c.complex_id, c.name, c.address, c.commute, c.home_type, c.lat, c.lng"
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
    fields = ('name', 'address', 'commute', 'home_type', 'lat', 'lng')
    form = {k: ('' if cx[k] is None else cx[k]) if cx else '' for k in fields}
    if request.method == 'POST':
        form = {k: request.form.get(k, '').strip() for k in fields}
        errors = validate_complex(form)
        if not errors:
            values = tuple(form[k] for k in fields[:4]) + (read_coordinate(form['lat'], -90, 90),
                                                           read_coordinate(form['lng'], -180, 180))
            if cx:
                execute("UPDATE complex SET name = %s, address = %s, commute = %s, home_type = %s, lat = %s, lng = %s"
                        " WHERE complex_id = %s", values + (cx['complex_id'],))
                complex_id = cx['complex_id']
            else:
                complex_id = execute("INSERT INTO complex (name, address, commute, home_type, lat, lng)"
                                     " VALUES (%s, %s, %s, %s, %s, %s)", values)
            flash(f"Saved {form['name']}.", 'success')
            return redirect(url_for('complex_detail', complex_id=complex_id))
        for e in errors:
            flash(e, 'error')
    return render_template('complex_form.html', form=form, complex=cx, commutes=COMMUTES, home_types=HOME_TYPES)


@app.route('/map')
def map_view():
    """Every Complex on a map around campus, and as a list nearest first."""
    rows = query(
        "SELECT c.complex_id, c.name, c.address, c.commute, c.home_type, c.lat, c.lng,"
        "       COUNT(f.floor_plan_id) AS plan_count, MIN(f.rent) AS from_rent"
        " FROM complex c LEFT JOIN floor_plan f ON f.complex_id = c.complex_id"
        " GROUP BY c.complex_id, c.name, c.address, c.commute, c.home_type, c.lat, c.lng")
    for r in rows:
        r['miles'] = miles_to_campus(r['lat'], r['lng'])
    mapped = sorted((r for r in rows if r['miles'] is not None), key=lambda r: (r['miles'], r['name']))
    unmapped = sorted((r for r in rows if r['miles'] is None), key=lambda r: r['name'])
    stops = query("SELECT name, lat, lng FROM bus_stop")
    points = [{'id': r['complex_id'], 'name': r['name'], 'lat': float(r['lat']), 'lng': float(r['lng']),
               'stops': nearest_stops(r['lat'], r['lng'], stops),
               'commute': r['commute'], 'type': r['home_type'], 'miles': round(r['miles'], 1),
               'plans': r['plan_count'], 'from': money(r['from_rent']) if r['from_rent'] is not None else None,
               'url': url_for('complex_detail', complex_id=r['complex_id']), 'directions': directions(r)} for r in mapped]
    focus = request.args.get('focus', type=int)
    back = request.args.get('from')
    back = {'likes': ('likes', 'Likes'), 'deck': ('deck', 'Deck'), 'match': ('match', 'Match'),
            'group': ('group', 'House hunt'), 'home': ('index', 'Home'), 'floor_plans': ('floor_plans', 'Floor plans'),
            'complexes': ('complexes', 'Complexes')}.get(back)
    return render_template('map.html', mapped=mapped, unmapped=unmapped, points=points, campus=CAMPUS,
                           focus=focus, focused=next((p for p in points if p['id'] == focus), None), back=back)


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
    "       c.name AS complex_name, c.address, c.commute, c.home_type, c.lat, c.lng,"
    "       GROUP_CONCAT(a.name ORDER BY a.amenity_id SEPARATOR ', ') AS amenities"
    " FROM floor_plan f"
    " JOIN complex c ON c.complex_id = f.complex_id"
    " LEFT JOIN floor_plan_amenity fa ON fa.floor_plan_id = f.floor_plan_id"
    " LEFT JOIN amenity a ON a.amenity_id = fa.amenity_id"
)
PLAN_GROUP = (" GROUP BY f.floor_plan_id, f.name, f.beds, f.baths, f.rent, f.description, f.complex_id,"
              " c.name, c.address, c.commute, c.home_type, c.lat, c.lng")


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
    home_type = source.get('home_type', '')
    max_rent = source.get('max_rent', '').strip()
    beds = source.get('beds', '').strip()
    return {
        'amenity': amenity,
        'commute': commute if commute in COMMUTES else '',
        'home_type': home_type if home_type in HOME_TYPES else '',
        # Whole dollars only; anything else is ignored rather than refused.
        'max_rent': int(max_rent) if max_rent.isdigit() and int(max_rent) > 0 else None,
        'beds': int(beds) if beds.isdigit() and 1 <= int(beds) <= 6 else None,
        # Fit my House hunt: enough bedrooms for everyone, within the lowest budget.
        'group': 1 if source.get('group') == '1' else 0,
    }


def filters_active(filters):
    return any(filters.values())


def filter_args(filters):
    """The filters as url_for arguments, leaving out the empty ones."""
    return {k: v for k, v in filters.items() if v}


def unswiped_plan_sql(student_id, filters, fit=None):
    """WHERE clause for the Student's unswiped plans; fit is a House hunt's {'size', 'budget'}."""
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
    if filters.get('home_type'):
        where.append(" c.home_type = %s")
        args.append(filters['home_type'])
    if filters.get('max_rent'):
        where.append(" f.rent <= %s")
        args.append(filters['max_rent'])
    if filters.get('beds'):
        where.append(" f.beds = %s")
        args.append(filters['beds'])
    if fit:
        where.append(" f.beds >= %s")
        args.append(fit['size'])
        if fit['budget'] is not None:
            where.append(" f.rent <= %s")
            args.append(fit['budget'])
    return " WHERE" + " AND".join(where), args


@app.route('/deck')
@requires_student
def deck():
    student_id = current_student()['student_id']
    filters = read_deck_filters(request.args)
    hunt = my_hunt(student_id)
    fit = hunt_fit(hunt) if hunt and filters['group'] else None
    if not fit:
        filters['group'] = 0
    where, args = unswiped_plan_sql(student_id, filters, fit)
    # For a group, places with exactly one bedroom each come first.
    order = " ORDER BY f.beds = %s DESC, RAND() LIMIT 1" if fit else " ORDER BY RAND() LIMIT 1"
    plan = query_one(PLAN_COLUMNS + where + PLAN_GROUP + order, args + ([fit['size']] if fit else []))
    filtered_out = False
    if plan is None and filters_active(filters):
        where, args = unswiped_plan_sql(student_id, {})
        filtered_out = query_one("SELECT COUNT(*) AS n FROM floor_plan f JOIN complex c"
                                 " ON c.complex_id = f.complex_id" + where, args)['n'] > 0
    return render_template('deck.html', plan=plan, filters=filters, filtered_out=filtered_out,
                           amenities=all_amenities(), commutes=COMMUTES, home_types=HOME_TYPES, hunt=hunt)


def flash_match(student, plan):
    """A Like that a roommate already Liked is a match: say so, with a way to see it."""
    others = query("SELECT s.student_id, s.display_name FROM swipe w JOIN student s ON s.student_id = w.student_id"
                   " WHERE w.floor_plan_id = %s AND w.verdict = 'Like' AND w.student_id <> %s"
                   " ORDER BY s.display_name", (plan['floor_plan_id'], student['student_id']))
    if not others:
        return
    names = [o['display_name'] for o in others]
    flash({'with': others[0]['student_id'],
           'names': names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1],
           'initials': [(o['student_id'] % 5, o['display_name'][:1]) for o in others[:3]],
           'plan': f"{plan['complex_name']} {plan['name']}"}, 'match')


@app.route('/deck/swipe', methods=['POST'])
def swipe():
    student = current_student()
    if student is None:
        flash("Add a Student before swiping.", 'error')
        return redirect(url_for('deck'))
    verdict = request.form.get('verdict')
    if verdict not in VERDICTS:
        abort(400)
    plan = get_or_404("SELECT f.floor_plan_id, f.name, c.name AS complex_name FROM floor_plan f"
                      " JOIN complex c ON c.complex_id = f.complex_id WHERE f.floor_plan_id = %s",
                      (request.form.get('floor_plan_id', type=int),))
    execute("INSERT INTO swipe (student_id, floor_plan_id, verdict) VALUES (%s, %s, %s)"
            " ON DUPLICATE KEY UPDATE verdict = VALUES(verdict)",
            (student['student_id'], plan['floor_plan_id'], verdict))
    if verdict == 'Like':
        flash_match(student, plan)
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
    flash(f"Reset {passes} Passes. Those Floor plans are back in your deck; your Likes are still on your Likes page.",
          'success')
    return redirect(url_for('deck'))


@app.route('/settings/reset', methods=['POST'])
@requires_student
def settings_reset():
    """Delete every Swipe the current Student has made, Likes and Passes, so the whole deck comes back."""
    student = current_student()
    swipes = query_one("SELECT COUNT(*) AS n FROM swipe WHERE student_id = %s", (student['student_id'],))['n']
    if swipes:
        execute("DELETE FROM swipe WHERE student_id = %s", (student['student_id'],))
        flash(f"Started over: cleared {swipes} Swipes for {student['display_name']}. Every Floor plan is back in "
              "the deck.", 'success')
    else:
        flash(f"{student['display_name']} has no Likes or Passes to reset.", 'info')
    return redirect(url_for('settings'))


# ---------------------------------------------------------------- Likes

CHEAPEST_FIRST = " ORDER BY f.rent, c.name, f.name"
# Price order for lists of plans: ?sort=priciest flips it; anything else is cheapest first.
SORTS = {'cheapest': CHEAPEST_FIRST, 'priciest': " ORDER BY f.rent DESC, c.name, f.name"}


def read_sort(source):
    sort = source.get('sort', 'cheapest')
    return sort if sort in SORTS else 'cheapest'


LIKES_VIEWS = {'liked': 'Like', 'passed': 'Pass'}


@app.route('/likes')
@requires_student
def likes():
    """The current Student's Likes, or on the Passed view their Passes, cheapest or priciest first."""
    show = request.args.get('show', 'liked')
    if show not in LIKES_VIEWS:
        show = 'liked'
    sort = read_sort(request.args)
    student_id = current_student()['student_id']
    plans = query(PLAN_COLUMNS + " JOIN swipe w ON w.floor_plan_id = f.floor_plan_id"
                  " WHERE w.student_id = %s AND w.verdict = %s" + PLAN_GROUP + SORTS[sort],
                  (student_id, LIKES_VIEWS[show]))
    counts = {r['verdict']: r['n'] for r in query(
        "SELECT verdict, COUNT(*) AS n FROM swipe WHERE student_id = %s GROUP BY verdict", (student_id,))}
    return render_template('likes.html', plans=plans, show=show, sort=sort,
                           liked=counts.get('Like', 0), passed=counts.get('Pass', 0))


@app.route('/shortlist')
def shortlist():
    """The Shortlist is now Likes."""
    return redirect(url_for('likes'), 301)


def my_swipe_or_404(floor_plan_id, verdict=None):
    """The current Student's Swipe on this plan (with that verdict, if given); otherwise 404."""
    student = current_student()
    if student is None:
        abort(404)
    sql = ("SELECT w.student_id, w.floor_plan_id, w.verdict, f.name, c.name AS complex_name FROM swipe w"
           " JOIN floor_plan f ON f.floor_plan_id = w.floor_plan_id"
           " JOIN complex c ON c.complex_id = f.complex_id"
           " WHERE w.student_id = %s AND w.floor_plan_id = %s")
    args = (student['student_id'], floor_plan_id)
    if verdict:
        sql += " AND w.verdict = %s"
        args += (verdict,)
    return get_or_404(sql, args)


def back_to_likes(verdict):
    """Back to the view the plan was on, keeping its price order."""
    sort = read_sort(request.form)
    args = {'sort': sort} if sort != 'cheapest' else {}
    return redirect(url_for('likes', show='passed', **args) if verdict == 'Pass' else url_for('likes', **args))


@app.route('/likes/<int:floor_plan_id>/pass', methods=['POST'])
def likes_pass(floor_plan_id):
    like = my_swipe_or_404(floor_plan_id, 'Like')
    execute("UPDATE swipe SET verdict = 'Pass' WHERE student_id = %s AND floor_plan_id = %s",
            (like['student_id'], floor_plan_id))
    flash(f"Moved {like['complex_name']} {like['name']} to Passed.", 'success')
    return back_to_likes('Like')


@app.route('/likes/<int:floor_plan_id>/like', methods=['POST'])
def likes_like(floor_plan_id):
    passed = my_swipe_or_404(floor_plan_id, 'Pass')
    execute("UPDATE swipe SET verdict = 'Like' WHERE student_id = %s AND floor_plan_id = %s",
            (passed['student_id'], floor_plan_id))
    flash(f"Moved {passed['complex_name']} {passed['name']} to Liked.", 'success')
    return back_to_likes('Pass')


@app.route('/likes/<int:floor_plan_id>/undo', methods=['POST'])
def likes_undo(floor_plan_id):
    swipe = my_swipe_or_404(floor_plan_id)
    execute("DELETE FROM swipe WHERE student_id = %s AND floor_plan_id = %s",
            (swipe['student_id'], floor_plan_id))
    flash(f"{swipe['complex_name']} {swipe['name']} is back in your deck.", 'success')
    return back_to_likes(swipe['verdict'])


# ---------------------------------------------------------------- Roommate match

@app.route('/match')
@requires_student
def match():
    me = current_student()
    # Every other Student, with how many Floor plans we both Like and the cheapest of them.
    others = query(
        "SELECT s.student_id, s.display_name, COUNT(f.floor_plan_id) AS in_common, MIN(f.rent) AS from_rent"
        " FROM student s"
        " LEFT JOIN swipe theirs ON theirs.student_id = s.student_id AND theirs.verdict = 'Like'"
        "   AND EXISTS (SELECT 1 FROM swipe mine WHERE mine.student_id = %s AND mine.verdict = 'Like'"
        "               AND mine.floor_plan_id = theirs.floor_plan_id)"
        " LEFT JOIN floor_plan f ON f.floor_plan_id = theirs.floor_plan_id"
        " WHERE s.student_id <> %s GROUP BY s.student_id, s.display_name ORDER BY s.display_name",
        (me['student_id'], me['student_id']))
    other, plans = None, []
    sort = read_sort(request.args)
    other_id = request.args.get('with', type=int)
    if other_id == me['student_id']:
        flash("Choose another Student. A Roommate match compares two people.", 'error')
        return redirect(url_for('match'))
    if other_id is None:
        # Open on the roommate we share the most with, so the page is never empty.
        best = max(others, key=lambda o: o['in_common'], default=None)
        if best and best['in_common']:
            other_id = best['student_id']
    if other_id is not None:
        other = next((o for o in others if o['student_id'] == other_id), None)
        if other is None:
            abort(404)
        plans = query(PLAN_COLUMNS +
                      " JOIN swipe mine ON mine.floor_plan_id = f.floor_plan_id"
                      " AND mine.student_id = %s AND mine.verdict = 'Like'"
                      " JOIN swipe theirs ON theirs.floor_plan_id = f.floor_plan_id"
                      " AND theirs.student_id = %s AND theirs.verdict = 'Like'"
                      + PLAN_GROUP + SORTS[sort], (me['student_id'], other_id))
    return render_template('match.html', others=others, other=other, plans=plans, sort=sort)


# ---------------------------------------------------------------- House hunt

def my_hunt(student_id):
    """The House hunt this Student is in, with its members, or None."""
    hunt = query_one("SELECT h.hunt_id, h.name FROM house_hunt h JOIN hunt_member m ON m.hunt_id = h.hunt_id"
                     " WHERE m.student_id = %s", (student_id,))
    if hunt:
        hunt['members'] = query("SELECT s.student_id, s.display_name, m.max_rent FROM hunt_member m"
                                " JOIN student s ON s.student_id = m.student_id WHERE m.hunt_id = %s"
                                " ORDER BY s.display_name", (hunt['hunt_id'],))
    return hunt


def hunt_fit(hunt):
    """What a place needs to fit the group: a bedroom each, and rent within everyone's budget."""
    budgets = [m['max_rent'] for m in hunt['members'] if m['max_rent'] is not None]
    return {'size': len(hunt['members']), 'budget': min(budgets) if budgets else None}


def hunt_verdict(liked, passed, waiting, size):
    """A short label for where the group stands on one place, and its tone."""
    if len(liked) == size:
        return "Everyone Liked", 'yes'
    if not passed:
        return "Waiting on " + join_names(waiting), 'wait'
    if len(passed) == 1:
        return join_names(passed) + " passed", 'one'
    return "Split", 'split'


def join_names(names):
    return names[0] if len(names) == 1 else ', '.join(names[:-1]) + ' and ' + names[-1]


def hunt_shortlist(hunt):
    """Every place anyone in the group Liked, with each member's verdict, best agreed first."""
    members = {m['student_id']: m['display_name'] for m in hunt['members']}
    votes = query("SELECT w.floor_plan_id, w.student_id, w.verdict FROM swipe w"
                  " JOIN hunt_member m ON m.student_id = w.student_id AND m.hunt_id = %s",
                  (hunt['hunt_id'],))
    by_plan = {}
    for v in votes:
        by_plan.setdefault(v['floor_plan_id'], {})[v['student_id']] = v['verdict']
    liked_ids = [pid for pid, vs in by_plan.items() if 'Like' in vs.values()]
    if not liked_ids:
        return []
    marks = ', '.join(['%s'] * len(liked_ids))
    plans = query(PLAN_COLUMNS + f" WHERE f.floor_plan_id IN ({marks})" + PLAN_GROUP, liked_ids)
    size = len(members)
    for p in plans:
        vs = by_plan[p['floor_plan_id']]
        p['liked'] = [members[i] for i in members if vs.get(i) == 'Like']
        p['passed'] = [members[i] for i in members if vs.get(i) == 'Pass']
        p['waiting'] = [members[i] for i in members if i not in vs]
        p['verdict'], p['tone'] = hunt_verdict(p['liked'], p['passed'], p['waiting'], size)
        p['too_small'] = p['beds'] < size
    # Most Likes first; among those, fewest Passes; then cheapest.
    plans.sort(key=lambda p: (-len(p['liked']), len(p['passed']), p['rent'], p['complex_name'], p['name']))
    return plans


def hunt_holdouts(hunt, shortlist):
    """Members who passed on two or more places everyone else Liked: worth a chat, not a block."""
    if len(hunt['members']) < 3:
        return []
    counts = {}
    for p in shortlist:
        if len(p['passed']) == 1 and len(p['liked']) == len(hunt['members']) - 1:
            counts[p['passed'][0]] = counts.get(p['passed'][0], 0) + 1
    return sorted((name, n) for name, n in counts.items() if n >= 2)


def validate_hunt_name(name):
    if not name:
        return "Please give your House hunt a name."
    if len(name) > 50:
        return "House hunt names must be 50 characters or fewer."
    return None


@app.route('/group')
@requires_student
def group():
    me = current_student()
    hunt = my_hunt(me['student_id'])
    if hunt is None:
        free = query("SELECT s.student_id, s.display_name FROM student s"
                     " WHERE s.student_id <> %s AND NOT EXISTS (SELECT 1 FROM hunt_member m WHERE m.student_id = s.student_id)"
                     " ORDER BY s.display_name", (me['student_id'],))
        return render_template('group.html', hunt=None, free=free)
    shortlist = hunt_shortlist(hunt)
    mine = next(m for m in hunt['members'] if m['student_id'] == me['student_id'])
    free = query("SELECT s.student_id, s.display_name FROM student s"
                 " WHERE NOT EXISTS (SELECT 1 FROM hunt_member m WHERE m.student_id = s.student_id)"
                 " ORDER BY s.display_name")
    return render_template('group.html', hunt=hunt, fit=hunt_fit(hunt), shortlist=shortlist, mine=mine,
                           holdouts=hunt_holdouts(hunt, shortlist), free=free)


@app.route('/group', methods=['POST'])
@requires_student
def group_create():
    me = current_student()
    if my_hunt(me['student_id']):
        flash("You're already in a House hunt. Leave it to start another.", 'error')
        return redirect(url_for('group'))
    name = request.form.get('name', '').strip()
    error = validate_hunt_name(name)
    ids = {int(i) for i in request.form.getlist('member') if i.isdigit()} - {me['student_id']}
    if not error and ids:
        marks = ', '.join(['%s'] * len(ids))
        taken = query(f"SELECT s.display_name FROM student s JOIN hunt_member m ON m.student_id = s.student_id"
                      f" WHERE s.student_id IN ({marks})", list(ids))
        found = query_one(f"SELECT COUNT(*) AS n FROM student WHERE student_id IN ({marks})", list(ids))['n']
        if taken:
            error = join_names([t['display_name'] for t in taken]) + " is already in another House hunt."
        elif found != len(ids):
            error = "Please choose roommates from the list."
    if error:
        flash(error, 'error')
        return redirect(url_for('group'))
    with transaction():
        hunt_id = execute("INSERT INTO house_hunt (name) VALUES (%s)", (name,))
        for sid in [me['student_id'], *sorted(ids)]:
            execute("INSERT INTO hunt_member (student_id, hunt_id) VALUES (%s, %s)", (sid, hunt_id))
    flash(f"Started {name}.", 'success')
    return redirect(url_for('group'))


@app.route('/group/add', methods=['POST'])
@requires_student
def group_add():
    hunt = my_hunt(current_student()['student_id'])
    if hunt is None:
        abort(404)
    sid = request.form.get('student_id', type=int)
    student = query_one("SELECT s.student_id, s.display_name, m.hunt_id FROM student s"
                        " LEFT JOIN hunt_member m ON m.student_id = s.student_id WHERE s.student_id = %s", (sid,))
    if student is None:
        flash("Please choose a roommate from the list.", 'error')
    elif student['hunt_id']:
        flash(f"{student['display_name']} is already in a House hunt.", 'error')
    else:
        execute("INSERT INTO hunt_member (student_id, hunt_id) VALUES (%s, %s)", (sid, hunt['hunt_id']))
        flash(f"Added {student['display_name']}.", 'success')
    return redirect(url_for('group'))


@app.route('/group/budget', methods=['POST'])
@requires_student
def group_budget():
    me = current_student()
    if my_hunt(me['student_id']) is None:
        abort(404)
    raw = request.form.get('max_rent', '').strip()
    if raw and not (raw.isdigit() and 0 < int(raw) <= 10000):
        flash("Enter your budget in whole dollars, or leave it blank.", 'error')
        return redirect(url_for('group'))
    execute("UPDATE hunt_member SET max_rent = %s WHERE student_id = %s", (int(raw) if raw else None, me['student_id']))
    flash("Saved your budget. Only you can see it." if raw else "Cleared your budget.", 'success')
    return redirect(url_for('group'))


@app.route('/group/leave', methods=['POST'])
@requires_student
def group_leave():
    me = current_student()
    hunt = my_hunt(me['student_id'])
    if hunt is None:
        abort(404)
    with transaction():
        execute("DELETE FROM hunt_member WHERE student_id = %s", (me['student_id'],))
        execute("DELETE FROM house_hunt WHERE hunt_id = %s AND NOT EXISTS"
                " (SELECT 1 FROM hunt_member WHERE hunt_id = %s)", (hunt['hunt_id'], hunt['hunt_id']))
    flash(f"You left {hunt['name']}.", 'success')
    return redirect(url_for('group'))


@app.route('/group/remove', methods=['POST'])
@requires_student
def group_remove():
    """Take another member out of my House hunt; their Likes stay theirs."""
    me = current_student()
    hunt = my_hunt(me['student_id'])
    if hunt is None:
        abort(404)
    sid = request.form.get('student_id', type=int)
    member = next((m for m in hunt['members'] if m['student_id'] == sid), None)
    if member is None or sid == me['student_id']:
        flash("Please choose someone else in your House hunt.", 'error')
        return redirect(url_for('group'))
    execute("DELETE FROM hunt_member WHERE student_id = %s AND hunt_id = %s", (sid, hunt['hunt_id']))
    flash(f"Removed {member['display_name']} from {hunt['name']}.", 'success')
    return redirect(url_for('group'))


@app.route('/group/delete', methods=['POST'])
@requires_student
def group_delete():
    """Close my House hunt for everyone in it; every member's Likes stay theirs."""
    hunt = my_hunt(current_student()['student_id'])
    if hunt is None:
        abort(404)
    with transaction():
        execute("DELETE FROM hunt_member WHERE hunt_id = %s", (hunt['hunt_id'],))
        execute("DELETE FROM house_hunt WHERE hunt_id = %s", (hunt['hunt_id'],))
    flash(f"Deleted {hunt['name']}.", 'success')
    return redirect(url_for('group'))


# ---------------------------------------------------------------- Floor plan drawings
#
# An architectural-style plan drawn from beds and baths. Bedrooms and baths line the top
# and bottom rows; the living room runs through the middle with the front door on the
# left. Space left over in a row becomes an open kitchen, a dining nook or a washer and
# dryer closet, in that order. All units are SVG user units in a 320 x 220 box.

PLAN_W, PLAN_H = 320, 220
OUT = 6                       # outer wall thickness; floor runs from OUT to W - OUT
INNER_W, INNER_H = PLAN_W - 2 * OUT, PLAN_H - 2 * OUT
WEIGHT = {'bed': 1, 'bath': 0.5, 'bath half': 0.38}
OPEN = {'kitchen', 'dining'}  # rooms with no wall onto the living room


def _r(v):
    return round(v, 1)


def _rect(x, y, w, h):
    return f"M{_r(x)} {_r(y)}h{_r(w)}v{_r(h)}h{_r(-w)}z"


def _ellipse(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    return (f"M{_r(cx - rx)} {_r(cy)}a{_r(rx)} {_r(ry)} 0 1 0 {_r(2 * rx)} 0"
            f"a{_r(rx)} {_r(ry)} 0 1 0 {_r(-2 * rx)} 0")


def _line(x1, y1, x2, y2):
    return f"M{_r(x1)} {_r(y1)}L{_r(x2)} {_r(y2)}"


def _rows(beds, full, half):
    """Split the private rooms between the top and bottom rows, balancing their widths."""
    if beds == 1:
        top = ['bed'] + ['bath'] * full + (['bath half'] if half else [])
        return top, []
    top, bottom = [], []
    for i in range(beds):
        (top if i % 2 == 0 else bottom).append('bed')
    for kind in ['bath'] * full + (['bath half'] if half else []):
        weight = lambda row: sum(WEIGHT[k] for k in row)
        (bottom if weight(bottom) <= weight(top) else top).append(kind)
    return top, bottom


def _furnish_bed(x, y, w, h, against_top):
    """Bed against the outer wall with pillows and a nightstand, closet on the far side."""
    bw, bh = min(0.42 * w, 40), min(0.74 * h, 52)
    bx = x + 6
    by = y + 5 if against_top else y + h - 5 - bh
    head = by if against_top else by + bh
    step = 1 if against_top else -1
    p = [_rect(bx, by, bw, bh)]
    pillow_h = 8
    py = head + step * 3 if against_top else head - 3 - pillow_h
    p.append(_rect(bx + 3, py, bw / 2 - 4.5, pillow_h))
    p.append(_rect(bx + bw / 2 + 1.5, py, bw / 2 - 4.5, pillow_h))
    fold = head + step * bh * 0.38
    p.append(_line(bx, fold, bx + bw, fold))
    ns = 9
    p.append(_rect(bx + bw + 3, by + 2 if against_top else by + bh - 2 - ns, ns, ns))
    cw, ch = 9, min(h * 0.55, 40)
    cy = y + 4 if against_top else y + h - 4 - ch
    p.append(_rect(x + w - 4 - cw, cy, cw, ch))
    rod_x = x + w - 4 - cw / 2
    p.append(_line(rod_x, cy + 2, rod_x, cy + ch - 2))
    return p, (bx + bw + ns + 3 + x + w - 4 - cw) / 2


def _toilet(x, cy, facing_right=True):
    s = 1 if facing_right else -1
    return [_rect(x if facing_right else x - 4, cy - 6, 4, 12), _ellipse(x + s * 10, cy, 6, 5)]


def _furnish_bath(x, y, w, h, against_top, half):
    p = []
    if not half:
        tub_h = 17
        ty = y + 3 if against_top else y + h - 3 - tub_h
        p += [_rect(x + 3, ty, w - 6, tub_h), _rect(x + 6, ty + 3, w - 12, tub_h - 6)]
        mid = y + (tub_h + 3 + h) / 2 if against_top else y + (h - tub_h - 3) / 2
    else:
        mid = y + h / 2
    p += _toilet(x + 2, mid + (6 if against_top else -6))
    sink_y = mid - (12 if against_top else -2)
    p += [_rect(x + w - 11, sink_y, 9, 12), _ellipse(x + w - 6.5, sink_y + 6, 2.5, 3.5)]
    return p, (x + w / 2, mid + (-14 if against_top else 16) if half else mid)


def _counter(x, y, w, h, horizontal):
    """A run of counter with a sink, a four-burner stove and a fridge at one end."""
    p = [_rect(x, y, w, h)]
    if horizontal:
        fridge = min(16, w * 0.22)
        p += [_rect(x, y, fridge, h + 3), _line(x + 2, y + h - 1, x + fridge - 2, y + h - 1)]
        sx = x + fridge + (w - fridge) * 0.3
        p += [_rect(sx, y + 2, 14, h - 4)]
        stove = x + fridge + (w - fridge) * 0.72
        for dx in (-3, 3):
            for dy in (-2.4, 2.4):
                p.append(_ellipse(stove + dx, y + h / 2 + dy, 1.9))
    else:
        fridge = min(16, h * 0.22)
        p += [_rect(x - 3, y, w + 3, fridge), _line(x - 1, y + 2, x - 1, y + fridge - 2)]
        sy = y + fridge + (h - fridge) * 0.3
        p += [_rect(x + 2, sy, w - 4, 14)]
        stove = y + fridge + (h - fridge) * 0.72
        for dx in (-2.4, 2.4):
            for dy in (-3, 3):
                p.append(_ellipse(x + w / 2 + dx, stove + dy, 1.9))
    return p


def _dining(cx, cy, w):
    tw, th = min(w * 0.42, 34), 16
    p = [_rect(cx - tw / 2, cy - th / 2, tw, th)]
    for fx in (0.25, 0.75):
        chx = cx - tw / 2 + tw * fx - 4
        p += [_rect(chx, cy - th / 2 - 7, 8, 5), _rect(chx, cy + th / 2 + 2, 8, 5)]
    return p


def _row_rooms(kinds, y, h, u, fillers, used):
    """Rooms of one row, left to right, then fill what is left over."""
    rooms, x = [], OUT
    for kind in kinds:
        w = WEIGHT[kind] * u
        rooms.append({'kind': kind, 'x': x, 'y': y, 'w': w, 'h': h})
        x += w
    left = OUT + INNER_W - x
    for kind, low, high in fillers:
        if kind in used:
            continue
        if left >= low:
            w = min(left, high)
            rooms.append({'kind': kind, 'x': x, 'y': y, 'w': w, 'h': h})
            used.add(kind)
            x += w
            left -= w
    if left > 0 and rooms:
        # Widen the bedrooms (or else the first room) and shift what follows.
        grow = [r for r in rooms if r['kind'] == 'bed'] or rooms[:1]
        x = OUT
        for r in rooms:
            if r in grow:
                r['w'] += left / len(grow)
            r['x'] = x
            x += r['w']
    return rooms



@lru_cache(maxsize=64)
def _plan_layout(beds, baths):
    used = set()
    full = int(baths)
    half = baths - full >= Decimal('0.5')
    top_kinds, bottom_kinds = _rows(beds, full, half)
    weight = lambda row: sum(WEIGHT[k] for k in row)
    row_h = 74 if not bottom_kinds else 70
    u = min(INNER_W / max(weight(top_kinds), weight(bottom_kinds), 1), 106)
    fillers = [('kitchen', 0.7 * u, 1.3 * u), ('dining', 0.6 * u, 1.3 * u), ('laundry', 26, 0.45 * u)]
    top = _row_rooms(top_kinds, OUT, row_h, u, fillers, used)
    bottom = _row_rooms(bottom_kinds, PLAN_H - OUT - row_h, row_h, u, fillers, used) if bottom_kinds else []
    mid_y = OUT + row_h
    mid_h = (PLAN_H - OUT - row_h if bottom else PLAN_H - OUT) - mid_y
    middle = []
    if 'kitchen' not in used:
        kw = 0.36 * INNER_W
        middle.append({'kind': 'living', 'x': OUT, 'y': mid_y, 'w': INNER_W - kw, 'h': mid_h})
        middle.append({'kind': 'kitchen', 'x': OUT + INNER_W - kw, 'y': mid_y, 'w': kw, 'h': mid_h, 'mid': True})
    else:
        middle.append({'kind': 'living', 'x': OUT, 'y': mid_y, 'w': INNER_W, 'h': mid_h})

    # Number the bedrooms in reading order.
    bed_rooms = [r for r in top + bottom if r['kind'] == 'bed']
    for i, r in enumerate(bed_rooms, 1):
        r['label'] = 'Bedroom' if beds == 1 else f"Bed {i}"
    names = {'bath': 'Bath', 'bath half': '½ Bath', 'living': 'Living', 'kitchen': 'Kitchen',
             'dining': 'Dining', 'laundry': 'W/D'}

    walls, cuts, doors, windows, furniture = [], [], [], [], []
    rooms_out = []

    def window(x1, y1, x2, y2):
        horizontal = y1 == y2
        if horizontal:
            cuts.append(_rect(x1, y1 - OUT / 2 - 1, x2 - x1, OUT + 2))
            windows.append(_rect(x1, y1 - 1.6, x2 - x1, 3.2) + _line(x1, y1, x2, y1))
        else:
            cuts.append(_rect(x1 - OUT / 2 - 1, y1, OUT + 2, y2 - y1))
            windows.append(_rect(x1 - 1.6, y1, 3.2, y2 - y1) + _line(x1, y1, x1, y2))

    for row, against_top in ((top, True), (bottom, False)):
        if not row:
            continue
        y0, h = row[0]['y'], row[0]['h']
        wall_y = y0 + h if against_top else y0          # the wall onto the living room
        outer_y = OUT / 2 if against_top else PLAN_H - OUT / 2
        for i, r in enumerate(row):
            x, w, kind = r['x'], r['w'], r['kind']
            nxt = row[i + 1] if i + 1 < len(row) else None
            if nxt and not (kind in OPEN and nxt['kind'] in OPEN):
                walls.append(_line(x + w, y0, x + w, y0 + h))
            if kind not in OPEN:
                walls.append(_line(x, wall_y, x + w, wall_y))
            label = r.get('label') or names[kind]
            if kind == 'bed':
                p, lx = _furnish_bed(x, y0, w, h, against_top)
                furniture += p
                ly = y0 + h / 2
                ww = min(w * 0.45, 40)
                window(x + w * 0.5 - ww / 2 + 6, outer_y, x + w * 0.5 + ww / 2 + 6, outer_y)
            elif kind.startswith('bath'):
                p, (lx, ly) = _furnish_bath(x, y0, w, h, against_top, kind == 'bath half')
                furniture += p
            elif kind == 'kitchen':
                cy = y0 + 4 if against_top else y0 + h - 4 - 12
                furniture += _counter(x + 4, cy, w - 8, 12, True)
                lx, ly = x + w / 2, y0 + h * (0.62 if against_top else 0.38)
                window(x + w * 0.45, outer_y, x + w * 0.75, outer_y)
            elif kind == 'dining':
                furniture += _dining(x + w / 2, y0 + h * (0.42 if against_top else 0.58), w)
                lx, ly = x + w / 2, y0 + h * (0.86 if against_top else 0.14)
                window(x + w * 0.3, outer_y, x + w * 0.7, outer_y)
            else:  # laundry
                s = min(w / 2 - 3, 13)
                wy = y0 + 4 if against_top else y0 + h - 4 - s
                for k in range(2):
                    bx = x + w / 2 - s - 1 + k * (s + 2)
                    furniture += [_rect(bx, wy, s, s), _ellipse(bx + s / 2, wy + s / 2, s * 0.32)]
                lx, ly = x + w / 2, y0 + h * (0.68 if against_top else 0.32)
            if kind not in OPEN:
                dw = min(18 if kind == 'bed' else 15, w - 10)
                gx = x + w - 5 - dw
                cuts.append(_rect(gx, wall_y - 2.5, dw, 5))
                if kind == 'laundry':
                    doors.append(_line(gx, wall_y, gx + dw, wall_y))
                elif against_top:
                    doors.append(f"{_line(gx, wall_y, gx, wall_y - dw)}A{_r(dw)} {_r(dw)} 0 0 1 {_r(gx + dw)} {_r(wall_y)}")
                else:
                    doors.append(f"{_line(gx, wall_y, gx, wall_y + dw)}A{_r(dw)} {_r(dw)} 0 0 0 {_r(gx + dw)} {_r(wall_y)}")
            rooms_out.append({**r, 'label': label, 'lx': _r(lx), 'ly': _r(ly)})

    # The middle: living room, and the kitchen when no row had room for it.
    for r in middle:
        x, y, w, h = r['x'], r['y'], r['w'], r['h']
        if r['kind'] == 'living':
            gx = x + w * (0.3 if w < 0.8 * INNER_W else 0.26)
            gy = y + h / 2
            sw = min(56, w * 0.42)
            furniture += [_rect(gx - sw / 2, gy + 4, sw, 14), _line(gx - sw / 2 + 5, gy + 9, gx + sw / 2 - 5, gy + 9),
                          _rect(gx - sw / 2, gy + 4, 5, 14), _rect(gx + sw / 2 - 5, gy + 4, 5, 14),
                          _rect(gx - sw * 0.28, gy - 12, sw * 0.56, 10)]
            lx = x + w * (0.68 if len(middle) == 2 else 0.6)
            # Front door on the left wall, and a window.
            dw = 20
            dy = y + h / 2 - dw / 2 if h < 100 else y + h - 12 - dw
            cuts.append(_rect(-1, dy, OUT + 2, dw))
            doors.append(f"{_line(OUT, dy, OUT + dw, dy)}A{_r(dw)} {_r(dw)} 0 0 1 {_r(OUT)} {_r(dy + dw)}")
            if len(middle) == 1:
                window(PLAN_W - OUT / 2, y + h * 0.3, PLAN_W - OUT / 2, y + h * 0.7)
            if h >= 100:
                window(OUT / 2, y + 14, OUT / 2, y + 44)
            rooms_out.append({**r, 'label': 'Living', 'lx': _r(lx), 'ly': _r(gy - 1)})
        else:
            cw = 12
            furniture += _counter(x + w - 4 - cw, y + 4, cw, h - 8, False)
            iw, ih = min(w * 0.32, 34), 12
            furniture.append(_rect(x + w * 0.38 - iw / 2, y + h / 2 + 6, iw, ih))
            rooms_out.append({**r, 'label': 'Kitchen', 'lx': _r(x + w * 0.38), 'ly': _r(y + h / 2 - 8)})

    for r in rooms_out:
        r.update({k: _r(r[k]) for k in ('x', 'y', 'w', 'h')})
    return {
        'rooms': rooms_out,
        'walls': ''.join(walls),
        'cuts': ''.join(cuts),
        'doors': ''.join(doors),
        'windows': ''.join(windows),
        'furniture': ''.join(furniture),
        'id': f"plan-{beds}-{str(baths).replace('.', '-')}",
    }


@app.template_global()
def plan_layout(beds, baths):
    return _plan_layout(int(beds), Decimal(str(baths)).normalize())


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
