import sqlite3

conn = sqlite3.connect("cinema.db")
cursor = conn.cursor()

# ========== สร้างตาราง ==========

cursor.executescript("""
PRAGMA foreign_keys = ON;

-- 1. ตาราง Movies: เก็บข้อมูลหนัง
CREATE TABLE IF NOT EXISTS Movies (
    movie_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    title      TEXT    NOT NULL,
    genre      TEXT    NOT NULL,
    duration   INTEGER NOT NULL,  -- หน่วย: นาที
    rating     TEXT    NOT NULL,  -- เช่น G, PG, R
    language   TEXT    NOT NULL DEFAULT 'Thai'
);

-- 2. ตาราง Cinemas: เก็บข้อมูลโรงหนัง/ห้องฉาย
CREATE TABLE IF NOT EXISTS Cinemas (
    cinema_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT    NOT NULL UNIQUE,
    capacity   INTEGER NOT NULL,
    cinema_type TEXT   NOT NULL DEFAULT 'Standard'  -- Standard, IMAX, 4DX
);

-- 3. ตาราง Showtimes: รอบฉาย (เชื่อม Movies + Cinemas)
CREATE TABLE IF NOT EXISTS Showtimes (
    showtime_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    movie_id     INTEGER NOT NULL,
    cinema_id    INTEGER NOT NULL,
    show_date    TEXT    NOT NULL,  -- รูปแบบ YYYY-MM-DD
    show_time    TEXT    NOT NULL,  -- รูปแบบ HH:MM
    price        REAL    NOT NULL,
    FOREIGN KEY (movie_id)  REFERENCES Movies(movie_id),
    FOREIGN KEY (cinema_id) REFERENCES Cinemas(cinema_id)
);

-- 4. ตาราง Customers: เก็บข้อมูลลูกค้า
CREATE TABLE IF NOT EXISTS Customers (
    customer_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT    NOT NULL,
    email        TEXT    NOT NULL UNIQUE,
    phone        TEXT,
    member_type  TEXT    NOT NULL DEFAULT 'Regular'  -- Regular, VIP
);

-- 5. ตาราง Bookings: การจองตั๋ว (เชื่อม Customers + Showtimes)
CREATE TABLE IF NOT EXISTS Bookings (
    booking_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id  INTEGER NOT NULL,
    showtime_id  INTEGER NOT NULL,
    seats        INTEGER NOT NULL DEFAULT 1,
    total_price  REAL    NOT NULL,
    status       TEXT    NOT NULL DEFAULT 'Confirmed',  -- Confirmed, Cancelled
    booked_at    TEXT    NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (customer_id)  REFERENCES Customers(customer_id),
    FOREIGN KEY (showtime_id)  REFERENCES Showtimes(showtime_id)
);
""")

# ========== Mock Data ==========

# Movies (10 records)
movies = [
    ("Dune: Part Two",     "Sci-Fi",   166, "PG",  "English"),
    ("ลัดดาแลนด์ 2",       "Horror",   110, "R",   "Thai"),
    ("Inside Out 2",       "Animation", 100, "G",  "English"),
    ("The Batman",         "Action",   176, "PG",  "English"),
    ("พี่มากพระโขนง",      "Comedy",   105, "G",   "Thai"),
    ("Oppenheimer",        "Drama",    180, "PG",  "English"),
    ("Avatar 3",           "Sci-Fi",   190, "PG",  "English"),
    ("ฮาวทูทิ้ง",          "Romance",   95, "G",   "Thai"),
    ("John Wick 4",        "Action",   169, "R",   "English"),
    ("Moana 2",            "Animation", 100, "G",  "English"),
]
cursor.executemany(
    "INSERT INTO Movies (title, genre, duration, rating, language) VALUES (?,?,?,?,?)",
    movies
)

# Cinemas (10 records)
cinemas = [
    ("Hall A",  150, "Standard"),
    ("Hall B",  120, "Standard"),
    ("Hall C",  200, "IMAX"),
    ("Hall D",   80, "4DX"),
    ("Hall E",  100, "Standard"),
    ("Hall F",  180, "IMAX"),
    ("Hall G",   60, "4DX"),
    ("Hall H",  140, "Standard"),
    ("Hall I",  160, "Standard"),
    ("Hall J",  220, "IMAX"),
]
cursor.executemany(
    "INSERT INTO Cinemas (name, capacity, cinema_type) VALUES (?,?,?)",
    cinemas
)

# Showtimes (10 records)
showtimes = [
    (1, 3, "2026-05-20", "10:00", 250.0),
    (2, 1, "2026-05-20", "12:30", 180.0),
    (3, 2, "2026-05-20", "14:00", 200.0),
    (4, 4, "2026-05-21", "16:00", 300.0),
    (5, 5, "2026-05-21", "11:00", 180.0),
    (6, 6, "2026-05-21", "18:30", 220.0),
    (7, 3, "2026-05-22", "13:00", 280.0),
    (8, 2, "2026-05-22", "15:30", 180.0),
    (9, 4, "2026-05-22", "20:00", 320.0),
    (10,1, "2026-05-23", "09:00", 200.0),
]
cursor.executemany(
    "INSERT INTO Showtimes (movie_id, cinema_id, show_date, show_time, price) VALUES (?,?,?,?,?)",
    showtimes
)

# Customers (10 records)
customers = [
    ("สมชาย ใจดี",    "somchai@email.com",  "0812345678", "VIP"),
    ("สมหญิง รักไทย", "somying@email.com",  "0823456789", "Regular"),
    ("วิชัย เก่งมาก",  "wichai@email.com",   "0834567890", "Regular"),
    ("นภา สดใส",      "napa@email.com",     "0845678901", "VIP"),
    ("ปิยะ มานะ",     "piya@email.com",     "0856789012", "Regular"),
    ("อรทัย ดีงาม",   "orathai@email.com",  "0867890123", "Regular"),
    ("ธนา รวยดี",     "thana@email.com",    "0878901234", "VIP"),
    ("มินตรา สวย",    "mintra@email.com",   "0889012345", "Regular"),
    ("ภูมิ เก่ง",      "poom@email.com",     "0890123456", "Regular"),
    ("กานดา เฉลียว",  "kanda@email.com",    "0801234567", "Regular"),
]
cursor.executemany(
    "INSERT INTO Customers (name, email, phone, member_type) VALUES (?,?,?,?)",
    customers
)

# Bookings (10 records)
bookings = [
    (1, 1, 2, 500.0,  "Confirmed"),
    (2, 2, 1, 180.0,  "Confirmed"),
    (3, 3, 3, 600.0,  "Confirmed"),
    (4, 4, 4, 300.0,  "Cancelled"),
    (5, 5, 2, 360.0,  "Confirmed"),
    (6, 6, 6, 220.0,  "Confirmed"),
    (7, 7, 7, 560.0,  "Confirmed"),
    (8, 8, 8, 180.0,  "Confirmed"),
    (9, 9, 9, 640.0,  "Cancelled"),
    (10,10,10, 400.0, "Confirmed"),
]
cursor.executemany(
    "INSERT INTO Bookings (customer_id, showtime_id, seats, total_price, status) VALUES (?,?,?,?,?)",
    bookings
)

conn.commit()
conn.close()
print("✅ สร้างฐานข้อมูล cinema.db สำเร็จ!")
print("   - Movies: 10 records")
print("   - Cinemas: 10 records")
print("   - Showtimes: 10 records")
print("   - Customers: 10 records")
print("   - Bookings: 10 records")