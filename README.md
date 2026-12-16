# Web Pendaftaran Highly Available (AWS)

CloudFront (HTTPS) -> Application Load Balancer -> EC2 Auto Scaling di 2 AZ -> DynamoDB.
Diagram: `docs/arsitektur.drawio`.

## Setup
1. Buat repo GitHub **publik**, upload semua isi folder ini (`app/` harus di bagian paling atas repo).
2. Di AWS, pilih satu region (misalnya Singapore).
3. Catat ID default VPC dan 2 subnet publik yang **beda AZ** (menu VPC).
4. VPC > Managed prefix lists > catat ID `com.amazonaws.global.cloudfront.origin-facing`.

## Deploy
1. CloudFormation > Create stack > Upload template `infra/template.yaml`.
2. Isi parameternya. `LoadToken` buat sendiri (min. 12 huruf/angka), **jangan ditulis di GitHub**.
3. Centang persetujuan IAM, lalu Create. Tunggu `CREATE_COMPLETE`.
4. Buka `UrlPublik` di tab Outputs. Kalau masih error 502/503, tunggu beberapa menit.

## Demo
- **2 AZ:** refresh halaman, lihat ID server dan AZ di bawah form.
- **Health check:** EC2 > Target Groups > Targets (status `healthy`). Terminate satu instance, ASG membuat penggantinya.
- **Scaling:** `LOAD_TOKEN=... ./loadtest/loadtest.sh https://xxxx.cloudfront.net`,
  lalu pantau Auto Scaling Group > Activity. Screenshot saat instance bertambah.

## Syarat tambahan (manual)
- IAM: tiap anggota punya akun sendiri dengan hak secukupnya.
- Billing > Budgets: buat budget alert. Screenshot billing.
- Buat estimasi di AWS Pricing Calculator.

## Catatan
- HTTPS berlaku dari pengunjung ke CloudFront. Dari CloudFront ke ALB masih HTTP.
- Selesai presentasi, **Delete stack** supaya tidak kena biaya. Data DynamoDB ikut terhapus.
