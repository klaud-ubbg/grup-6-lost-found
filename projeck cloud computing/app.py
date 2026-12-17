"""Simulasi pendaftaran (tanpa library tambahan). Jalankan: python3 app.py"""
import hashlib
import html
import os
import re
import socket
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

PORT = int(os.environ.get("PORT", "8080"))
DB = os.environ.get("DB_PATH", "pendaftaran.db")
SERVER = socket.gethostname()  # terlihat server mana yang melayani

HALAMAN = """<!doctype html>
<html lang="id"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pendaftaran Peserta</title>
<style>
body{{font-family:sans-serif;max-width:420px;margin:40px auto;padding:0 16px}}
input,button{{width:100%;box-sizing:border-box;padding:10px;margin:6px 0}}
button{{background:#1a73e8;color:#fff;border:0;border-radius:4px;cursor:pointer}}
small{{color:#666}}
</style>
<h2>Pendaftaran Peserta</h2>
<p><b>{pesan}</b></p>
<form method="post" action="/daftar">
<input name="nama" placeholder="Nama lengkap" required maxlength="100">
<input name="email" type="email" placeholder="Email" required maxlength="100">
<button>Daftar</button>
</form>
<p>Total pendaftar di server ini: {total}</p>
<small>Dilayani oleh server: {server}</small>
</html>"""


def query(sql, data=()):
    con = sqlite3.connect(DB, timeout=10)
    try:
        with con:
            return con.execute(sql, data).fetchall()
    finally:
        con.close()


class Handler(BaseHTTPRequestHandler):
    def kirim(self, kode, isi, tipe="text/html; charset=utf-8"):
        body = isi.encode()
        self.send_response(kode)
        self.send_header("Content-Type", tipe)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def halaman(self, kode=200, pesan=""):
        total = query("SELECT COUNT(*) FROM peserta")[0][0]
        self.kirim(kode, HALAMAN.format(
            pesan=html.escape(pesan), total=total, server=html.escape(SERVER)))

    def do_GET(self):
        if self.path == "/health":  # dipakai health check load balancer
            self.kirim(200, "OK", "text/plain")
        elif self.path == "/":
            self.halaman()
        else:
            self.kirim(404, "Tidak ditemukan", "text/plain")

    def do_POST(self):
        if self.path != "/daftar":
            return self.kirim(404, "Tidak ditemukan", "text/plain")
        try:
            panjang = int(self.headers.get("Content-Length", 0))
        except ValueError:
            panjang = -1
        if not 0 < panjang <= 2000:
            return self.kirim(400, "Permintaan tidak valid", "text/plain")

        form = parse_qs(self.rfile.read(panjang).decode(errors="replace"))
        nama = form.get("nama", [""])[0].strip()
        email = form.get("email", [""])[0].strip().lower()
        if not nama or len(nama) > 100 or len(email) > 100 \
                or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return self.halaman(400, "Nama atau email tidak valid.")

        # Beban CPU buatan agar autoscaling terlihat saat load test
        hashlib.pbkdf2_hmac("sha256", email.encode(), b"simulasi", 100_000)

        try:
            query("INSERT INTO peserta (nama, email) VALUES (?, ?)", (nama, email))
        except sqlite3.IntegrityError:
            return self.halaman(409, "Email ini sudah terdaftar.")
        self.halaman(200, f"Pendaftaran berhasil. Selamat, {nama}!")


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # antrean koneksi saat lonjakan


if __name__ == "__main__":
    query("CREATE TABLE IF NOT EXISTS peserta "
          "(id INTEGER PRIMARY KEY, nama TEXT, email TEXT UNIQUE)")
    print(f"Berjalan di http://localhost:{PORT}")
    Server(("0.0.0.0", PORT), Handler).serve_forever()
