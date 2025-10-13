# LINE OA Budget Planner Starter

## ภาพรวมสถาปัตยกรรม

- **LINE OA**: Rich Menu → เปิด LIFF / ส่ง postback เข้า Webhook
- **LIFF mini-app (React + Vite)**: อัปโหลดสลิป, ดูกราฟ, สมัคร Risk AI
- **Backend (FastAPI)**: OCR orchestration, พาร์สสลิป, สรุป, CSV, Billing LINE Pay, Gate สิทธิ์
- **OCR Service (PaddleOCR TH)**: แยก service เพื่อความเสถียร
- **ฐานข้อมูล**: เริ่มต้นด้วย SQLite (สามารถเปลี่ยนเป็น Postgres ได้) มีตาราง `users`, `budget_plan`, `budget_actual`, `recurring`, `merchants`, `subscriptions`, `invoices`, `entitlements`
- **Paywall**: ฟีเจอร์ "Risk AI" เปิดได้หลังสมัครสมาชิก (รายเดือน)

## สิ่งที่ต้องเตรียม

1. บัญชี LINE Developers และสร้าง LINE Official Account (Messaging API)
2. บัญชี LINE Pay Merchant (เริ่มจาก Sandbox ได้)
3. โดเมนของคุณ (ชี้ A record ไปยัง Droplet)
4. เครื่องสำหรับพัฒนา (Dev machine) ติดตั้ง Docker, Node 18+, Git
5. (แนะนำ) บัญชี DigitalOcean สำหรับ Deploy

## การรันแบบ Local (Development)

แตกไฟล์โค้ดหรือโคลน repository แล้วเข้าโฟลเดอร์หลัก:

```bash
cp .env.example .env
docker compose up --build
# Backend: http://localhost:8000
# OCR:     http://localhost:8001
```

รัน Frontend (Vite dev server):

```bash
cd frontend
npm install
npm run dev
# http://localhost:5173
```

ตั้งค่า Environment ฝั่ง Frontend (เช่น `.env.local`):

```bash
VITE_BACKEND_BASE=http://localhost:8000/api
VITE_LIFF_ID=<เติมภายหลังเมื่อได้จากข้อ 3>
```

## ตั้งค่า LINE OA และ LIFF

