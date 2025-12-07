# راهنمای تشخیص دستگاه - مشابه Tether/Fing

## 🔍 روش‌های تشخیص دستگاه در Tether و Fing

### ✅ 1. OUI Database (MAC Vendor Lookup)
**Tether/Fing**: از یک OUI database **بسیار بزرگ** استفاده می‌کنند (ده‌ها هزار OUI)
- **ما**: حدود 200 OUI برای برندهای معروف
- **راه حل**: می‌توانید OUI database را از IEEE دانلود کنید و اضافه کنید

### ✅ 2. DHCP Hostname Detection
**Tether/Fing**: از hostname که دستگاه در DHCP request می‌فرستد استفاده می‌کنند
- **ما**: ✅ پیاده‌سازی شده - دقیق‌ترین روش
- **مثال**: "iPhone", "Samsung-Galaxy", "Xiaomi-Redmi"

### ✅ 3. DHCP Fingerprint Detection
**Tether/Fing**: از DHCP Option Codes برای تشخیص OS استفاده می‌کنند
- **ما**: ❌ پیاده‌سازی نشده (MikroTik ممکن است این را ذخیره نکند)
- **مثال**: iOS = [1,3,6,15,114,119,252], Android = [1,3,6,26,51,58,59]

### ✅ 4. Wi-Fi Capabilities Analysis
**Tether/Fing**: از rx-rate, tx-rate برای تشخیص mobile vs laptop استفاده می‌کنند
- **ما**: ✅ پیاده‌سازی شده
- **مثال**: Rate پایین = Mobile, Rate بالا = Laptop

### ✅ 5. User-Agent Detection
**Tether/Fing**: از User-Agent در Hotspot Portal استفاده می‌کنند
- **ما**: ❌ پیاده‌سازی نشده (نیاز به Hotspot Portal دارد)

### ✅ 6. Machine Learning / Cache
**Tether/Fing**: دستگاه‌های شناسایی شده را cache می‌کنند
- **ما**: ❌ پیاده‌سازی نشده

---

## 📊 مقایسه روش‌ها

| روش | Tether/Fing | ما | اولویت |
|---|---|---|---|
| OUI Database | ✅ (بسیار بزرگ) | ✅ (کوچک) | 2 |
| DHCP Hostname | ✅ | ✅ | **1 (دقیق‌ترین)** |
| DHCP Fingerprint | ✅ | ❌ | - |
| Wi-Fi Capabilities | ✅ | ✅ | 3 |
| User-Agent | ✅ | ❌ | - |
| ML/Cache | ✅ | ❌ | - |

---

## 🚀 چگونه OUI Database را گسترش دهیم؟

### روش 1: دانلود از IEEE
```bash
# دانلود فایل OUI از IEEE
wget https://standards-oui.ieee.org/oui/oui.txt
```

### روش 2: استفاده از فایل JSON
یک فایل `oui_extended.json` بسازید:
```json
{
  "4A:8D:B2": "Vendor Name",
  "5C:60:BA": "HP Inc."
}
```

### روش 3: اضافه کردن دستی
در فایل `oui_database.py`، OUI های جدید را اضافه کنید.

---

## 💡 نکات مهم

1. **اولویت Hostname**: اگر hostname موجود باشد، از آن استفاده می‌شود (دقیق‌ترین روش)
2. **OUI Database**: فقط برای تشخیص برند استفاده می‌شود، نه مدل دقیق
3. **بدون API خارجی**: همه چیز محلی است و سریع کار می‌کند

---

## 🎯 نتیجه

سیستم ما **مشابه Tether/Fing** است اما:
- ✅ از Hostname استفاده می‌کند (دقیق‌ترین)
- ✅ از OUI Database محلی استفاده می‌کند (سریع)
- ✅ از Wi-Fi Capabilities استفاده می‌کند
- ❌ OUI Database کوچکتر است (می‌توانید گسترش دهید)
- ❌ DHCP Fingerprint ندارد (MikroTik ممکن است پشتیبانی نکند)

**برای iPhone**: اگر hostname "iPhone" باشد، به درستی تشخیص داده می‌شود! 🎉

