# -*- encoding: utf-8 -*-
"""Hokie Food Swiper routes."""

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


# ---------------------------------------------------------------- Dishes

DISH_COLUMNS = (
    "SELECT d.dish_id, d.name, d.price, d.description, d.location_id,"
    "       l.name AS location_name, l.area,"
    "       GROUP_CONCAT(t.name ORDER BY t.name SEPARATOR ', ') AS tags"
    " FROM dish d"
    " JOIN location l ON l.location_id = d.location_id"
    " LEFT JOIN dish_tag dt ON dt.dish_id = d.dish_id"
    " LEFT JOIN tag t ON t.tag_id = dt.tag_id"
)
DISH_GROUP = " GROUP BY d.dish_id, d.name, d.price, d.description, d.location_id, l.name, l.area"


def all_tags():
    return query("SELECT tag_id, name FROM tag ORDER BY tag_id")


def parse_price(raw):
    """Return (price, error). The price is a Decimal with two places."""
    raw = (raw or '').strip().lstrip('$')
    if not raw:
        return None, "Please enter a price."
    try:
        price = Decimal(raw)
    except InvalidOperation:
        return None, "Price must be a number, like 8.50."
    if not price.is_finite():
        return None, "Price must be a number, like 8.50."
    if price < 0 or price > 100:
        return None, "Price must be between $0.00 and $100.00."
    if price != price.quantize(Decimal('0.01')):
        return None, "Price can have at most two decimal places."
    return price.quantize(Decimal('0.01')), None


def validate_dish(form, dish_id=None):
    errors = []
    if not form['name']:
        errors.append("Please enter a Dish name.")
    elif len(form['name']) > 100:
        errors.append("Dish names must be 100 characters or fewer.")
    location = None
    if form['location_id'].isdigit():
        location = query_one("SELECT * FROM location WHERE location_id = %s", (int(form['location_id']),))
    if location is None:
        errors.append("Please choose a Location.")
    price, price_error = parse_price(form['price'])
    if price_error:
        errors.append(price_error)
    if not form['description']:
        errors.append("Please enter a description, including anything people with allergies should know.")
    elif len(form['description']) > 500:
        errors.append("Descriptions must be 500 characters or fewer.")
    if location and form['name'] and query_one(
            "SELECT dish_id FROM dish WHERE location_id = %s AND name = %s AND dish_id <> %s",
            (location['location_id'], form['name'], dish_id or 0)):
        errors.append(f"{location['name']} already has a Dish called \"{form['name']}\".")
    return errors, price


@app.route('/dishes')
def dishes():
    rows = query(DISH_COLUMNS + DISH_GROUP + " ORDER BY l.name, d.name")
    return render_template('dishes.html', dishes=rows)


def dish_form(dish=None):
    if dish:
        form = {'name': dish['name'], 'location_id': str(dish['location_id']),
                'price': f"{dish['price']:.2f}", 'description': dish['description'] or '',
                'tags': [str(r['tag_id']) for r in query(
                    "SELECT tag_id FROM dish_tag WHERE dish_id = %s", (dish['dish_id'],))]}
    else:
        form = {'name': '', 'location_id': request.args.get('location_id', ''),
                'price': '', 'description': '', 'tags': []}
    tags = all_tags()
    if request.method == 'POST':
        form = {'name': request.form.get('name', '').strip(),
                'location_id': request.form.get('location_id', '').strip(),
                'price': request.form.get('price', '').strip(),
                'description': request.form.get('description', '').strip(),
                'tags': request.form.getlist('tags')}
        errors, price = validate_dish(form, dish['dish_id'] if dish else None)
        if not errors:
            valid_tag_ids = {t['tag_id'] for t in tags}
            tag_ids = sorted({int(t) for t in form['tags'] if t.isdigit() and int(t) in valid_tag_ids})
            values = (int(form['location_id']), form['name'], price, form['description'])
            try:
                with transaction():
                    if dish:
                        dish_id = dish['dish_id']
                        execute("UPDATE dish SET location_id = %s, name = %s, price = %s, description = %s"
                                " WHERE dish_id = %s", values + (dish_id,))
                        execute("DELETE FROM dish_tag WHERE dish_id = %s", (dish_id,))
                    else:
                        dish_id = execute("INSERT INTO dish (location_id, name, price, description)"
                                          " VALUES (%s, %s, %s, %s)", values)
                    for tag_id in tag_ids:
                        execute("INSERT INTO dish_tag (dish_id, tag_id) VALUES (%s, %s)", (dish_id, tag_id))
            except pymysql.err.IntegrityError:
                errors = ["That Location already has a Dish with this name."]
        if not errors:
            flash(f"Saved {form['name']}.", 'success')
            return redirect(url_for('dishes'))
        for e in errors:
            flash(e, 'error')
    locations_list = query("SELECT location_id, name, area FROM location ORDER BY name")
    return render_template('dish_form.html', form=form, dish=dish, tags=tags, locations=locations_list)


@app.route('/dishes/new', methods=['GET', 'POST'])
def dish_new():
    return dish_form()


@app.route('/dishes/<int:dish_id>/edit', methods=['GET', 'POST'])
def dish_edit(dish_id):
    return dish_form(get_or_404("SELECT * FROM dish WHERE dish_id = %s", (dish_id,)))


@app.route('/dishes/<int:dish_id>/delete', methods=['POST'])
def dish_delete(dish_id):
    dish = get_or_404("SELECT * FROM dish WHERE dish_id = %s", (dish_id,))
    execute("DELETE FROM dish WHERE dish_id = %s", (dish_id,))  # Tag links and Swipes cascade
    flash(f"Deleted {dish['name']} and every Swipe on it.", 'success')
    return redirect(url_for('dishes'))


