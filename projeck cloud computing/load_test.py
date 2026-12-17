"""Kirim banyak pendaftaran sekaligus. Pakai: python3 load_test.py http://ALAMAT
Hanya untuk server milik sendiri."""
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode
from urllib.request import urlopen

URL = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8080").rstrip("/")
DURASI = int(sys.argv[2]) if len(sys.argv) > 2 else 300  # detik
PARALEL = 50


def pekerja(_):
    sukses = gagal = 0
    akhir = time.time() + DURASI
    while time.time() < akhir:
        data = urlencode({"nama": "Peserta Uji",
                          "email": f"{uuid.uuid4().hex}@contoh.test"}).encode()
        try:
            with urlopen(URL + "/daftar", data=data, timeout=10) as r:
                r.read()
            sukses += 1
        except OSError:
            gagal += 1
            time.sleep(0.5)
    return sukses, gagal


with ThreadPoolExecutor(PARALEL) as pool:
    hasil = list(pool.map(pekerja, range(PARALEL)))
print("Sukses:", sum(h[0] for h in hasil), "| Gagal:", sum(h[1] for h in hasil))
