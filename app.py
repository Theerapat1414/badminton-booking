"""
ระบบจองสนามแบดมินตันออนไลน์ (DIT204-205 Final Project) - Supabase (PostgreSQL) & SQLite
Flask + psycopg  |  รันด้วยคำสั่ง:  python app.py
"""
from functools import wraps
import csv
import io
import math
import os
import sqlite3
from urllib.parse import quote_plus
from datetime import date, datetime, timedelta

try:
    from dotenv import load_dotenv
    _root_dir = os.path.dirname(os.path.abspath(__file__))
    load_dotenv(os.path.join(_root_dir, ".env"))
    load_dotenv(os.path.join(_root_dir, ".env.local"), override=True)
except ImportError:
    pass

from flask import (
    Flask,
    Response,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

try:
    import psycopg
    from psycopg.rows import dict_row
    DBIntegrityError = (sqlite3.IntegrityError, psycopg.IntegrityError)
except ImportError:
    psycopg = None
    dict_row = None
    DBIntegrityError = (sqlite3.IntegrityError,)

from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "booking.db")
RAW_DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
DT_FMT = "%Y-%m-%d %H:%M:%S"


def sanitize_pg_url(url):
    """แก้ไขกรณีรหัสผ่านใน DATABASE_URL มีเครื่องหมาย @ หรืออักขระพิเศษโดยไม่ได้ URL-encode"""
    if not url or "://" not in url or "@" not in url:
        return url
    scheme, rest = url.split("://", 1)
    creds_host, _, path_part = rest.partition("/")
    if creds_host.count("@") > 1:
        last_at = creds_host.rfind("@")
        userinfo = creds_host[:last_at]
        hostpart = creds_host[last_at + 1 :]
        if ":" in userinfo:
            user, pw = userinfo.split(":", 1)
            userinfo = f"{user}:{quote_plus(pw)}"
        return f"{scheme}://{userinfo}@{hostpart}/{path_part}"
    return url


DATABASE_URL = sanitize_pg_url(RAW_DATABASE_URL)
USE_POSTGRES = False

# ตั้งเป็น False เมื่อใช้งานจริงหรือส่งงานที่ไม่ต้องการปุ่มจำลอง/บัญชีตัวอย่าง
DEMO_MODE = True
ALLOW_GUEST = True

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dit204-dev-secret-change-me")

