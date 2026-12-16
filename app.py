import os
import re
import sqlite3
from contextlib import closing

from flask import Flask, render_template_string, request

app = Flask(__name__)
DB = os.environ.get("DB_PATH", "pendaftaran.db")


def query(sql, args=()):
    with closing(sqlite3.connect(DB)) as con, con:
        return con.execute(sql, args).fetchall()


query("CREATE TABLE IF NOT EXISTS peserta (email TEXT PRIMARY KEY, nama TEXT NOT NULL)")

PAGE = """<!doctype html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pendaftaran Peserta</title>
<style>
body{font-family:system-ui,sans-serif;max-width:420px;margin:40px auto;padding:0 16px}
input,button{width:100%;padding:10px;margin:6px 0;box-sizing:border-box}
</style></head><body>
<h1>Pendaftaran Peserta</h1>
{% if pesan %}<p><b>{{ pesan }}</b></p>{% endif %}
<form method="post">
<input name="nama" placeholder="Nama lengkap" maxlength="100" required>
<input name="email" type="email" placeholder="Email" maxlength="120" required>
<button>Daftar</button>
</form>
<p>Total pendaftar: {{ total }}</p>
</body></html>"""


def page(pesan="", status=200):
    total = query("SELECT COUNT(*) FROM peserta")[0][0]
    return render_template_string(PAGE, pesan=pesan, total=total), status


@app.get("/")
def index():
    return page()


@app.post("/")
def daftar():
    nama = request.form.get("nama", "").strip()
    email = request.form.get("email", "").strip().lower()
    if not nama or len(nama) > 100 or len(email) > 120 \
            or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return page("Nama atau email tidak valid.", 400)
    try:
        query("INSERT INTO peserta (email, nama) VALUES (?, ?)", (email, nama))
    except sqlite3.IntegrityError:
        return page("Email ini sudah terdaftar.", 409)
    return page("Pendaftaran berhasil!")


@app.get("/health")
def health():
    return "OK"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
