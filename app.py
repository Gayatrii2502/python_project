from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Database configuration
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "pizza_shop_db"
}

# Function to connect to database
def get_db_connection():
    return mysql.connector.connect(**db_config)


# Prices for pizzas
prices = {
    'Italian Pizza': 240,
    'Greek Pizza': 280,
    'Caucasian Pizza': 220,
    'American Pizza': 310,
    'Tomato Pie': 370,
    'Margherita': 450
}


@app.route('/', methods=['GET','POST'])
def order():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        mobile = request.form['mobile']
        coffee = request.form['coffee']
        quantity = int(request.form['quantity'])
        table = request.form['table']
        message = request.form['message']
        date_time = datetime.now()

        total_bill = prices.get(coffee, 0) * quantity

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO orders
            (name, email, mobile, coffee, quantity, table_number, message, date, total_bill)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (name, email, mobile, coffee, quantity, table, message, date_time, total_bill))

        conn.commit()
        cursor.close()
        conn.close()

        return "Order placed successfully!"

    return render_template('index.html')


@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "password":
            session['logged_in'] = True
            return redirect(url_for('admin'))
        else:
            return "Invalid credentials"

    return render_template('login.html')


@app.route('/admin')
def admin():

    if not session.get('logged_in'):
        return redirect(url_for('login'))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM orders")
    orders = cursor.fetchall()

    conn.close()

    return render_template('admin.html', orders=orders)


@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)