# MikroTik RouterOS API Tester

سرویس FastAPI برای تست API های MikroTik RouterOS با مستندات Swagger خودکار

## ویژگی‌ها

- ✅ **Swagger UI خودکار** در آدرس `/docs`
- ✅ پشتیبانی از RouterOS API (پورت 8728) و API-SSL (پورت 8729)
- ✅ دستورات آماده برای عملیات رایج:
  - Hotspot (فعال، کاربران، قطع اتصال)
  - PPP (PPPoE, L2TP)
  - DHCP Leases
  - Queue Management
  - Interface Status
  - System Resources
  - Wireless Registration Table
  - Logs
- ✅ اجرای دستورات دلخواه RouterOS API

## نصب

```bash
pip install -r requirements.txt
```

## اجرا

```bash
python main.py
```

یا با uvicorn:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## دسترسی به Swagger

پس از اجرا، به آدرس زیر بروید:

```
http://localhost:8000/docs
```

یا برای ReDoc:

```
http://localhost:8000/redoc
```

## استفاده

### تست اتصال

```json
POST /api/connect/test
{
  "host": "192.168.88.1",
  "username": "admin",
  "password": "password",
  "port": 8728,
  "use_ssl": false
}
```

### دریافت کاربران فعال هات‌اسپات

```json
POST /api/hotspot/active
{
  "host": "192.168.88.1",
  "username": "admin",
  "password": "password",
  "port": 8728,
  "use_ssl": false
}
```

### قطع اتصال کاربر

```json
POST /api/hotspot/kick
{
  "connection": {
    "host": "192.168.88.1",
    "username": "admin",
    "password": "password",
    "port": 8728,
    "use_ssl": false
  },
  "path": "/ip/hotspot/active",
  "item_id": "*1"
}
```

### اجرای دستور دلخواه

```json
POST /api/execute
{
  "connection": {
    "host": "192.168.88.1",
    "username": "admin",
    "password": "password",
    "port": 8728,
    "use_ssl": false
  },
  "path": "/ip/hotspot/active",
  "command": "print",
  "parameters": null
}
```

## نکات امنیتی

⚠️ **مهم**: این سرویس برای محیط تست/توسعه است. برای استفاده در محیط production:

1. از HTTPS استفاده کنید
2. احراز هویت و مجوز اضافه کنید
3. از متغیرهای محیطی برای اطلاعات حساس استفاده کنید
4. Rate limiting اعمال کنید
5. لاگ‌های حساس را ذخیره نکنید

## کتابخانه استفاده شده

- **librouteros**: کتابخانه رسمی و پیشنهادی پایتون برای RouterOS API (پروتکل باینری روی پورت 8728/8729)
  - نصب: `pip install librouteros`
  - مستندات: https://github.com/luqasz/librouteros

## راه‌اندازی سریع

### 1. نصب وابستگی‌ها

```bash
pip install -r requirements.txt
```

### 2. اجرای سرویس

```bash
python main.py
```

یا:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 3. دسترسی به Swagger

باز کردن مرورگر و رفتن به:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 4. تنظیمات روتر

قبل از استفاده، مطمئن شوید که:
- سرویس API در روتر فعال است: `/ip service enable api`
- پورت 8728 (یا 8729 برای SSL) باز است
- نام کاربری و رمز عبور صحیح است

## مستندات

تمام API ها دارای مستندات کامل در Swagger UI هستند. فقط به `/docs` بروید و تمام endpoint ها را ببینید و تست کنید!


py -m uvicorn main:app --host 0.0.0.0 --port 8000