PG_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            BIGSERIAL PRIMARY KEY,
    student_id    TEXT NOT NULL UNIQUE,
    full_name     TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('user', 'admin')),
    faculty       TEXT,
    year_level    INTEGER,
    created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS courts (
    id      BIGSERIAL PRIMARY KEY,
    name    TEXT NOT NULL UNIQUE,
    is_open INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS bookings (
    id           BIGSERIAL PRIMARY KEY,
    user_id      BIGINT NOT NULL REFERENCES users(id),
    court_id     BIGINT NOT NULL REFERENCES courts(id),
    booking_date TEXT NOT NULL,
    start_hour   INTEGER NOT NULL,
    status       TEXT NOT NULL DEFAULT 'booked'
                 CHECK (status IN ('booked', 'checked_in', 'cancelled', 'released')),
    created_at   TEXT NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_active_slot
    ON bookings (court_id, booking_date, start_hour)
    WHERE status IN ('booked', 'checked_in');

CREATE TABLE IF NOT EXISTS checkins (
    id         BIGSERIAL PRIMARY KEY,
    booking_id BIGINT NOT NULL REFERENCES bookings(id),
    result     TEXT NOT NULL CHECK (result IN ('in_range', 'out_of_range')),
    checked_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS settings (
    key         TEXT PRIMARY KEY,
    value       TEXT NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS blocked_slots (
    id           BIGSERIAL PRIMARY KEY,
    court_id     BIGINT NOT NULL REFERENCES courts(id),
    booking_date TEXT NOT NULL,
    start_hour   INTEGER NOT NULL,
    reason       TEXT,
    UNIQUE (court_id, booking_date, start_hour)
);
"""

DEFAULT_SETTINGS = [
    ("open_hour", 8, "เวลาเปิดสนาม (ชั่วโมง 0-23)"),
    ("close_hour", 21, "เวลาปิดสนาม (ชั่วโมง 1-24)"),
    ("max_hours_per_day", 2, "จำนวนชั่วโมงสูงสุดที่จองได้ต่อคนต่อวัน"),
    ("cancel_before_min", 60, "ยกเลิกได้ก่อนเริ่มเล่นไม่น้อยกว่า (นาที)"),
    ("checkin_window_min", 15, "เช็กอินได้ก่อน/หลังเวลาเริ่ม (นาที) เกินแล้วปล่อยสนาม"),
    ("facility_lat", 13.9655, "ละติจูดของสนาม (ค่าเริ่มต้นเป็นค่าโดยประมาณ ให้แก้เป็นพิกัดจริง)"),
    ("facility_lng", 100.5866, "ลองจิจูดของสนาม"),
    ("checkin_radius_m", 100, "รัศมีที่เช็กอินได้ (เมตร)"),
]
FLOAT_KEYS = {"facility_lat", "facility_lng"}

ROLE_TH = {
    "guest": "ผู้เยี่ยมชม (Guest)",
    "user": "นักศึกษา (User)",
    "admin": "ผู้ดูแลระบบ (Admin)",
}
ROLE_EN = {
    "guest": "Guest",
    "user": "Student (User)",
    "admin": "Admin",
}
STATUS_TH = {
    "booked": "จองแล้ว",
    "checked_in": "เช็กอินแล้ว",
    "cancelled": "ยกเลิก",
    "released": "ปล่อยสนามแล้ว",
}
STATUS_EN = {
    "booked": "Booked",
    "checked_in": "Checked In",
    "cancelled": "Cancelled",
    "released": "Released",
}
NAV_EN = {
    "index": "Home",
    "schedule": "Court Schedule",
    "my_bookings": "My Bookings",
    "profile": "Profile",
    "students": "Students",
    "admin": "Admin Panel",
    "login": "Sign In",
}
DEMO_PW = {"admin": "admin123", "6801001": "user123", "6801002": "user123"}
TABLE_DESC = {
    "users": "บัญชีผู้ใช้ โปรไฟล์ (คณะ ชั้นปี) และบทบาท รหัสผ่านเก็บแบบเข้ารหัส",
    "courts": "รายการคอร์ทและสถานะเปิด/ปิด",
    "bookings": "รายการจองทั้งหมดและสถานะ",
    "checkins": "ผลการเช็กอินด้วย GPS (ไม่เก็บพิกัดผู้ใช้)",
    "settings": "ค่ากติกาและพิกัดสนามที่ Admin ปรับได้",
    "blocked_slots": "ช่องเวลาที่ Admin ปิดไม่ให้จอง (เช่น ซ่อมบำรุง จัดกิจกรรม)",
}

ALL_ROLES = {"guest", "user", "admin"}
PAGES = [
    ("หน้าแรก", "index", ALL_ROLES, True),
    ("ตารางสนามว่าง", "schedule", ALL_ROLES, True),
    ("การจองของฉัน", "my_bookings", {"user", "admin"}, True),
    ("โปรไฟล์", "profile", {"user", "admin"}, True),
    ("จัดการนักศึกษา", "students", {"admin"}, True),
    ("จัดการระบบ", "admin", {"admin"}, True),
    ("เข้าสู่ระบบ", "login", {"guest"}, False),
]
MATRIX = [
    ("ดูตารางสนามว่าง", "y", "y", "y"),
    ("เข้าสู่ระบบ", "y", "n", "n"),
    ("จองสนาม", "n", "y", "y"),
    ("ดูประวัติการจองของตนเอง", "n", "y", "y"),
    ("ยกเลิกการจองของตนเอง", "n", "ก่อนเริ่มเล่นตามเวลาที่กำหนด", "y"),
    ("เช็กอินด้วย GPS (การจองของตนเอง)", "n", "y", "y"),
    ("ดูรายการจองทั้งหมดและชื่อผู้จอง", "n", "n", "y"),
    ("ยกเลิกการจองของผู้อื่น", "n", "n", "y"),
    ("แก้ไขโปรไฟล์ของตนเองและเปลี่ยนรหัสผ่าน", "n", "y", "y"),
    ("เพิ่มบัญชีนักศึกษาและรีเซ็ตรหัสผ่าน", "n", "n", "y"),
    ("เปิด-ปิดคอร์ท", "n", "n", "y"),
    ("ตั้งค่ากติกาและพิกัดสนาม", "n", "n", "y"),
    ("ดูข้อมูลทุกตารางในฐานข้อมูล", "n", "n", "y"),
]

ANNOUNCEMENT_DEFAULTS = [
    ("announcement_active", "1", "เปิดแสดงแถบประกาศข่าวสาร (1=เปิด, 0=ปิด)"),
    (
        "announcement_text",
        "ยินดีต้อนรับสู่ระบบจองสนามแบดมินตัน ม.รังสิต — กรุณาเช็กอินด้วย GPS หรือแสดงบัตร QR Pass หน้าสนามภายใน 15 นาทีหลังเริ่มรอบจอง",
        "ข้อความประกาศข่าวสารหน้าเว็บไซต์",
    ),
    ("announcement_type", "info", "รูปแบบแถบประกาศ (info, warn, promo)"),
]


SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id    TEXT NOT NULL UNIQUE,
    full_name     TEXT NOT NULL,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('user', 'admin')),
    faculty       TEXT,
    year_level    INTEGER,
    created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS courts (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL UNIQUE,
    is_open INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS bookings (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      INTEGER NOT NULL REFERENCES users(id),
    court_id     INTEGER NOT NULL REFERENCES courts(id),
    booking_date TEXT NOT NULL,
    start_hour   INTEGER NOT NULL,
    status       TEXT NOT NULL DEFAULT 'booked'
                 CHECK (status IN ('booked', 'checked_in', 'cancelled', 'released')),
    created_at   TEXT NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS ux_active_slot
    ON bookings (court_id, booking_date, start_hour)
    WHERE status IN ('booked', 'checked_in');

CREATE TABLE IF NOT EXISTS checkins (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id INTEGER NOT NULL REFERENCES bookings(id),
    result     TEXT NOT NULL CHECK (result IN ('in_range', 'out_of_range')),
    checked_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS settings (
    key         TEXT PRIMARY KEY,
    value       TEXT NOT NULL,
    description TEXT
);

CREATE TABLE IF NOT EXISTS blocked_slots (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    court_id     INTEGER NOT NULL REFERENCES courts(id),
    booking_date TEXT NOT NULL,
    start_hour   INTEGER NOT NULL,
    reason       TEXT,
    UNIQUE (court_id, booking_date, start_hour)
);
"""


class SQLiteCompatConn:
    """Wrapper ให้ SQLite รองรับคำสั่ง SQL ที่ใช้ placeholder %s แบบเดียวกับ PostgreSQL"""

    def __init__(self, path):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")

    def execute(self, sql, params=()):
        q = sql.replace("%s", "?")
        return self.conn.execute(q, params)

    def executescript(self, script):
        return self.conn.executescript(script)

    def commit(self):
        return self.conn.commit()

    def rollback(self):
        return self.conn.rollback()

    def close(self):
        return self.conn.close()


import threading
import time

_PG_POOL = []
_PG_POOL_LOCK = threading.Lock()
_CACHE = {
    "settings_map": None,
    "settings_ts": 0.0,
    "last_release_ts": 0.0,
}


def invalidate_settings_cache():
    _CACHE["settings_map"] = None
    _CACHE["settings_ts"] = 0.0


class PooledPGConn:
    """ห่อหุ้ม Connection ของ PostgreSQL เพื่อนำกลับมาใช้ซ้ำ (Connection Pool) ลดเวลา Handshake 10 เท่า"""

    def __init__(self, conn=None):
        self.conn = conn or psycopg.connect(DATABASE_URL, row_factory=dict_row, connect_timeout=4)

    def _ensure_conn(self):
        if self.conn is None or self.conn.closed:
            self.conn = psycopg.connect(DATABASE_URL, row_factory=dict_row, connect_timeout=4)

    def execute(self, sql, params=()):
        self._ensure_conn()
        try:
            return self.conn.execute(sql, params)
        except psycopg.OperationalError:
            # กรณีสายหลุดหลังจากเปิดค้างไว้นาน ให้เชื่อมต่อใหม่แล้วรันซ้ำอัตโนมัติ
            self.conn = psycopg.connect(DATABASE_URL, row_factory=dict_row, connect_timeout=4)
            return self.conn.execute(sql, params)

    def commit(self):
        if self.conn and not self.conn.closed:
            self.conn.commit()

    def rollback(self):
        if self.conn and not self.conn.closed:
            self.conn.rollback()

    def release(self):
        if self.conn and not self.conn.closed:
            try:
                self.conn.rollback()
                with _PG_POOL_LOCK:
                    if len(_PG_POOL) < 4:
                        _PG_POOL.append(self.conn)
                        self.conn = None
                        return
            except Exception:
                pass
            try:
                self.conn.close()
            except Exception:
                pass
        self.conn = None


# ----------------------------------------------------------------------------
# ฐานข้อมูล (รองรับทั้ง Supabase PostgreSQL พร้อม Connection Pool และ SQLite)
# ----------------------------------------------------------------------------
def get_db():
    if "db" not in g:
        if USE_POSTGRES and psycopg is not None:
            raw_conn = None
            with _PG_POOL_LOCK:
                while _PG_POOL:
                    cand = _PG_POOL.pop()
                    if not cand.closed:
                        raw_conn = cand
                        break
            g.db = PooledPGConn(raw_conn)
        else:
            g.db = SQLiteCompatConn(DB_PATH)
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        if isinstance(db, PooledPGConn):
            db.release()
        else:
            db.close()


def seed_data(cur):
    now_str = datetime.now().strftime(DT_FMT)
    users = [
        ("admin", "ผู้ดูแลระบบ", "admin", "admin123", None, None),
        ("6801001", "สมชาย ใจดี (ตัวอย่าง)", "user", "user123", "DIT", 2),
        ("6801002", "สมหญิง รักกีฬา (ตัวอย่าง)", "user", "user123", "DIT", 3),
    ]
    for sid, name, role, pw, fac, yr in users:
        cur.execute(
            "INSERT INTO users (student_id, full_name, password_hash, role, faculty, year_level, created_at)"
            " VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (sid, name, generate_password_hash(pw), role, fac, yr, now_str),
        )

    for i in range(1, 5):
        cur.execute("INSERT INTO courts (name, is_open) VALUES (%s, 1)", (f"คอร์ท {i}",))

    for key, value, desc in DEFAULT_SETTINGS:
        cur.execute(
            "INSERT INTO settings (key, value, description) VALUES (%s, %s, %s)"
            " ON CONFLICT (key) DO NOTHING",
            (key, str(value), desc),
        )

    today = date.today()
    yday = (today - timedelta(days=1)).isoformat()
    tmrw = (today + timedelta(days=1)).isoformat()
    sample_bookings = [
        (2, 1, tmrw, 18, "booked"),
        (3, 2, tmrw, 19, "booked"),
        (2, 3, yday, 17, "checked_in"),
        (3, 4, yday, 18, "released"),
        (3, 1, yday, 19, "cancelled"),
    ]
    for uid, cid, d_str, h, st in sample_bookings:
        cur.execute(
            "INSERT INTO bookings (user_id, court_id, booking_date, start_hour, status, created_at)"
            " VALUES (%s, %s, %s, %s, %s, %s)",
            (uid, cid, d_str, h, st, now_str),
        )

    cur.execute(
        "INSERT INTO checkins (booking_id, result, checked_at) VALUES (3, 'in_range', %s)",
        (f"{yday} 17:02:00",),
    )


def init_sqlite_db():
    db = SQLiteCompatConn(DB_PATH)
    db.executescript(SQLITE_SCHEMA)
    existing_cols = [r[1] for r in db.execute("PRAGMA table_info(users)").fetchall()]
    for col, ddl in (("faculty", "TEXT"), ("year_level", "INTEGER")):
        if col not in existing_cols:
            db.execute(f"ALTER TABLE users ADD COLUMN {col} {ddl}")
    if db.execute("SELECT COUNT(*) AS cnt FROM users").fetchone()["cnt"] == 0:
        seed_data(db)
    for key, val, desc in ANNOUNCEMENT_DEFAULTS:
        db.execute(
            "INSERT INTO settings (key, value, description) VALUES (%s, %s, %s)"
            " ON CONFLICT (key) DO NOTHING",
            (key, val, desc),
        )
    db.commit()
    db.close()


def init_db():
    global USE_POSTGRES
    if DATABASE_URL and "xxxxx" not in DATABASE_URL and psycopg is not None:
        try:
            with psycopg.connect(DATABASE_URL, connect_timeout=4) as conn:
                with conn.cursor() as cur:
                    cur.execute(PG_SCHEMA)
                    cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS faculty TEXT")
                    cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS year_level INTEGER")
                    cur.execute("SELECT COUNT(*) AS cnt FROM users")
                    if cur.fetchone()[0] == 0:
                        seed_data(cur)
                    for key, val, desc in ANNOUNCEMENT_DEFAULTS:
                        cur.execute(
                            "INSERT INTO settings (key, value, description) VALUES (%s, %s, %s)"
                            " ON CONFLICT (key) DO NOTHING",
                            (key, val, desc),
                        )
                conn.commit()
            USE_POSTGRES = True
            return
        except Exception as exc:
            print(f"[DB Warning] ไม่สามารถเชื่อมต่อ Supabase ได้ ({exc}) -> สลับมาใช้ SQLite (booking.db) อัตโนมัติ")
    USE_POSTGRES = False
    init_sqlite_db()


def get_settings_map():
    if "settings_map" not in g:
        now_ts = time.time()
        if _CACHE["settings_map"] is not None and (now_ts - _CACHE["settings_ts"] < 10.0):
            g.settings_map = _CACHE["settings_map"]
        else:
            rows = get_db().execute("SELECT key, value FROM settings").fetchall()
            smap = {r["key"]: r["value"] for r in rows}
            _CACHE["settings_map"] = smap
            _CACHE["settings_ts"] = now_ts
            g.settings_map = smap
    return g.settings_map


def cfg(key):
    val = get_settings_map()[key]
    return float(val) if key in FLOAT_KEYS else int(float(val))


# ----------------------------------------------------------------------------
# เวลาและระยะทาง
# ----------------------------------------------------------------------------
def slot_start(date_str, hour):
    return datetime.strptime(date_str, "%Y-%m-%d") + timedelta(hours=hour)


def checkin_deadline(booking):
    start = slot_start(booking["booking_date"], booking["start_hour"])
    return start + timedelta(minutes=cfg("checkin_window_min"))


def release_expired_bookings():
    now_ts = time.time()
    if now_ts - _CACHE["last_release_ts"] < 30.0:
        return
    _CACHE["last_release_ts"] = now_ts
    db = get_db()
    now = datetime.now()
    rows = db.execute("SELECT * FROM bookings WHERE status = 'booked'").fetchall()
    changed = False
    for b in rows:
        if DEMO_MODE and b["booking_date"] == date.today().isoformat():
            continue
        if now > checkin_deadline(b):
            db.execute("UPDATE bookings SET status = 'released' WHERE id = %s", (b["id"],))
            changed = True
    if changed:
        db.commit()


def haversine_m(lat1, lng1, lat2, lng2):
    earth_radius_m = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    d_lat = math.sin((p2 - p1) / 2) ** 2
    d_lng = math.cos(p1) * math.cos(p2) * (math.sin(math.radians(lng2 - lng1) / 2) ** 2)
    return 2 * earth_radius_m * math.asin(math.sqrt(d_lat + d_lng))


# ----------------------------------------------------------------------------
# สิทธิ์การใช้งานและ Template Helpers
# ----------------------------------------------------------------------------
PUBLIC_ENDPOINTS = {"static", "index", "schedule", "roles", "login", "enter_guest", "set_lang"}


@app.before_request
def before_any_request():
    if request.endpoint == "static":
        return
    uid = session.get("user_id")
    g.user = (
        get_db().execute("SELECT * FROM users WHERE id = %s", (uid,)).fetchone()
        if uid
        else None
    )
    g.role = g.user["role"] if g.user else "guest"

    if not g.user and request.endpoint not in PUBLIC_ENDPOINTS:
        next_url = request.path if request.method == "GET" and request.path != "/" else None
        flash("กรุณาเข้าสู่ระบบก่อนใช้งานหน้านี้", "err")
        return redirect(url_for("login", next=next_url))

    if request.endpoint not in ("login", "enter_guest", "logout"):
        release_expired_bookings()


@app.context_processor
def inject_globals():
    role = g.get("role", "guest")
    smap = get_settings_map()
    announcement = {
        "active": smap.get("announcement_active", "1") == "1",
        "text": smap.get("announcement_text", "").strip(),
        "type": smap.get("announcement_type", "info"),
    }
    admin_notifs = []
    admin_notif_sig = ""
    admin_active_cnt = 0
    if role == "admin":
        try:
            admin_notifs = get_db().execute(
                "SELECT b.id, b.booking_date, b.start_hour, b.status, b.created_at,"
                " u.student_id, u.full_name, c.name AS court_name"
                " FROM bookings b"
                " JOIN users u ON u.id = b.user_id"
                " JOIN courts c ON c.id = b.court_id"
                " ORDER BY b.id DESC LIMIT 8"
            ).fetchall()
            admin_notif_sig = "|".join(f"{r['id']}:{r['status']}" for r in admin_notifs)
            admin_active_cnt = sum(1 for r in admin_notifs if r["status"] in ("booked", "checked_in"))
        except Exception:
            pass
    lang = session.get("lang", "th")
    login_welcome = session.pop("login_welcome", None) if request.endpoint != "static" else None
    nav_items = [
        (NAV_EN.get(p[1], p[0]) if lang == "en" else p[0], p[1], p[2], p[3])
        for p in PAGES
        if role in p[2] and p[3]
    ]
    return {
        "me": g.get("user"),
        "role": role,
        "lang": lang,
        "ROLE_TH": ROLE_EN if lang == "en" else ROLE_TH,
        "STATUS_TH": STATUS_EN if lang == "en" else STATUS_TH,
        "nav": nav_items,
        "demo": DEMO_MODE,
        "entered": request.endpoint != "login",
        "announcement": announcement,
        "admin_notifs": admin_notifs,
        "admin_notif_sig": admin_notif_sig,
        "admin_active_cnt": admin_active_cnt,
        "login_welcome": login_welcome,
    }


@app.route("/lang/<code>")
def set_lang(code):
    if code in ("th", "en"):
        session["lang"] = code
    nxt = request.referrer or url_for("index")
    return redirect(nxt)


@app.template_filter("ref_code")
def format_booking_ref(b):
    try:
        bid = int(b["id"]) if not isinstance(b, int) else b
        d_clean = str(b["booking_date"]).replace("-", "") if not isinstance(b, int) else "2026"
        return f"RSU-{d_clean[-4:]}-{bid:04d}"
    except Exception:
        return "RSU-PASS"


@app.template_filter("thai")
def format_thai_date(v):
    if isinstance(v, str):
        v = datetime.strptime(v[:10], "%Y-%m-%d")
    if session.get("lang") == "en":
        return f"{v.day}/{v.month}/{v.year}"
    return f"{v.day}/{v.month}/{v.year + 543}"


@app.template_filter("wd")
def format_thai_weekday(v):
    if session.get("lang") == "en":
        return ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"][v.weekday()]
    return ["จ.", "อ.", "พ.", "พฤ.", "ศ.", "ส.", "อา."][v.weekday()]


def require_roles(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if g.user is None:
                flash("กรุณาเข้าสู่ระบบก่อนใช้งานหน้านี้", "err")
                return redirect(url_for("login", next=request.path))
            if g.role not in roles:
                allowed_text = ", ".join(ROLE_TH[r] for r in roles)
                return (
                    render_template(
                        "msg.html",
                        title="บทบาทของคุณไม่มีสิทธิ์เข้าหน้านี้",
                        text=f"คุณเข้าสู่ระบบในฐานะ {ROLE_TH[g.role]} หน้านี้สำหรับ {allowed_text}",
                    ),
                    403,
                )
            return fn(*args, **kwargs)
        return wrapper
    return decorator


@app.errorhandler(404)
def page_not_found(_e):
    return render_template("msg.html", title="ไม่พบหน้านี้", text="ตรวจสอบที่อยู่ของหน้าอีกครั้ง"), 404


# ----------------------------------------------------------------------------
# หน้าทั่วไป
# ----------------------------------------------------------------------------
@app.route("/")
def index():
    db = get_db()
    today_str = date.today().isoformat()
    open_courts = db.execute("SELECT COUNT(*) AS cnt FROM courts WHERE is_open = 1").fetchone()["cnt"]
    taken = db.execute(
        "SELECT COUNT(*) AS cnt FROM bookings WHERE booking_date = %s AND status IN ('booked', 'checked_in')",
        (today_str,),
    ).fetchone()["cnt"]
    total = open_courts * (cfg("close_hour") - cfg("open_hour"))
    return render_template("index.html", open_courts=open_courts, total=total, taken=taken)


@app.route("/login", methods=["GET", "POST"])
def login():
    db = get_db()
    if request.method == "POST":
        sid = request.form.get("student_id", "").strip()
        pw = request.form.get("password", "")
        user = db.execute("SELECT * FROM users WHERE student_id = %s", (sid,)).fetchone()

        # รองรับนักศึกษา ม.รังสิต คนอื่นที่ใช้รหัสนักศึกษา 7 หลัก (จำลองเชื่อมระบบทะเบียนอัตโนมัติ)
        if not user and sid.isdigit() and len(sid) == 7:
            if len(pw) < 4:
                flash("การใช้งานครั้งแรก กรุณาตั้งรหัสผ่านอย่างน้อย 4 ตัวอักษร", "err")
                users = db.execute(
                    "SELECT student_id, full_name, role FROM users"
                    " WHERE student_id IN ('admin', '6801001', '6801002') ORDER BY id"
                ).fetchall()
                return render_template("login.html", users=users, demo_pw=DEMO_PW, guest_ok=ALLOW_GUEST)
            now_str = datetime.now().strftime(DT_FMT)
            db.execute(
                "INSERT INTO users (student_id, full_name, password_hash, role, faculty, year_level, created_at)"
                " VALUES (%s, %s, %s, 'user', 'DIT', NULL, %s)",
                (sid, f"นักศึกษา ม.รังสิต ({sid})", generate_password_hash(pw), now_str),
            )
            db.commit()
            user = db.execute("SELECT * FROM users WHERE student_id = %s", (sid,)).fetchone()
            session.clear()
            session["user_id"] = user["id"]
            session["login_welcome"] = {
                "name": user["full_name"],
                "role": ROLE_TH[user["role"]],
                "sid": user["student_id"],
                "is_new": True,
            }
            nxt = request.args.get("next", "")
            if nxt.startswith("/") and not nxt.startswith("//"):
                return redirect(nxt)
            return redirect(url_for("index"))

        if user and check_password_hash(user["password_hash"], pw):
            session.clear()
            session["user_id"] = user["id"]
            session["login_welcome"] = {
                "name": user["full_name"],
                "role": ROLE_TH[user["role"]],
                "sid": user["student_id"],
                "is_new": False,
            }
            nxt = request.args.get("next", "")
            if nxt.startswith("/") and not nxt.startswith("//"):
                return redirect(nxt)
            return redirect(url_for("index"))
        if not user:
            flash("ไม่พบบัญชีผู้ใช้ (นักศึกษา ม.รังสิต กรอกรหัส 7 หลัก เช่น 6801003 เพื่อเข้าสู่ระบบได้ทันที)", "err")
        else:
            flash("รหัสนักศึกษาหรือรหัสผ่านไม่ถูกต้อง", "err")

    users = db.execute(
        "SELECT student_id, full_name, role FROM users"
        " WHERE student_id IN ('admin', '6801001', '6801002') ORDER BY id"
    ).fetchall()
    return render_template("login.html", users=users, demo_pw=DEMO_PW, guest_ok=ALLOW_GUEST)


@app.post("/guest")
def enter_guest():
    if not ALLOW_GUEST:
        return redirect(url_for("login"))
    session.clear()
    session["guest"] = True
    flash("เข้าชมในฐานะผู้เยี่ยมชม (Guest) ดูตารางสนามได้อย่างเดียว", "ok")
    return redirect(url_for("index"))


@app.post("/logout")
def logout():
    session.clear()
    flash("ออกจากระบบแล้ว", "ok")
    return redirect(url_for("index"))


@app.route("/schedule")
def schedule():
    db = get_db()
    today = date.today()
    min_date = today - timedelta(days=30)
    max_date = today + timedelta(days=6)
    try:
        selected_date = date.fromisoformat(request.args.get("date", ""))
    except ValueError:
        selected_date = today
    selected_date = min(max(selected_date, min_date), max_date)
    ds = selected_date.isoformat()

    courts = db.execute("SELECT * FROM courts ORDER BY id").fetchall()
    hours = list(range(cfg("open_hour"), cfg("close_hour")))

    taken = {
        (b["court_id"], b["start_hour"]): b
        for b in db.execute(
            "SELECT b.*, u.student_id, u.full_name, u.faculty, u.year_level FROM bookings b"
            " JOIN users u ON u.id = b.user_id"
            " WHERE b.booking_date = %s AND b.status IN ('booked', 'checked_in')",
            (ds,),
        ).fetchall()
    }
    blocked = {
        (r["court_id"], r["start_hour"]): (r["reason"] or "").strip()
        for r in db.execute(
            "SELECT court_id, start_hour, reason FROM blocked_slots WHERE booking_date = %s",
            (ds,),
        ).fetchall()
    }

    cells = {}
    cell_info = {}
    for c in courts:
        for h in hours:
            b = taken.get((c["id"], h))
            label = ""
            b_status = ""
            if b:
                b_status = b["status"]
                is_mine = g.user is not None and b["user_id"] == g.user["id"]
                state = "mine" if is_mine else "booked"
                if g.role == "admin":
                    if not is_mine:
                        label = b["student_id"]
                    cell_info[f"{c['id']}-{h}"] = {
                        "ref": format_booking_ref(b),
                        "sid": b["student_id"],
                        "name": b["full_name"],
                        "faculty": b["faculty"] or "DIT",
                        "year": f"ปี {b['year_level']}" if b["year_level"] else "-",
                        "status": (STATUS_EN if session.get("lang") == "en" else STATUS_TH).get(b["status"], b["status"]),
                    }
            elif not c["is_open"]:
                state = "closed"
                label = "ปิดให้บริการคอร์ทชั่วคราว"
            elif (c["id"], h) in blocked:
                state = "closed"
                label = blocked[(c["id"], h)] or "ปิดซ่อมบำรุง / งดให้บริการชั่วคราว"
            elif ds < today.isoformat():
                state = "past"
            else:
                state = "free"
            cells[f"{c['id']}-{h}"] = (state, label, b_status)

    days = [today + timedelta(days=i) for i in range(7)]
    current_hour = None

    free_count = sum(1 for v in cells.values() if v[0] == "free")
    booked_count = sum(1 for v in cells.values() if v[0] in ("booked", "mine"))

    my_booked_hours = 0
    max_hours = cfg("max_hours_per_day")
    if g.user is not None:
        my_booked_hours = db.execute(
            "SELECT COUNT(*) AS cnt FROM bookings"
            " WHERE user_id = %s AND booking_date = %s AND status IN ('booked', 'checked_in')",
            (g.user["id"], ds),
        ).fetchone()["cnt"]

    return render_template(
        "schedule.html",
        courts=courts,
        hours=hours,
        cells=cells,
        cell_info=cell_info,
        ds=ds,
        days=days,
        d=selected_date,
        current_hour=current_hour,
        free_count=free_count,
        booked_count=booked_count,
        my_booked_hours=my_booked_hours,
        max_hours=max_hours,
        is_past_date=selected_date < today,
        min_date=min_date.isoformat(),
        max_date=max_date.isoformat(),
    )


@app.route("/roles")
def roles():
    return redirect(url_for("index"))


# ----------------------------------------------------------------------------
# การจอง ยกเลิก เช็กอิน
# ----------------------------------------------------------------------------
@app.post("/book")
@require_roles("user", "admin")
def book():
    db = get_db()
    try:
        cid = int(request.form["court_id"])
        h = int(request.form["hour"])
        ds = date.fromisoformat(request.form["date"]).isoformat()
    except (KeyError, ValueError):
        flash("ข้อมูลการจองไม่ถูกต้อง", "err")
        return redirect(url_for("schedule"))

    back = redirect(url_for("schedule", date=ds))
    court = db.execute("SELECT * FROM courts WHERE id = %s", (cid,)).fetchone()
    if not court or not court["is_open"]:
        flash("คอร์ทนี้ปิดให้บริการ", "err")
        return back
    if not (cfg("open_hour") <= h < cfg("close_hour")):
        flash("ช่วงเวลานี้อยู่นอกเวลาเปิดสนาม", "err")
        return back
    if db.execute(
        "SELECT 1 FROM blocked_slots WHERE court_id = %s AND booking_date = %s AND start_hour = %s",
        (cid, ds, h),
    ).fetchone():
        flash("ช่วงเวลานี้ถูกปิดไม่ให้จอง", "err")
        return back

    if ds < date.today().isoformat():
        flash("วันที่เลือกผ่านไปแล้ว", "err")
        return back

    booked_hours = db.execute(
        "SELECT COUNT(*) AS cnt FROM bookings"
        " WHERE user_id = %s AND booking_date = %s AND status IN ('booked', 'checked_in')",
        (g.user["id"], ds),
    ).fetchone()["cnt"]
    if booked_hours >= cfg("max_hours_per_day"):
        flash(f"จองได้ไม่เกิน {cfg('max_hours_per_day')} ชั่วโมงต่อวัน", "err")
        return back

    try:
        db.execute(
            "INSERT INTO bookings (user_id, court_id, booking_date, start_hour, status, created_at)"
            " VALUES (%s, %s, %s, %s, 'booked', %s)",
            (g.user["id"], cid, ds, h, datetime.now().strftime(DT_FMT)),
        )
        db.commit()
        flash(f"จอง{court['name']} วันที่ {format_thai_date(ds)} เวลา {h:02d}:00 น. สำเร็จ!", "ok")
    except DBIntegrityError:
        db.rollback()
        flash("ช่วงเวลานี้เพิ่งถูกจองไปแล้ว", "err")
    return back


@app.route("/my-bookings")
@require_roles("user", "admin")
def my_bookings():
    rows = get_db().execute(
        "SELECT b.*, c.name AS court_name FROM bookings b"
        " JOIN courts c ON c.id = b.court_id"
        " WHERE b.user_id = %s ORDER BY b.booking_date DESC, b.start_hour DESC",
        (g.user["id"],),
    ).fetchall()

    now = datetime.now()
    today_str = date.today().isoformat()
    win = timedelta(minutes=cfg("checkin_window_min"))
    active_items = []
    history_items = []

    for b in rows:
        start = slot_start(b["booking_date"], b["start_hour"])
        deadline = checkin_deadline(b)
        created_dt = None
        try:
            created_dt = datetime.strptime(b["created_at"], DT_FMT)
        except (ValueError, TypeError):
            pass
        within_grace = created_dt and (now - created_dt <= timedelta(minutes=5))

        can_cancel = (
            b["status"] == "booked"
            and (DEMO_MODE or now <= start - timedelta(minutes=cfg("cancel_before_min")) or within_grace)
        )
        can_checkin = b["status"] == "booked" and (DEMO_MODE or (start - win) <= now <= deadline)

        remaining_sec = int((deadline - now).total_seconds()) if can_checkin else 0
        remaining_min = math.ceil(remaining_sec / 60) if remaining_sec > 0 else 0

        item = {
            "b": b,
            "can_cancel": can_cancel,
            "can_checkin": can_checkin,
            "checkin_from": (start - win).strftime("%H:%M"),
            "checkin_until": deadline.strftime("%H:%M"),
            "remaining_min": remaining_min,
            "within_grace": within_grace,
            "is_today": b["booking_date"] == today_str,
            "is_future": b["booking_date"] >= today_str and b["status"] in ("booked", "checked_in"),
        }

        if item["is_future"]:
            active_items.append(item)
        else:
            history_items.append(item)

    return render_template(
        "my_bookings.html",
        active_items=active_items,
        history_items=history_items,
        items=active_items + history_items,
    )


@app.post("/cancel/<int:bid>")
@require_roles("user", "admin")
def cancel(bid):
    db = get_db()
    b = db.execute("SELECT * FROM bookings WHERE id = %s", (bid,)).fetchone()
    to_admin = request.form.get("from") == "admin" and g.role == "admin"
    target_date = request.form.get("date") or (b["booking_date"] if b else "")
    back = redirect(url_for("admin", date=target_date)) if to_admin else redirect(url_for("my_bookings"))

    if not b:
        flash("ไม่พบรายการจอง", "err")
        return back
    if g.role != "admin" and b["user_id"] != g.user["id"]:
        flash("ไม่มีสิทธิ์ยกเลิกการจองของผู้อื่น", "err")
        return back
    if b["status"] != "booked":
        flash("รายการนี้ยกเลิกไม่ได้แล้ว", "err")
        return back

    min_cancel_time = slot_start(b["booking_date"], b["start_hour"]) - timedelta(
        minutes=cfg("cancel_before_min")
    )
    created_dt = None
    try:
        created_dt = datetime.strptime(b["created_at"], DT_FMT)
    except (ValueError, TypeError):
        pass
    within_grace = created_dt and (datetime.now() - created_dt <= timedelta(minutes=5))

    if not DEMO_MODE and g.role != "admin" and datetime.now() > min_cancel_time and not within_grace:
        flash(f"ยกเลิกได้ก่อนเริ่มเล่นไม่น้อยกว่า {cfg('cancel_before_min')} นาที (หรือภายใน 5 นาทีหลังการจอง)", "err")
        return back

    db.execute("UPDATE bookings SET status = 'cancelled' WHERE id = %s", (bid,))
    db.commit()
    flash("ยกเลิกการจองเรียบร้อยแล้ว ช่องเวลานี้กลับมาว่างอีกครั้ง", "ok")
    return back


@app.post("/checkin/<int:bid>")
@require_roles("user", "admin")
def checkin(bid):
    db = get_db()
    data = request.get_json(silent=True) or {}
    b = db.execute(
        "SELECT * FROM bookings WHERE id = %s AND user_id = %s", (bid, g.user["id"])
    ).fetchone()
    if not b:
        return jsonify(ok=False, message="ไม่พบการจองของคุณ"), 404
    if b["status"] != "booked":
        return (
            jsonify(ok=False, message=f"สถานะปัจจุบันคือ “{STATUS_TH[b['status']]}” จึงเช็กอินไม่ได้"),
            400,
        )

    now = datetime.now()
    opens = slot_start(b["booking_date"], b["start_hour"]) - timedelta(
        minutes=cfg("checkin_window_min")
    )
    if not DEMO_MODE and now < opens:
        return jsonify(ok=False, message=f"เช็กอินได้ตั้งแต่ {opens.strftime('%H:%M')} น."), 400
    if not DEMO_MODE and now > checkin_deadline(b):
        db.execute("UPDATE bookings SET status = 'released' WHERE id = %s AND status = 'booked'", (bid,))
        db.commit()
        return jsonify(ok=False, message="เลยเวลาเช็กอิน ระบบปล่อยสนามให้ผู้อื่นแล้ว"), 400

    flat, flng = cfg("facility_lat"), cfg("facility_lng")
    mode = data.get("mode")
    if mode == "sim_in" and DEMO_MODE:
        lat, lng = flat, flng
    elif mode == "sim_out" and DEMO_MODE:
        lat, lng = flat + 0.05, flng
    else:
        try:
            lat, lng = float(data["lat"]), float(data["lng"])
        except (KeyError, TypeError, ValueError):
            return jsonify(ok=False, message="ไม่ได้รับพิกัดตำแหน่งจากอุปกรณ์ กรุณาอนุญาตการเข้าถึงตำแหน่ง"), 400

    dist = haversine_m(lat, lng, flat, flng)
    in_range = dist <= cfg("checkin_radius_m")

    db.execute(
        "INSERT INTO checkins (booking_id, result, checked_at) VALUES (%s, %s, %s)",
        (bid, "in_range" if in_range else "out_of_range", now.strftime(DT_FMT)),
    )
    if in_range:
        cur = db.execute(
            "UPDATE bookings SET status = 'checked_in' WHERE id = %s AND status = 'booked'",
            (bid,),
        )
        if cur.rowcount == 0:
            db.rollback()
            return jsonify(ok=False, message="รายการนี้ถูกอัปเดตไปแล้ว"), 409
    db.commit()

    msg = (
        f"เช็กอินสำเร็จ! ยืนยันว่าคุณอยู่ในบริเวณสนาม (ระยะห่าง {round(dist)} ม.)"
        if in_range
        else f"อยู่นอกรัศมีสนาม (ตรวจพบ {round(dist)} ม. > รัศมีที่อนุญาต {cfg('checkin_radius_m')} ม.) เช็กอินไม่สำเร็จ"
    )
    return jsonify(
        ok=True,
        in_range=in_range,
        distance=round(dist),
        max_radius=cfg("checkin_radius_m"),
        message=msg,
    )


# ----------------------------------------------------------------------------
# ผู้ดูแลระบบ (Admin) & ฐานข้อมูล
# ----------------------------------------------------------------------------
@app.route("/admin")
@require_roles("admin")
def admin():
    db = get_db()
    try:
        selected_date = date.fromisoformat(request.args.get("date", ""))
    except ValueError:
        selected_date = date.today()

    bookings = db.execute(
        "SELECT b.*, u.student_id, u.full_name, c.name AS court_name,"
        " (SELECT MAX(ck.checked_at) FROM checkins ck WHERE ck.booking_id = b.id AND ck.result = 'in_range') AS checked_at"
        " FROM bookings b"
        " JOIN users u ON u.id = b.user_id"
        " JOIN courts c ON c.id = b.court_id"
        " WHERE b.booking_date = %s ORDER BY b.court_id, b.start_hour",
        (selected_date.isoformat(),),
    ).fetchall()
    courts = db.execute("SELECT * FROM courts ORDER BY id").fetchall()
    stats = {
        "users": db.execute("SELECT COUNT(*) AS cnt FROM users WHERE role = 'user'").fetchone()["cnt"],
        "active": db.execute(
            "SELECT COUNT(*) AS cnt FROM bookings WHERE status IN ('booked', 'checked_in')"
        ).fetchone()["cnt"],
        "released": db.execute(
            "SELECT COUNT(*) AS cnt FROM bookings WHERE status = 'released'"
        ).fetchone()["cnt"],
    }
    settings_map = get_settings_map()
    setting_rows = [(k, settings_map[k], desc) for k, _v, desc in DEFAULT_SETTINGS]
    blocked = db.execute(
        "SELECT s.*, c.name AS court_name FROM blocked_slots s"
        " JOIN courts c ON c.id = s.court_id"
        " WHERE s.booking_date >= %s ORDER BY s.booking_date, s.start_hour, s.court_id",
        (date.today().isoformat(),),
    ).fetchall()

    return render_template(
        "admin.html",
        d=selected_date,
        bookings=bookings,
        courts=courts,
        stats=stats,
        setting_rows=setting_rows,
        blocked=blocked,
        hours=list(range(cfg("open_hour"), cfg("close_hour"))),
    )


def compute_analytics(db):
    court_rows = db.execute(
        "SELECT c.id, c.name,"
        " COUNT(b.id) AS total_cnt,"
        " SUM(CASE WHEN b.status IN ('booked', 'checked_in') THEN 1 ELSE 0 END) AS active_cnt"
        " FROM courts c LEFT JOIN bookings b ON b.court_id = c.id"
        " GROUP BY c.id ORDER BY c.id"
    ).fetchall()
    max_court_cnt = max((r["total_cnt"] for r in court_rows), default=0) or 1
    court_analytics = [
        {
            "name": r["name"],
            "total": r["total_cnt"],
            "active": r["active_cnt"] or 0,
            "pct": round(100 * r["total_cnt"] / max_court_cnt) if r["total_cnt"] else 0,
        }
        for r in court_rows
    ]

    hour_rows = db.execute(
        "SELECT start_hour, COUNT(*) AS cnt FROM bookings"
        " WHERE status != 'cancelled'"
        " GROUP BY start_hour ORDER BY start_hour"
    ).fetchall()
    hour_map = {r["start_hour"]: r["cnt"] for r in hour_rows}
    open_h, close_h = cfg("open_hour"), cfg("close_hour")
    max_hour_cnt = max(hour_map.values(), default=0) or 1
    hour_analytics = [
        {
            "hour": h,
            "label": f"{h:02d}:00",
            "count": hour_map.get(h, 0),
            "pct": round(100 * hour_map.get(h, 0) / max_hour_cnt) if hour_map.get(h, 0) else 0,
        }
        for h in range(open_h, close_h)
    ]
    peak_hour_item = max(hour_analytics, key=lambda x: x["count"], default=None)
    peak_hour_label = (
        f"{peak_hour_item['label']} – {peak_hour_item['hour']+1:02d}:00 น."
        if peak_hour_item and peak_hour_item["count"] > 0
        else "ยังไม่มีข้อมูล"
    )

    status_counts = {
        r["status"]: r["cnt"]
        for r in db.execute("SELECT status, COUNT(*) AS cnt FROM bookings GROUP BY status").fetchall()
    }
    total_all = sum(status_counts.values())
    checked_cnt = status_counts.get("checked_in", 0)
    released_cnt = status_counts.get("released", 0)
    booked_cnt = status_counts.get("booked", 0)
    cancelled_cnt = status_counts.get("cancelled", 0)
    finished_cnt = checked_cnt + released_cnt
    attendance_rate = round(100 * checked_cnt / finished_cnt) if finished_cnt > 0 else 100

    return {
        "courts": court_analytics,
        "hours": hour_analytics,
        "peak_hour": peak_hour_label,
        "total_all": total_all,
        "checked_in": checked_cnt,
        "booked": booked_cnt,
        "released": released_cnt,
        "cancelled": cancelled_cnt,
        "attendance_rate": attendance_rate,
    }


@app.route("/admin/analytics")
@require_roles("admin")
def analytics_page():
    db = get_db()
    stats = {
        "users": db.execute("SELECT COUNT(*) AS cnt FROM users WHERE role = 'user'").fetchone()["cnt"],
        "active": db.execute(
            "SELECT COUNT(*) AS cnt FROM bookings WHERE status IN ('booked', 'checked_in')"
        ).fetchone()["cnt"],
        "released": db.execute(
            "SELECT COUNT(*) AS cnt FROM bookings WHERE status = 'released'"
        ).fetchone()["cnt"],
    }
    courts_count = db.execute("SELECT COUNT(*) AS cnt FROM courts").fetchone()["cnt"]
    return render_template(
        "analytics.html",
        stats=stats,
        courts_count=courts_count,
        analytics=compute_analytics(db),
    )


@app.post("/admin/announcement")
@require_roles("admin")
def save_announcement():
    active = "1" if request.form.get("announcement_active") == "1" else "0"
    text = request.form.get("announcement_text", "").strip()[:300]
    atype = request.form.get("announcement_type", "info")
    if atype not in ("info", "warn", "promo"):
        atype = "info"
    db = get_db()
    for k, v in (
        ("announcement_active", active),
        ("announcement_text", text),
        ("announcement_type", atype),
    ):
        db.execute(
            "INSERT INTO settings (key, value, description) VALUES (%s, %s, '')"
            " ON CONFLICT(key) DO UPDATE SET value = EXCLUDED.value",
            (k, v),
        )
    db.commit()
    g.pop("settings_map", None)
    invalidate_settings_cache()
    flash("บันทึกแถบประกาศข่าวสารเรียบร้อยแล้ว", "ok")
    return redirect(url_for("admin"))


@app.post("/admin/checkin/<int:bid>")
@require_roles("admin")
def admin_checkin(bid):
    db = get_db()
    b = db.execute("SELECT * FROM bookings WHERE id = %s", (bid,)).fetchone()
    target_date = request.form.get("date") or (b["booking_date"] if b else "")
    back = redirect(url_for("admin", date=target_date)) if target_date else redirect(url_for("admin"))
    if not b:
        flash("ไม่พบรายการจอง", "err")
        return back
    if b["status"] != "booked":
        flash("รายการนี้ไม่อยู่ในสถานะรอเช็กอิน", "err")
        return back
    now_str = datetime.now().strftime(DT_FMT)
    db.execute(
        "INSERT INTO checkins (booking_id, result, checked_at) VALUES (%s, 'in_range', %s)",
        (bid, now_str),
    )
    db.execute("UPDATE bookings SET status = 'checked_in' WHERE id = %s", (bid,))
    db.commit()
    flash("ยืนยันการเช็กอินเข้าใช้สนามเรียบร้อยแล้ว", "ok")
    return back


@app.route("/admin/export-csv")
@require_roles("admin")
def export_csv():
    db = get_db()
    scope = request.args.get("scope", "all")
    target_date = request.args.get("date", "")

    if scope == "date" and target_date:
        rows = db.execute(
            "SELECT b.id, b.booking_date, b.start_hour, c.name AS court_name,"
            " u.student_id, u.full_name, u.faculty, u.year_level, b.status, b.created_at"
            " FROM bookings b"
            " JOIN users u ON u.id = b.user_id"
            " JOIN courts c ON c.id = b.court_id"
            " WHERE b.booking_date = %s"
            " ORDER BY b.booking_date DESC, b.start_hour ASC, b.court_id ASC",
            (target_date,),
        ).fetchall()
        filename = f"rsu_badminton_bookings_{target_date}.csv"
    else:
        rows = db.execute(
            "SELECT b.id, b.booking_date, b.start_hour, c.name AS court_name,"
            " u.student_id, u.full_name, u.faculty, u.year_level, b.status, b.created_at"
            " FROM bookings b"
            " JOIN users u ON u.id = b.user_id"
            " JOIN courts c ON c.id = b.court_id"
            " ORDER BY b.booking_date DESC, b.start_hour ASC, b.court_id ASC"
        ).fetchall()
        filename = f"rsu_badminton_all_bookings_{date.today().isoformat()}.csv"

    buf = io.StringIO()
    buf.write("\ufeff")
    writer = csv.writer(buf)
    writer.writerow([
        "รหัสอ้างอิง (Booking Ref)",
        "วันที่จอง",
        "ช่วงเวลา",
        "คอร์ทสนาม",
        "รหัสนักศึกษา",
        "ชื่อ-นามสกุล",
        "คณะ/สาขา",
        "ชั้นปี",
        "สถานะการจอง",
        "วันเวลาที่ทำรายการ",
    ])
    for r in rows:
        d_clean = str(r["booking_date"]).replace("-", "")[-4:]
        ref_code = f"RSU-{d_clean}-{int(r['id']):04d}"
        time_slot = f"{int(r['start_hour']):02d}:00 - {int(r['start_hour'])+1:02d}:00 น."
        writer.writerow([
            ref_code,
            format_thai_date(r["booking_date"]),
            time_slot,
            r["court_name"],
            r["student_id"],
            r["full_name"],
            r["faculty"] or "-",
            r["year_level"] or "-",
            STATUS_TH.get(r["status"], r["status"]),
            r["created_at"],
        ])

    return Response(
        buf.getvalue(),
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.post("/admin/block")
@require_roles("admin")
def block_slot():
    db = get_db()
    try:
        cid = int(request.form["court_id"])
        h = int(request.form["hour"])
        ds = date.fromisoformat(request.form["date"]).isoformat()
        if not (0 <= h <= 23):
            raise ValueError()
    except (KeyError, ValueError):
        flash("ข้อมูลไม่ถูกต้อง เลือกคอร์ท วันที่ และชั่วโมงให้ครบ", "err")
        return redirect(url_for("admin"))

    busy = db.execute(
        "SELECT 1 FROM bookings"
        " WHERE court_id = %s AND booking_date = %s AND start_hour = %s AND status IN ('booked', 'checked_in')",
        (cid, ds, h),
    ).fetchone()
    if busy:
        flash("ช่องนี้มีการจองอยู่ ให้ยกเลิกการจองก่อนจึงจะปิดช่องได้", "err")
        return redirect(url_for("admin", date=ds))

    try:
        db.execute(
            "INSERT INTO blocked_slots (court_id, booking_date, start_hour, reason) VALUES (%s, %s, %s, %s)"
            " ON CONFLICT (court_id, booking_date, start_hour) DO UPDATE SET reason = EXCLUDED.reason",
            (cid, ds, h, request.form.get("reason", "").strip()),
        )
        db.commit()
        flash("บันทึกการปิดช่องเวลาและสาเหตุเรียบร้อยแล้ว", "ok")
    except DBIntegrityError:
        db.rollback()
        flash("ไม่พบคอร์ทที่เลือก", "err")
    return redirect(url_for("admin", date=ds))


@app.post("/admin/unblock/<int:sid>")
@require_roles("admin")
def unblock_slot(sid):
    db = get_db()
    slot = db.execute("SELECT booking_date FROM blocked_slots WHERE id = %s", (sid,)).fetchone()
    target_date = slot["booking_date"] if slot else None
    db.execute("DELETE FROM blocked_slots WHERE id = %s", (sid,))
    db.commit()
    flash("เปิดช่องให้จองได้อีกครั้งแล้ว", "ok")
    return redirect(url_for("admin", date=target_date) if target_date else url_for("admin"))


@app.post("/admin/courts/<int:cid>/toggle")
@require_roles("admin")
def toggle_court(cid):
    db = get_db()
    db.execute("UPDATE courts SET is_open = 1 - is_open WHERE id = %s", (cid,))
    db.commit()
    flash("เปลี่ยนสถานะคอร์ทแล้ว", "ok")
    target_date = request.form.get("date") or request.args.get("date")
    return redirect(url_for("admin", date=target_date) if target_date else url_for("admin"))


@app.post("/admin/courts/add")
@require_roles("admin")
def add_court():
    name = request.form.get("name", "").strip()
    if not name:
        flash("กรุณาระบุชื่อคอร์ท", "err")
        return redirect(url_for("admin"))
    db = get_db()
    try:
        db.execute("INSERT INTO courts (name, is_open) VALUES (%s, 1)", (name,))
        db.commit()
        flash(f"เพิ่ม {name} สำเร็จ", "ok")
    except DBIntegrityError:
        db.rollback()
        flash(f"มีคอร์ทชื่อ “{name}” อยู่แล้ว", "err")
    return redirect(url_for("admin"))


@app.post("/admin/courts/<int:cid>/delete")
@require_roles("admin")
def delete_court(cid):
    db = get_db()
    c = db.execute("SELECT * FROM courts WHERE id = %s", (cid,)).fetchone()
    if not c:
        flash("ไม่พบคอร์ทที่ต้องการลบ", "err")
        return redirect(url_for("admin"))
    has_b = db.execute("SELECT 1 FROM bookings WHERE court_id = %s", (cid,)).fetchone()
    if has_b:
        flash(f"ไม่สามารถลบ {c['name']} ได้เนื่องจากมีประวัติการจองอยู่ (สามารถเลือกปิดคอร์ทแทนได้)", "err")
        return redirect(url_for("admin"))
    db.execute("DELETE FROM courts WHERE id = %s", (cid,))
    db.commit()
    flash(f"ลบ {c['name']} แล้ว", "ok")
    return redirect(url_for("admin"))


@app.post("/admin/settings")
@require_roles("admin")
def save_settings():
    new_vals = {}
    try:
        for key, _v, _d in DEFAULT_SETTINGS:
            raw = request.form[key].strip()
            new_vals[key] = float(raw) if key in FLOAT_KEYS else int(raw)
        if not (0 <= new_vals["open_hour"] < new_vals["close_hour"] <= 24):
            raise ValueError()
        if new_vals["max_hours_per_day"] < 1 or new_vals["checkin_radius_m"] <= 0:
            raise ValueError()
        if new_vals["cancel_before_min"] < 0 or new_vals["checkin_window_min"] < 0:
            raise ValueError()
        if not (-90 <= new_vals["facility_lat"] <= 90 and -180 <= new_vals["facility_lng"] <= 180):
            raise ValueError()
    except (KeyError, ValueError):
        flash("ค่าที่กรอกไม่ถูกต้อง ตรวจสอบเวลาเปิด-ปิดและตัวเลขอีกครั้ง", "err")
        return redirect(url_for("admin"))

    db = get_db()
    for key, val in new_vals.items():
        db.execute("UPDATE settings SET value = %s WHERE key = %s", (str(val), key))
    db.commit()
    g.pop("settings_map", None)
    invalidate_settings_cache()
    flash("บันทึกการตั้งค่าแล้ว", "ok")
    return redirect(url_for("admin"))


@app.route("/database")
@require_roles("admin")
def database():
    return redirect(url_for("admin"))


def _unused_database_removed():
    db = get_db()
    if USE_POSTGRES:
        names = [
            r["table_name"]
            for r in db.execute(
                "SELECT table_name FROM information_schema.tables"
                " WHERE table_schema = 'public' AND table_type = 'BASE TABLE'"
                " ORDER BY table_name"
            ).fetchall()
        ]
        tables = []
        for name in names:
            cols = [
                r["column_name"]
                for r in db.execute(
                    "SELECT column_name FROM information_schema.columns"
                    " WHERE table_schema = 'public' AND table_name = %s"
                    " ORDER BY ordinal_position",
                    (name,),
                ).fetchall()
            ]
            rows = db.execute(f'SELECT * FROM "{name}" LIMIT 200').fetchall()
            count = db.execute(f'SELECT COUNT(*) AS cnt FROM "{name}"').fetchone()["cnt"]
            tables.append(
                {
                    "name": name,
                    "cols": cols,
                    "rows": rows,
                    "count": count,
                    "sql": "",
                    "desc": TABLE_DESC.get(name, ""),
                }
            )
        indexes = [
            r["indexdef"]
            for r in db.execute(
                "SELECT indexdef FROM pg_indexes WHERE schemaname = 'public'"
            ).fetchall()
        ]
    else:
        names = [
            r["name"]
            for r in db.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            ).fetchall()
        ]
        tables = []
        for name in names:
            cols = [c["name"] for c in db.execute(f'PRAGMA table_info("{name}")').fetchall()]
            rows = db.execute(f'SELECT * FROM "{name}" LIMIT 200').fetchall()
            count = db.execute(f'SELECT COUNT(*) AS cnt FROM "{name}"').fetchone()["cnt"]
            sql = db.execute("SELECT sql FROM sqlite_master WHERE name = %s", (name,)).fetchone()["sql"]
            tables.append(
                {
                    "name": name,
                    "cols": cols,
                    "rows": rows,
                    "count": count,
                    "sql": sql,
                    "desc": TABLE_DESC.get(name, ""),
                }
            )
        indexes = [
            r["sql"]
            for r in db.execute("SELECT sql FROM sqlite_master WHERE type = 'index' AND sql IS NOT NULL").fetchall()
        ]
    return render_template("database.html", tables=tables, indexes=indexes)


# ----------------------------------------------------------------------------
# โปรไฟล์และจัดการนักศึกษา
# ----------------------------------------------------------------------------
@app.route("/profile", methods=["GET", "POST"])
@require_roles("user", "admin")
def profile():
    db = get_db()
    if request.method == "POST":
        if request.form.get("form") == "info":
            faculty = request.form.get("faculty", "").strip()[:80] or None
            try:
                year = int(request.form.get("year_level") or 0)
            except ValueError:
                year = 0
            db.execute(
                "UPDATE users SET faculty = %s, year_level = %s WHERE id = %s",
                (faculty, year if 1 <= year <= 8 else None, g.user["id"]),
            )
            db.commit()
            flash("บันทึกโปรไฟล์แล้ว", "ok")
        else:
            cur = request.form.get("current", "")
            new_pw = request.form.get("new", "")
            confirm_pw = request.form.get("confirm", "")
            if not check_password_hash(g.user["password_hash"], cur):
                flash("รหัสผ่านปัจจุบันไม่ถูกต้อง", "err")
            elif len(new_pw) < 6:
                flash("รหัสผ่านใหม่ต้องยาวอย่างน้อย 6 ตัวอักษร", "err")
            elif new_pw != confirm_pw:
                flash("รหัสผ่านใหม่สองช่องไม่ตรงกัน", "err")
            else:
                db.execute(
                    "UPDATE users SET password_hash = %s WHERE id = %s",
                    (generate_password_hash(new_pw), g.user["id"]),
                )
                db.commit()
                flash("เปลี่ยนรหัสผ่านแล้ว", "ok")
        return redirect(url_for("profile"))

    stats = {
        r["status"]: r["n"]
        for r in db.execute(
            "SELECT status, COUNT(*) AS n FROM bookings WHERE user_id = %s GROUP BY status",
            (g.user["id"],),
        ).fetchall()
    }
    came = stats.get("checked_in", 0)
    missed = stats.get("released", 0)
    rate = round(100 * came / (came + missed)) if (came + missed) else None
    return render_template(
        "profile.html",
        stats=stats,
        total=sum(stats.values()),
        rate=rate,
        max_hours=cfg("max_hours_per_day"),
        checkin_window=cfg("checkin_window_min"),
        cancel_before=cfg("cancel_before_min"),
    )


@app.route("/admin/students")
@require_roles("admin")
def students():
    rows = get_db().execute(
        "SELECT u.*,"
        " (SELECT COUNT(*) FROM bookings b WHERE b.user_id = u.id) AS total,"
        " (SELECT COUNT(*) FROM bookings b WHERE b.user_id = u.id AND b.status = 'released') AS missed"
        " FROM users u WHERE u.role = 'user' ORDER BY u.student_id"
    ).fetchall()
    return render_template("students.html", rows=rows)


@app.post("/admin/students/add")
@require_roles("admin")
def add_student():
    f = request.form
    sid = f.get("student_id", "").strip()
    name = f.get("full_name", "").strip()
    pw = f.get("password", "")
    try:
        year = int(f.get("year_level") or 0)
    except ValueError:
        year = 0

    if not sid or not name or len(pw) < 6:
        flash("กรอกรหัส ชื่อ และรหัสผ่านอย่างน้อย 6 ตัวอักษรให้ครบ", "err")
        return redirect(url_for("students"))

    db = get_db()
    try:
        db.execute(
            "INSERT INTO users (student_id, full_name, password_hash, role, faculty, year_level, created_at)"
            " VALUES (%s, %s, %s, 'user', %s, %s, %s)",
            (
                sid,
                name,
                generate_password_hash(pw),
                f.get("faculty", "").strip()[:80] or None,
                year if 1 <= year <= 8 else None,
                datetime.now().strftime(DT_FMT),
            ),
        )
        db.commit()
        flash(f"เพิ่มบัญชี {sid} แล้ว", "ok")
    except DBIntegrityError:
        db.rollback()
        flash(f"รหัส {sid} มีอยู่ในระบบแล้ว", "err")
    return redirect(url_for("students"))


@app.post("/admin/students/<int:uid>/reset")
@require_roles("admin")
def reset_student_password(uid):
    pw = request.form.get("password", "")
    db = get_db()
    if len(pw) < 6:
        flash("รหัสผ่านใหม่ต้องยาวอย่างน้อย 6 ตัวอักษร", "err")
    elif db.execute(
        "UPDATE users SET password_hash = %s WHERE id = %s AND role = 'user'",
        (generate_password_hash(pw), uid),
    ).rowcount:
        db.commit()
        flash("รีเซ็ตรหัสผ่านแล้ว", "ok")
    else:
        flash("ไม่พบบัญชีนักศึกษา", "err")
    return redirect(url_for("students"))


@app.post("/admin/students/<int:uid>/delete")
@require_roles("admin")
def delete_student(uid):
    db = get_db()
    u = db.execute("SELECT * FROM users WHERE id = %s AND role = 'user'", (uid,)).fetchone()
    if not u:
        flash("ไม่พบบัญชีนักศึกษา", "err")
        return redirect(url_for("students"))
    has_b = db.execute("SELECT 1 FROM bookings WHERE user_id = %s", (uid,)).fetchone()
    if has_b:
        flash("ไม่สามารถลบบัญชีที่มีประวัติการจองได้", "err")
        return redirect(url_for("students"))
    db.execute("DELETE FROM users WHERE id = %s", (uid,))
    db.commit()
    flash(f"ลบบัญชีนักศึกษา {u['student_id']} สำเร็จ", "ok")
    return redirect(url_for("students"))


init_db()

if __name__ == "__main__":
    is_debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    port = int(os.environ.get("PORT", "3000"))
    print(f"\n  🏸 RSU Badminton Booking Server Ready!")
    print(f"  ➜  Local:   http://localhost:{port}/")
    print(f"  ➜  Local:   http://127.0.0.1:{port}/\n")
    app.run(host="0.0.0.0", port=port, debug=is_debug)