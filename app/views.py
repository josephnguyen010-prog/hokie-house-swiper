# -*- encoding: utf-8 -*-
"""
Copyright (c) 2019 - present AppSeed.us
"""

# Flask modules
from flask   import render_template, request, redirect, url_for, flash, session, json
from jinja2  import TemplateNotFound

# App modules
from app import app, dbConn, cursor
# from app.models import Profiles

# App main route + generic routing
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/addsupplier')
def add_supplier():
    return render_template('addSupplier.html')

@app.route('/addsuppliersubmit', methods=['POST', 'GET'])
def add_supplier_submit():
    error = False

    # get the user input value from the form submission data
    companyname = request.form.get("companyname")
    city = request.form.get("city")
    country = request.form.get("country")

    # print to the Docker container console for debugging
    print(companyname, city, country)

    # input validation
    if companyname == "":
        error = True
        flash("Please enter a company name")
    if city == "":
        error = True
        flash("Please enter a city")
    if country == "":
        error = True
        flash("Please enter a country")

    # if errors, return back to addSupplier.html and allow the user to fix the errors
    if error:
        return render_template('addSupplier.html', companyname=companyname, city=city, country=country)

    # if no errors, add a new supplier record to the database
    sql = "INSERT INTO Suppliers (CompanyName, City, Country) VALUES (%s, %s, %s)"
    cursor.execute(sql, (companyname, city, country))
    dbConn.commit()

    # remember the new supplier's id across pages
    session['sid'] = cursor.lastrowid
    flash("Supplier " + companyname + " added")

    return render_template('addSupplier.html')

# page with a supplier dropdown; products load via Ajax
@app.route('/products')
def products():
    sql = "SELECT SupplierID, CompanyName FROM Suppliers ORDER BY CompanyName"
    cursor.execute(sql)
    allsuppliers = cursor.fetchall()
    return render_template('products.html', suppliers=allsuppliers, sid=session.get('sid'))

# Ajax endpoint: returns only the products table for the chosen supplier
@app.route('/searchProducts')
def search_products():
    sid = request.args.get('sid')
    sql = "SELECT ProductID, ProductName, UnitPrice, UnitsInStock FROM Products WHERE SupplierID=%s"
    cursor.execute(sql, (sid,))
    allproducts = cursor.fetchall()
    return render_template('includes/productsTable.html', products=allproducts)

# FusionCharts page: units in stock per product
@app.route('/pchart')
def productChart():
    # rename the columns to "label" and "value" so FusionCharts can use them directly
    sql = "SELECT ProductName AS label, UnitsInStock AS value FROM Products"
    cursor.execute(sql)
    result = cursor.fetchall()
    chartData = json.dumps(result)
    # print(chartData)
    return render_template('ProductChart.html', chartData=chartData)

# search page: a name box plus a city dropdown filled from the db
@app.route('/searchbyname')
def search_Supplier_By_Name():
    sql = "SELECT DISTINCT City FROM Suppliers ORDER BY City"
    cursor.execute(sql)
    result = cursor.fetchall()
    return render_template('searchSupplier.html', cities=result)

# regular (non-Ajax) form submit: shows the results on a full page
@app.route('/searchsupplier', methods=['GET'])
def search_supplier():
    keyword = request.args.get("companyname", "")
    city = request.args.get("city", "")
    result = find_suppliers(keyword, city)
    return render_template('searchresult.html', suppliers=result)

# Ajax endpoint: returns only the results table
@app.route('/ajaxsearchresult', methods=['GET'])
def ajax_search_result():
    keyword = request.args.get("keyword", "")
    city = request.args.get("city", "")
    result = find_suppliers(keyword, city)
    return render_template('includes/supplierTable.html', suppliers=result)

# shared search query: name starts with keyword, and (if one was chosen) matches the city
def find_suppliers(keyword, city):
    if city:
        sql = "SELECT * FROM Suppliers WHERE CompanyName LIKE %s AND City = %s"
        params = (keyword + '%', city)
    else:
        sql = "SELECT * FROM Suppliers WHERE CompanyName LIKE %s"
        params = (keyword + '%',)
    print(cursor.mogrify(sql, params))
    cursor.execute(sql, params)
    return cursor.fetchall()

# FusionCharts page: number of suppliers in each city
@app.route('/supplierchart')
def supplier_chart():
    sql = "SELECT City AS label, COUNT(SupplierID) AS value FROM Suppliers GROUP BY City ORDER BY City"
    cursor.execute(sql)
    result = cursor.fetchall()
    chartData = json.dumps(result)
    return render_template('supplierchart.html', chartData=chartData)
