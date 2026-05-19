from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "cinema_secret_key"
DB_PATH = "cinema.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

# ==================== HOME / DASHBOARD ====================
@app.route("/")
def index():
    conn = get_db()
    total_movies    = conn.execute("SELECT COUNT(*) FROM Movies").fetchone()[0]
    total_bookings  = conn.execute("SELECT COUNT(*) FROM Bookings WHERE status='Confirmed'").fetchone()[0]
    total_customers = conn.execute("SELECT COUNT(*) FROM Customers").fetchone()[0]
    total_revenue   = conn.execute("SELECT SUM(total_price) FROM Bookings WHERE status='Confirmed'").fetchone()[0] or 0

    recent_bookings = conn.execute("""
        SELECT b.booking_id, c.name AS customer, m.title AS movie,
               s.show_date, s.show_time, b.seats, b.total_price, b.status
        FROM Bookings b
        JOIN Customers c  ON b.customer_id  = c.customer_id
        JOIN Showtimes s  ON b.showtime_id  = s.showtime_id
        JOIN Movies m     ON s.movie_id     = m.movie_id
        ORDER BY b.booking_id DESC LIMIT 5
    """).fetchall()
    conn.close()
    return render_template("index.html",
        total_movies=total_movies, total_bookings=total_bookings,
        total_customers=total_customers, total_revenue=total_revenue,
        recent_bookings=recent_bookings)

# ==================== MOVIES ====================
@app.route("/movies")
def movies():
    conn = get_db()
    rows = conn.execute("SELECT * FROM Movies ORDER BY movie_id DESC").fetchall()
    conn.close()
    return render_template("movies.html", movies=rows)

@app.route("/movies/add", methods=["GET","POST"])
def add_movie():
    if request.method == "POST":
        conn = get_db()
        conn.execute("INSERT INTO Movies (title,genre,duration,rating,language) VALUES (?,?,?,?,?)",
            (request.form["title"], request.form["genre"],
             request.form["duration"], request.form["rating"], request.form["language"]))
        conn.commit(); conn.close()
        flash("เพิ่มหนังสำเร็จ! ✅", "success")
        return redirect(url_for("movies"))
    return render_template("movie_form.html", movie=None)

@app.route("/movies/edit/<int:id>", methods=["GET","POST"])
def edit_movie(id):
    conn = get_db()
    if request.method == "POST":
        conn.execute("UPDATE Movies SET title=?,genre=?,duration=?,rating=?,language=? WHERE movie_id=?",
            (request.form["title"], request.form["genre"],
             request.form["duration"], request.form["rating"], request.form["language"], id))
        conn.commit(); conn.close()
        flash("แก้ไขหนังสำเร็จ! ✅", "success")
        return redirect(url_for("movies"))
    movie = conn.execute("SELECT * FROM Movies WHERE movie_id=?", (id,)).fetchone()
    conn.close()
    return render_template("movie_form.html", movie=movie)

@app.route("/movies/delete/<int:id>")
def delete_movie(id):
    conn = get_db()
    conn.execute("DELETE FROM Movies WHERE movie_id=?", (id,))
    conn.commit(); conn.close()
    flash("ลบหนังสำเร็จ! 🗑️", "warning")
    return redirect(url_for("movies"))

# ==================== BOOKINGS ====================
@app.route("/bookings")
def bookings():
    conn = get_db()
    rows = conn.execute("""
        SELECT b.booking_id, c.name AS customer, m.title AS movie,
               s.show_date, s.show_time, b.seats, b.total_price, b.status
        FROM Bookings b
        JOIN Customers c  ON b.customer_id = c.customer_id
        JOIN Showtimes s  ON b.showtime_id = s.showtime_id
        JOIN Movies m     ON s.movie_id    = m.movie_id
        ORDER BY b.booking_id DESC
    """).fetchall()
    conn.close()
    return render_template("bookings.html", bookings=rows)

@app.route("/bookings/add", methods=["GET","POST"])
def add_booking():
    conn = get_db()
    if request.method == "POST":
        showtime_id = request.form["showtime_id"]
        seats = int(request.form["seats"])
        price = conn.execute("SELECT price FROM Showtimes WHERE showtime_id=?", (showtime_id,)).fetchone()[0]
        total = price * seats
        conn.execute("INSERT INTO Bookings (customer_id,showtime_id,seats,total_price,status) VALUES (?,?,?,?,'Confirmed')",
            (request.form["customer_id"], showtime_id, seats, total))
        conn.commit(); conn.close()
        flash("จองตั๋วสำเร็จ! 🎬", "success")
        return redirect(url_for("bookings"))
    customers = conn.execute("SELECT * FROM Customers").fetchall()
    showtimes = conn.execute("""
        SELECT s.showtime_id, m.title, s.show_date, s.show_time, s.price
        FROM Showtimes s JOIN Movies m ON s.movie_id=m.movie_id
    """).fetchall()
    conn.close()
    return render_template("booking_form.html", customers=customers, showtimes=showtimes)

@app.route("/bookings/cancel/<int:id>")
def cancel_booking(id):
    conn = get_db()
    conn.execute("UPDATE Bookings SET status='Cancelled' WHERE booking_id=?", (id,))
    conn.commit(); conn.close()
    flash("ยกเลิกการจองแล้ว 🗑️", "warning")
    return redirect(url_for("bookings"))

@app.route("/bookings/delete/<int:id>")
def delete_booking(id):
    conn = get_db()
    conn.execute("DELETE FROM Bookings WHERE booking_id=?", (id,))
    conn.commit(); conn.close()
    flash("ลบการจองสำเร็จ! 🗑️", "warning")
    return redirect(url_for("bookings"))

# ==================== CUSTOMERS ====================
@app.route("/customers")
def customers():
    conn = get_db()
    rows = conn.execute("SELECT * FROM Customers ORDER BY customer_id DESC").fetchall()
    conn.close()
    return render_template("customers.html", customers=rows)

@app.route("/customers/add", methods=["GET","POST"])
def add_customer():
    if request.method == "POST":
        conn = get_db()
        conn.execute("INSERT INTO Customers (name,email,phone,member_type) VALUES (?,?,?,?)",
            (request.form["name"], request.form["email"],
             request.form["phone"], request.form["member_type"]))
        conn.commit(); conn.close()
        flash("เพิ่มลูกค้าสำเร็จ! ✅", "success")
        return redirect(url_for("customers"))
    return render_template("customer_form.html", customer=None)

@app.route("/customers/edit/<int:id>", methods=["GET","POST"])
def edit_customer(id):
    conn = get_db()
    if request.method == "POST":
        conn.execute("UPDATE Customers SET name=?,email=?,phone=?,member_type=? WHERE customer_id=?",
            (request.form["name"], request.form["email"],
             request.form["phone"], request.form["member_type"], id))
        conn.commit(); conn.close()
        flash("แก้ไขลูกค้าสำเร็จ! ✅", "success")
        return redirect(url_for("customers"))
    customer = conn.execute("SELECT * FROM Customers WHERE customer_id=?", (id,)).fetchone()
    conn.close()
    return render_template("customer_form.html", customer=customer)

@app.route("/customers/delete/<int:id>")
def delete_customer(id):
    conn = get_db()
    conn.execute("DELETE FROM Customers WHERE customer_id=?", (id,))
    conn.commit(); conn.close()
    flash("ลบลูกค้าสำเร็จ! 🗑️", "warning")
    return redirect(url_for("customers"))

if __name__ == "__main__":
    app.run(debug=True)