# ---------------------------------------------------------------- Deck

VERDICTS = ('Like', 'Pass')


def read_deck_filters(source):
    """Read the Tag and Area filters, ignoring anything that isn't a real Tag or Area."""
    valid_tags = {t['tag_id'] for t in all_tags()}
    tags = sorted({int(t) for t in source.getlist('tag') if t.isdigit() and int(t) in valid_tags})
    area = source.get('area', '')
    return {'tag': tags, 'area': area if area in AREAS else ''}


def unswiped_dish_sql(student_id, filters):
    """SQL and arguments for the current Student's unswiped Dishes that match the filters."""
    where = [" NOT EXISTS (SELECT 1 FROM swipe w WHERE w.dish_id = d.dish_id AND w.student_id = %s)"]
    args = [student_id]
    if filters['tag']:
        placeholders = ', '.join(['%s'] * len(filters['tag']))
        # Only Dishes that carry every selected Tag.
        where.append(f" d.dish_id IN (SELECT dish_id FROM dish_tag WHERE tag_id IN ({placeholders})"
                     f" GROUP BY dish_id HAVING COUNT(DISTINCT tag_id) = %s)")
        args += filters['tag'] + [len(filters['tag'])]
    if filters['area']:
        where.append(" l.area = %s")
        args.append(filters['area'])
    return " WHERE" + " AND".join(where), args


@app.route('/deck')
@requires_student
def deck():
    student_id = current_student()['student_id']
    filters = read_deck_filters(request.args)
    where, args = unswiped_dish_sql(student_id, filters)
    dish = query_one(DISH_COLUMNS + where + DISH_GROUP + " ORDER BY RAND() LIMIT 1", args)
    filtered_out = False
    if dish is None and (filters['tag'] or filters['area']):
        where, args = unswiped_dish_sql(student_id, {'tag': [], 'area': ''})
        filtered_out = query_one("SELECT COUNT(*) AS n FROM dish d JOIN location l"
                                 " ON l.location_id = d.location_id" + where, args)['n'] > 0
    return render_template('deck.html', dish=dish, filters=filters, filtered_out=filtered_out,
                           tags=all_tags(), areas=AREAS)


@app.route('/deck/swipe', methods=['POST'])
def swipe():
    student = current_student()
    if student is None:
        flash("Choose a Student before swiping.", 'error')
        return redirect(url_for('deck'))
    verdict = request.form.get('verdict')
    if verdict not in VERDICTS:
        abort(400)
    dish = get_or_404("SELECT dish_id FROM dish WHERE dish_id = %s",
                      (request.form.get('dish_id', type=int),))
    execute("INSERT INTO swipe (student_id, dish_id, verdict) VALUES (%s, %s, %s)"
            " ON DUPLICATE KEY UPDATE verdict = VALUES(verdict)",
            (student['student_id'], dish['dish_id'], verdict))
    filters = read_deck_filters(request.form)
    return redirect(url_for('deck', tag=filters['tag'], area=filters['area'] or None))


# ---------------------------------------------------------------- Shortlist

@app.route('/shortlist')
@requires_student
def shortlist():
    likes = query(
        DISH_COLUMNS
        + " JOIN swipe w ON w.dish_id = d.dish_id AND w.student_id = %s AND w.verdict = 'Like'"
        + DISH_GROUP,
        (current_student()['student_id'],),
    )
    groups = {}
    for dish in likes:
        group = groups.setdefault(dish['location_id'], {
            'location_id': dish['location_id'], 'name': dish['location_name'],
            'area': dish['area'], 'dishes': []})
        group['dishes'].append(dish)
    ordered = sorted(groups.values(), key=lambda g: (-len(g['dishes']), g['name'].lower()))
    for group in ordered:
        group['dishes'].sort(key=lambda d: d['name'].lower())
    return render_template('shortlist.html', groups=ordered)


@app.route('/shortlist/<int:dish_id>/pass', methods=['POST'])
@requires_student
def shortlist_pass(dish_id):
    execute("UPDATE swipe SET verdict = 'Pass' WHERE student_id = %s AND dish_id = %s",
            (current_student()['student_id'], dish_id))
    flash("Moved to Pass.", 'success')
    return redirect(url_for('shortlist'))


@app.route('/shortlist/<int:dish_id>/remove', methods=['POST'])
@requires_student
def shortlist_remove(dish_id):
    execute("DELETE FROM swipe WHERE student_id = %s AND dish_id = %s",
            (current_student()['student_id'], dish_id))
    flash("Removed. That Dish is back in your deck.", 'success')
    return redirect(url_for('shortlist'))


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
    flash(f"Reset {passes} Passes. Those Dishes are back in your deck, and your Likes are still on your Shortlist.",
          'success')
    return redirect(url_for('deck'))


@app.errorhandler(404)
def not_found(error):
    return render_template('page-404.html'), 404


@app.route('/shortlist/decide')
@requires_student
def decide_for_me():
    """Pick one of the current Student's liked Dishes at random."""
    dish = query_one(
        DISH_COLUMNS
        + " JOIN swipe w ON w.dish_id = d.dish_id AND w.student_id = %s AND w.verdict = 'Like'"
        + DISH_GROUP + " ORDER BY RAND() LIMIT 1",
        (current_student()['student_id'],),
    )
    if dish is None:
        flash("Like some Dishes first, then I can decide for you.", 'info')
        return redirect(url_for('shortlist'))
    return render_template('decide.html', dish=dish)