1. เข้า [LINE Developers Console](https://developers.line.biz/) แล้วสร้าง Provider + Messaging API channel
2. จดค่า **Channel secret** และ **Channel access token** แล้วใส่ลง `.env`

```bash
LINE_CHANNEL_SECRET=...
LINE_CHANNEL_ACCESS_TOKEN=...
```

3. สร้าง LIFF App (LIFF v2)
   - ตั้งค่า LIFF Endpoint URL (ขณะพัฒนา local ใช้ ngrok หรือ deploy ขึ้น Vercel/Netlify ชั่วคราว)
   - จด LIFF ID แล้วตั้งค่าใน Frontend (`VITE_LIFF_ID`)

4. Webhook URL: ระหว่างพัฒนา local สามารถเว้นว่างไว้ก่อน เมื่อขึ้น server ให้ตั้งเป็น `https://loa-budget-tiradates-projects.vercel.app/api/line/webhook`

## Onboard LINE Pay (Sandbox)

1. สมัครที่ Merchant Center เลือกประเทศ **TH**
2. ได้ค่า **LINE Pay Channel ID** และ **Channel Secret (Sandbox)**
3. ตั้งค่า environment:

```bash
LINE_PAY_CHANNEL_ID=...
LINE_PAY_CHANNEL_SECRET=...
LINE_PAY_BASE_URL=https://sandbox-api-pay.line.me
SUBSCRIPTION_MONTHLY_PRICE=199
SUBSCRIPTION_CURRENCY=THB
SUBSCRIPTION_FEATURE=risk_ai
BACKEND_ORIGIN=http://localhost:8000
FRONTEND_ORIGIN=http://localhost:5173
```

Workflow หลัก:
- `POST /v3/payments/request` → ผู้ใช้ redirect ไป LINE Pay
- `POST /v3/payments/{transactionId}/confirm` หลังชำระเสร็จ

## ตรวจสอบ Endpoint สำคัญ (Local)

- อัปโหลดสลิป: `POST /api/upload-slip`
- สรุปกราฟรายวัน: `GET /api/summary/daily?month=YYYY-MM`
- สรุปหมวดหมู่: `GET /api/summary/categories?month=YYYY-MM`
- ส่งออก CSV: `GET /api/export.csv`
- LINE Pay:
  - `POST /api/billing/linepay/request` (คืน `paymentUrl` + `transactionId`)
  - `GET /api/billing/linepay/confirm?transactionId=...&orderId=...(optional)`

## Rich Menu & Postback (ล็อก Risk AI)

โครงเมนู 3 ปุ่ม (ประหยัด / ลงทุน / ลดหย่อน) และตั้งปุ่มลงทุนให้ยิง postback `invest:risk`:

```bash
curl -X POST https://api.line.me/v2/bot/richmenu \
-H "Authorization: Bearer CHANNEL_ACCESS_TOKEN" \
-H "Content-Type: application/json" \
-d '{
  "size": {"width":2500,"height":843},
  "selected": true,
  "name": "ai_finance_menu",
  "chatBarText": "AI การเงิน",
  "areas": [
    {"bounds":{"x":0,"y":0,"width":833,"height":843},   "action":{"type":"postback","data":"saving:start","displayText":"แนวทางประหยัดเงิน"}},
    {"bounds":{"x":834,"y":0,"width":832,"height":843}, "action":{"type":"postback","data":"invest:risk","displayText":"ประเมินความเสี่ยง"}},
    {"bounds":{"x":1667,"y":0,"width":833,"height":843},"action":{"type":"postback","data":"tax:start","displayText":"ลดหย่อนภาษี"}}
  ]
}'
```

> อย่าลืมอัปโหลดรูป Rich Menu และตั้งให้เป็นค่า default

ฝั่ง backend มี `POST /line/webhook` (`backend/app/routers/line_webhook.py`)
- ถ้า user ยังไม่มี `entitlement:risk_ai` → ส่ง Flex Paywall (ปุ่มเปิด LIFF `/liff/pay`)
- ถ้ามีแล้ว → ตอบ "พร้อมครับ!" และพาเข้าฟีเจอร์ Risk AI

## หน้า LIFF “สมัคร Risk AI”

ไฟล์ `frontend/src/pages/Pay.tsx` มีหน้าให้ใช้งานแล้ว:
- กดปุ่มจะเรียก `POST /api/billing/linepay/request`
- backend ตอบ `paymentUrl` → redirect ไปหน้า LINE Pay
- หลังชำระ LINE Pay redirect กลับ `confirmUrl` → backend ยิง confirm → เปิดสิทธิ์ให้ผู้ใช้

## เตรียมเซิร์ฟเวอร์ DigitalOcean

1. สร้าง Droplet (Ubuntu 22.04, 2–4GB RAM)
2. ติดตั้งเครื่องมือพื้นฐาน:

```bash
ssh root@YOUR.IP
apt update && apt upgrade -y
apt install -y docker.io docker-compose git ufw
ufw allow OpenSSH && ufw allow 80 && ufw allow 443 && ufw enable
```

3. โคลนโค้ดและตั้งค่า environment production:

```bash
cd /opt
git clone <repo หรืออัปโหลด zip>
cd line-oa-plan-budget-starter
cp .env.production.example .env.production
nano .env.production  # ใส่ค่าจริงสำหรับ production
```

ตัวอย่างค่าที่ควรมีใน `.env.production`:

```bash
APP_DOMAIN=yourdomain.com
FRONTEND_ORIGIN=https://your-frontend.example.com
BACKEND_ORIGIN=https://${APP_DOMAIN}

LINE_CHANNEL_SECRET=...
LINE_CHANNEL_ACCESS_TOKEN=...

LINE_PAY_CHANNEL_ID=...
LINE_PAY_CHANNEL_SECRET=...
LINE_PAY_BASE_URL=https://api-pay.line.me
SUBSCRIPTION_MONTHLY_PRICE=199
SUBSCRIPTION_CURRENCY=THB
SUBSCRIPTION_FEATURE=risk_ai
```

## ตัวอย่าง `docker-compose.prod.yml` พร้อม HTTPS อัตโนมัติ

```yaml
version: "3.9"
networks: { web: { }, internal: { } }
volumes: { certs: {}, vhost: {}, html: {}, acme: {}, pgdata: {} }

services:
  nginx-proxy:
    image: jwilder/nginx-proxy:alpine
    ports: ["80:80","443:443"]
    networks: [web]
    volumes:
      - certs:/etc/nginx/certs
      - vhost:/etc/nginx/vhost.d
      - html:/usr/share/nginx/html
      - /var/run/docker.sock:/tmp/docker.sock:ro
    restart: unless-stopped

  acme-companion:
    image: nginxproxy/acme-companion
    networks: [web]
    environment: [ "DEFAULT_EMAIL=you@example.com" ]
    volumes:
      - certs:/etc/nginx/certs
      - vhost:/etc/nginx/vhost.d
      - html:/usr/share/nginx/html
      - acme:/etc/acme.sh
      - /var/run/docker.sock:/var/run/docker.sock:ro
    depends_on: [nginx-proxy]
    restart: unless-stopped

  postgres:
    image: postgres:16-alpine
    networks: [internal]
    environment:
      - POSTGRES_DB=budgetdb
      - POSTGRES_USER=budget
      - POSTGRES_PASSWORD=budgetpass
    volumes: [ "pgdata:/var/lib/postgresql/data" ]
    restart: unless-stopped

  ocr:
    build: ./ocr/service
    networks: [internal]
    expose: ["8001"]
    restart: unless-stopped

  backend:
    build: ./backend
    env_file: .env.production
    networks: [web, internal]
    expose: ["8000"]
    environment:
      - VIRTUAL_HOST=${APP_DOMAIN}
      - LETSENCRYPT_HOST=${APP_DOMAIN}
      - VIRTUAL_PORT=8000
    depends_on: [postgres, ocr, nginx-proxy, acme-companion]
    restart: unless-stopped
```

> ตรวจสอบให้โดเมน (APP_DOMAIN) ชี้มายัง IP ของเครื่องก่อนสั่ง `docker compose -f docker-compose.prod.yml up -d`

