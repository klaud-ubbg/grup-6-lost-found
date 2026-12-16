import hmac
import os
import re
import time
import urllib.request
from datetime import datetime, timezone

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from flask import Flask, render_template_string, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096

TABLE_NAME = os.environ.get("TABLE_NAME", "pendaftaran")
REGION = os.environ.get("AWS_REGION", "ap-southeast-1")
LOAD_TOKEN = os.environ.get("LOAD_TOKEN", "")
table = boto3.resource("dynamodb", region_name=REGION).Table(TABLE_NAME)


def metadata(path):
    """Info server dari EC2 metadata (IMDSv2)."""
    try:
        req = urllib.request.Request(
            "http://169.254.169.254/latest/api/token", method="PUT",
            headers={"X-aws-ec2-metadata-token-ttl-seconds": "60"})
        token = urllib.request.urlopen(req, timeout=1).read().decode()
        req = urllib.request.Request(
            f"http://169.254.169.254/latest/meta-data/{path}",
            headers={"X-aws-ec2-metadata-token": token})
        return urllib.request.urlopen(req, timeout=1).read().decode()
    except OSError:
        return "lokal"


INSTANCE = metadata("instance-id")
AZ = metadata("placement/availability-zone")

PAGE = """<!doctype html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pendaftaran Peserta</title>
<style>
body{font-family:system-ui,sans-serif;max-width:420px;margin:40px auto;padding:0 16px}
input,button{width:100%;padding:10px;margin:6px 0;box-sizing:border-box}
small{color:#666}
</style></head><body>
<h1>Pendaftaran Peserta</h1>
{% if pesan %}<p><b>{{ pesan }}</b></p>{% endif %}
<form method="post" action="/">
<input name="nama" placeholder="Nama lengkap" maxlength="100" required>
<input name="email" type="email" placeholder="Email" maxlength="120" required>
<button>Daftar</button>
</form>
<small>Dilayani server {{ instance }} di {{ az }}</small>
</body></html>"""


def page(pesan="", status=200):
    return render_template_string(PAGE, pesan=pesan, instance=INSTANCE, az=AZ), status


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
        table.put_item(
            Item={"email": email, "nama": nama,
                  "waktu": datetime.now(timezone.utc).isoformat()},
            ConditionExpression="attribute_not_exists(email)")
    except ClientError as e:
        if e.response["Error"]["Code"] == "ConditionalCheckFailedException":
            return page("Email ini sudah terdaftar.", 409)
        app.logger.exception("DynamoDB gagal")
        return page("Gagal menyimpan, coba lagi.", 500)
    except BotoCoreError:
        app.logger.exception("DynamoDB gagal")
        return page("Gagal menyimpan, coba lagi.", 500)
    return page("Pendaftaran berhasil!")


@app.get("/health")
def health():
    return "OK"


@app.get("/load")
def load():
    """Membebani CPU untuk demo autoscaling. Wajib pakai token."""
    given = request.headers.get("X-Load-Token", "")
    if not LOAD_TOKEN or not hmac.compare_digest(given.encode(), LOAD_TOKEN.encode()):
        return "Tidak diizinkan", 403
    end = time.time() + 0.2
    while time.time() < end:
        pass
    return f"beban selesai di {INSTANCE} ({AZ})"
