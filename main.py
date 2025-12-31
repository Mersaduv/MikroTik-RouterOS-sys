"""
MikroTik RouterOS API Tester Service

این سرویس از کتابخانه librouteros استفاده می‌کند که:
- اتصال TCP Socket به پورت 8728 (یا 8729 برای SSL) برقرار می‌کند
- از پروتکل باینری اختصاصی MikroTik استفاده می‌کند (Sentence/Word framing)
- Login با challenge-response انجام می‌دهد
- دستورات را به فرمت باینری encode و پاسخ‌ها را decode می‌کند

برای جزئیات بیشتر، فایل PROTOCOL_EXPLANATION.md را مطالعه کنید.
"""

from fastapi import FastAPI, HTTPException, Query, Form, Request
from fastapi.responses import PlainTextResponse, HTMLResponse, Response
from starlette.requests import Request
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from contextlib import contextmanager
import socket
import re
import asyncio
try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False
    try:
        import requests
        REQUESTS_AVAILABLE = True
    except ImportError:
        REQUESTS_AVAILABLE = False

try:
    from librouteros import connect
    LIBROUTEROS_AVAILABLE = True
except ImportError:
    try:
        import routeros_api
        LIBROUTEROS_AVAILABLE = False
    except ImportError:
        raise ImportError("لطفا یکی از کتابخانه‌های librouteros یا routeros-api را نصب کنید: pip install librouteros")

app = FastAPI(
    title="MikroTik RouterOS API Tester",
    description="MikroTik RouterOS API Tester Service",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ==================== Device Detection Functions ====================

# Import OUI Database
try:
    from oui_database import OUI_DATABASE, get_extended_oui_database
    # استفاده از OUI database گسترش یافته
    OUI_DATABASE = get_extended_oui_database()
except ImportError:
    # اگر فایل oui_database.py موجود نبود، از database کوچک استفاده کن
    OUI_DATABASE = {
    # Apple Inc. - iPhone, iPad, Mac (بیش از 200 OUI)
    "00:1E:C2": "Apple", "00:23:DF": "Apple", "00:25:00": "Apple", "00:25:4B": "Apple",
    "00:26:08": "Apple", "00:26:4A": "Apple", "00:26:BB": "Apple", "00:50:E4": "Apple",
    "04:0C:CE": "Apple", "04:15:52": "Apple", "04:1E:64": "Apple", "04:26:65": "Apple",
    "04:4B:ED": "Apple", "04:52:F7": "Apple", "04:54:53": "Apple", "04:69:F8": "Apple",
    "04:DB:56": "Apple", "08:00:07": "Apple", "08:66:98": "Apple", "08:74:02": "Apple",
    "0C:3E:9F": "Apple", "0C:4D:E9": "Apple", "0C:74:C2": "Apple", "0C:77:1A": "Apple",
    "0C:BC:9F": "Apple", "0C:D7:46": "Apple", "10:0D:7F": "Apple", "10:1C:0C": "Apple",
    "10:93:E9": "Apple", "10:9A:DD": "Apple", "10:DD:B1": "Apple", "14:10:9F": "Apple",
    "14:7D:DA": "Apple", "14:99:E2": "Apple", "18:20:32": "Apple", "18:65:90": "Apple",
    "18:9E:FC": "Apple", "18:A9:05": "Apple", "18:AF:61": "Apple", "1C:1A:C0": "Apple",
    "1C:AB:A7": "Apple", "1C:E6:2B": "Apple", "20:78:F0": "Apple", "20:AB:37": "Apple",
    "20:C9:D0": "Apple", "24:1E:EB": "Apple", "24:5B:A7": "Apple", "24:A0:74": "Apple",
    "24:AB:81": "Apple", "24:E3:14": "Apple", "28:37:37": "Apple", "28:6A:B8": "Apple",
    "28:CF:DA": "Apple", "28:CF:E9": "Apple", "28:E0:2C": "Apple", "28:E7:CF": "Apple",
    "2C:1F:23": "Apple", "2C:33:7A": "Apple", "2C:BE:08": "Apple", "30:90:AB": "Apple",
    "30:F7:C5": "Apple", "34:15:9E": "Apple", "34:4D:F7": "Apple", "34:A3:95": "Apple",
    "34:C0:59": "Apple", "34:E6:AD": "Apple", "38:CA:97": "Apple", "3C:07:54": "Apple",
    "3C:15:C2": "Apple", "3C:AB:8E": "Apple", "3C:D0:F6": "Apple", "40:33:1A": "Apple",
    "40:4E:36": "Apple", "40:6C:8F": "Apple", "40:A6:D9": "Apple", "40:B3:95": "Apple",
    "40:CB:C0": "Apple", "44:4C:0C": "Apple", "44:FB:42": "Apple", "48:43:7C": "Apple",
    "48:BF:6B": "Apple", "48:D7:05": "Apple", "4C:7C:5F": "Apple", "4C:8D:79": "Apple",
    "50:EA:D6": "Apple", "54:26:96": "Apple", "54:72:4F": "Apple", "58:55:CA": "Apple",
    "5C:59:48": "Apple", "5C:95:AE": "Apple", "60:33:4B": "Apple", "60:90:84": "Apple",
    "60:C5:47": "Apple", "60:F8:1D": "Apple", "64:A3:CB": "Apple", "64:E6:81": "Apple",
    "68:96:7B": "Apple", "68:AB:1E": "Apple", "68:DB:CA": "Apple", "6C:40:08": "Apple",
    "6C:72:20": "Apple", "6C:8D:C1": "Apple", "70:48:0F": "Apple", "70:56:81": "Apple",
    "70:70:0D": "Apple", "70:CD:60": "Apple", "74:E2:F5": "Apple", "78:31:C1": "Apple",
    "78:4F:43": "Apple", "78:6C:1C": "Apple", "78:A3:E4": "Apple", "78:CA:39": "Apple",
    "7C:6D:62": "Apple", "7C:D1:C3": "Apple", "80:BE:05": "Apple", "80:E6:50": "Apple",
    "84:38:35": "Apple", "84:85:06": "Apple", "84:FC:FE": "Apple", "88:63:DF": "Apple",
    "88:C6:63": "Apple", "8C:7C:92": "Apple", "8C:85:90": "Apple", "8C:FA:BA": "Apple",
    "90:72:40": "Apple", "94:E9:6A": "Apple", "98:01:A7": "Apple", "98:5F:D3": "Apple",
    "98:CA:33": "Apple", "9C:20:7B": "Apple", "9C:84:BF": "Apple", "9C:F0:87": "Apple",
    "A0:99:9B": "Apple", "A4:5E:60": "Apple", "A4:C3:61": "Apple", "A8:60:B6": "Apple",
    "A8:96:8A": "Apple", "A8:BE:27": "Apple", "AC:1F:74": "Apple", "AC:BC:32": "Apple",
    "B0:65:BD": "Apple", "B4:F0:AB": "Apple", "B8:09:8A": "Apple", "B8:53:AC": "Apple",
    "B8:C7:5D": "Apple", "BC:3B:AF": "Apple", "BC:52:B7": "Apple", "C0:25:E9": "Apple",
    "C4:2C:03": "Apple", "C8:1E:E7": "Apple", "C8:33:4B": "Apple", "C8:BC:C8": "Apple",
    "CC:08:E0": "Apple", "CC:29:F5": "Apple", "D0:03:4B": "Apple", "D0:23:DB": "Apple",
    "D4:9A:20": "Apple", "D8:30:62": "Apple", "D8:A2:5E": "Apple", "DC:2B:61": "Apple",
    "DC:86:D8": "Apple", "E0:AC:CB": "Apple", "E0:B5:2D": "Apple", "E0:C9:7A": "Apple",
    "E4:CE:8F": "Apple", "E8:40:40": "Apple", "E8:80:2E": "Apple", "EC:35:86": "Apple",
    "F0:18:98": "Apple", "F0:24:75": "Apple", "F0:DB:E2": "Apple", "F4:F1:5A": "Apple",
    "F4:F9:51": "Apple", "F8:1E:DF": "Apple", "F8:27:93": "Apple", "FC:25:3F": "Apple",
    "FC:DB:B3": "Apple",
    # Samsung
    "00:12:FB": "Samsung", "00:15:99": "Samsung", "00:16:6C": "Samsung", "00:23:39": "Samsung",
    "00:25:66": "Samsung", "00:26:5D": "Samsung", "00:50:F1": "Samsung", "04:FE:7F": "Samsung",
    "08:00:28": "Samsung", "0C:14:20": "Samsung", "10:30:47": "Samsung", "14:7D:C5": "Samsung",
    "18:16:C9": "Samsung", "1C:66:AA": "Samsung", "20:54:FA": "Samsung", "24:4B:81": "Samsung",
    "28:36:8A": "Samsung", "2C:44:FD": "Samsung", "30:63:6B": "Samsung", "34:23:87": "Samsung",
    "38:16:D1": "Samsung", "3C:5A:37": "Samsung", "40:B0:34": "Samsung", "44:80:EB": "Samsung",
    "48:13:7E": "Samsung", "4C:66:41": "Samsung", "50:CC:F8": "Samsung", "54:92:09": "Samsung",
    "58:55:CA": "Samsung", "5C:0A:5B": "Samsung", "60:21:C0": "Samsung", "64:6C:B2": "Samsung",
    "68:27:37": "Samsung", "6C:8D:C1": "Samsung", "70:48:0F": "Samsung", "74:45:CE": "Samsung",
    "78:25:AD": "Samsung", "7C:1E:52": "Samsung", "80:5E:C0": "Samsung", "84:38:35": "Samsung",
    "88:83:22": "Samsung", "8C:77:12": "Samsung", "90:48:9A": "Samsung", "94:51:A1": "Samsung",
    "98:0C:82": "Samsung", "9C:99:A0": "Samsung", "A0:07:98": "Samsung", "A4:50:46": "Samsung",
    "A8:5B:78": "Samsung", "AC:5A:14": "Samsung", "B0:47:BF": "Samsung", "B4:EF:39": "Samsung",
    "B8:57:D8": "Samsung", "BC:14:85": "Samsung", "C0:65:99": "Samsung", "C4:62:EA": "Samsung",
    "C8:14:79": "Samsung", "CC:07:AB": "Samsung", "D0:22:BE": "Samsung", "D4:6E:5C": "Samsung",
    "D8:55:A3": "Samsung", "DC:66:72": "Samsung", "E0:99:71": "Samsung", "E4:12:1D": "Samsung",
    "E8:50:8B": "Samsung", "EC:1F:72": "Samsung", "F0:25:B7": "Samsung", "F4:7B:5E": "Samsung",
    "F8:4F:57": "Samsung", "FC:19:10": "Samsung",
    # Xiaomi
    "00:9E:C8": "Xiaomi", "28:E3:1F": "Xiaomi", "34:CE:00": "Xiaomi", "50:64:2B": "Xiaomi",
    "64:09:80": "Xiaomi", "6C:8D:C1": "Xiaomi", "78:11:DC": "Xiaomi", "8C:BE:BE": "Xiaomi",
    "A0:C5:89": "Xiaomi", "B0:E2:35": "Xiaomi", "C8:1E:E7": "Xiaomi", "DC:53:60": "Xiaomi",
    "E4:46:DA": "Xiaomi", "F4:8B:32": "Xiaomi", "FC:64:BA": "Xiaomi",
    # Huawei
    "00:46:4B": "Huawei", "00:E0:FC": "Huawei", "04:7D:7B": "Huawei", "0C:96:BF": "Huawei",
    "14:7D:C5": "Huawei", "1C:1D:86": "Huawei", "20:08:ED": "Huawei", "28:6E:D4": "Huawei",
    "2C:7B:84": "Huawei", "34:DE:1A": "Huawei", "38:4B:76": "Huawei", "3C:5A:37": "Huawei",
    "40:4E:36": "Huawei", "44:03:2F": "Huawei", "48:46:FB": "Huawei", "4C:1F:CC": "Huawei",
    "50:01:D9": "Huawei", "54:89:98": "Huawei", "58:2A:F7": "Huawei", "5C:7D:5E": "Huawei",
    "60:DE:44": "Huawei", "64:16:66": "Huawei", "68:3E:34": "Huawei", "6C:8D:C1": "Huawei",
    "70:72:3C": "Huawei", "74:8F:3C": "Huawei", "78:AC:C0": "Huawei", "7C:1C:68": "Huawei",
    "80:FB:06": "Huawei", "84:A4:23": "Huawei", "88:53:D4": "Huawei", "8C:73:6B": "Huawei",
    "90:03:B7": "Huawei", "94:FE:22": "Huawei", "98:2D:68": "Huawei", "9C:28:EF": "Huawei",
    "A0:4E:04": "Huawei", "A4:50:46": "Huawei", "A8:7E:EA": "Huawei", "AC:E2:D3": "Huawei",
    "B0:7F:B9": "Huawei", "B4:0B:44": "Huawei", "B8:BC:5B": "Huawei", "BC:52:B7": "Huawei",
    "C0:25:06": "Huawei", "C4:7D:4F": "Huawei", "C8:94:02": "Huawei", "CC:96:E0": "Huawei",
    "D0:7A:B5": "Huawei", "D4:6A:6A": "Huawei", "D8:49:2B": "Huawei", "DC:72:9B": "Huawei",
    "E0:19:1D": "Huawei", "E4:28:FD": "Huawei", "E8:40:40": "Huawei", "EC:23:3D": "Huawei",
    "F0:1C:2D": "Huawei", "F4:55:E0": "Huawei", "F8:4A:BF": "Huawei", "FC:48:EF": "Huawei",
    # سایر برندهای معروف
    "5C:60:BA": "HP Inc.",  # HP
    # OPPO
    "AC:DE:48": "OPPO", "B0:7F:B9": "OPPO", "C8:14:79": "OPPO",
    # Vivo
    "00:50:56": "Vivo", "28:57:BE": "Vivo", "50:8F:4C": "Vivo",
    # OnePlus
    "00:1A:79": "OnePlus", "A0:C5:89": "OnePlus",
    # Realme
    "28:6A:B8": "Realme", "6C:8D:C1": "Realme",
    # Motorola
    "00:04:20": "Motorola", "00:0A:28": "Motorola", "00:0E:C6": "Motorola",
    # Nokia
    "00:02:EE": "Nokia", "00:0B:E1": "Nokia", "00:12:62": "Nokia",
    # Sony
    "00:13:A9": "Sony", "00:16:FE": "Sony", "00:1A:80": "Sony",
    # LG
    "00:1E:75": "LG", "00:1F:E1": "LG", "00:21:FB": "LG",
    # Google
    "00:1A:11": "Google", "3C:5A:37": "Google", "F8:8F:CA": "Google",
}


def normalize_mac(mac: str) -> str:
    """نرمال‌سازی MAC address به فرمت استاندارد"""
    if not mac or mac == 'N/A':
        return ''
    mac = mac.replace("-", ":").replace(".", ":").upper()
    parts = mac.split(":")
    # حذف فاصله‌ها و صفرهای اضافی
    parts = [p.strip().zfill(2) for p in parts if p.strip()]
    return ":".join(parts[:6]) if len(parts) >= 6 else mac


def get_oui_from_mac(mac: str) -> str:
    """استخراج OUI (اولین 3 octet) از MAC address"""
    mac = normalize_mac(mac)
    if len(mac) >= 8:
        return mac[:8]  # XX:XX:XX
    return ""


def get_vendor_from_oui(mac: str) -> Optional[str]:
    """دریافت vendor از OUI database محلی (سریع و بدون نیاز به API)"""
    oui = get_oui_from_mac(mac)
    if oui:
        return OUI_DATABASE.get(oui)
    return None


async def get_mac_vendor_async(mac: str) -> Dict[str, Any]:
    """دریافت اطلاعات vendor از MAC address - فقط از OUI database محلی (بدون API خارجی)"""
    mac = normalize_mac(mac)
    if not mac or len(mac) < 8:
        return {"vendor": "Unknown", "vendor_name": "Unknown", "device_type": "Unknown"}
    
    vendor_info = {
        "vendor": "Unknown",
        "vendor_name": "Unknown",
        "device_type": "Unknown",
        "is_phone": False,
        "is_mobile": False
    }
    
    # استفاده از OUI database محلی (سریع و بدون نیاز به اینترنت)
    local_vendor = get_vendor_from_oui(mac)
    if local_vendor:
        vendor_info["vendor"] = local_vendor
        vendor_info["vendor_name"] = local_vendor
    
    # تشخیص نوع دستگاه از روی نام vendor
    vendor_lower = vendor_info["vendor_name"].lower()
    phone_keywords = ["samsung", "apple", "xiaomi", "huawei", "oppo", "vivo", "oneplus", 
                     "realme", "motorola", "nokia", "sony", "lg", "google", "pixel",
                     "iphone", "ipad", "android", "mobile", "phone", "smartphone"]
    
    mobile_keywords = ["tablet", "ipad", "android tablet"]
    
    if any(keyword in vendor_lower for keyword in phone_keywords):
        vendor_info["is_phone"] = True
        vendor_info["device_type"] = "Phone/Smartphone"
    elif any(keyword in vendor_lower for keyword in mobile_keywords):
        vendor_info["is_mobile"] = True
        vendor_info["device_type"] = "Tablet"
    elif "laptop" in vendor_lower or "notebook" in vendor_lower:
        vendor_info["device_type"] = "Laptop"
    elif "desktop" in vendor_lower or "pc" in vendor_lower:
        vendor_info["device_type"] = "Desktop"
    elif "router" in vendor_lower or "access point" in vendor_lower:
        vendor_info["device_type"] = "Router/AP"
    elif "tv" in vendor_lower or "television" in vendor_lower:
        vendor_info["device_type"] = "TV"
    elif "printer" in vendor_lower:
        vendor_info["device_type"] = "Printer"
    elif "camera" in vendor_lower or "ipcam" in vendor_lower:
        vendor_info["device_type"] = "Camera"
    else:
        vendor_info["device_type"] = "Unknown Device"
    
    return vendor_info


def get_mac_vendor_sync(mac: str) -> Dict[str, Any]:
    """نسخه synchronous برای استفاده در مواقعی که async ممکن نیست"""
    mac = normalize_mac(mac)
    if not mac or len(mac) < 8:
        return {"vendor": "Unknown", "vendor_name": "Unknown", "device_type": "Unknown"}
    
    vendor_info = {
        "vendor": "Unknown",
        "vendor_name": "Unknown",
        "device_type": "Unknown",
        "is_phone": False,
        "is_mobile": False
    }
    
    try:
        if REQUESTS_AVAILABLE:
            response = requests.get(f"https://api.macvendors.com/{mac}", timeout=3)
            if response.status_code == 200:
                vendor_name = response.text.strip()
                if vendor_name and vendor_name != "Not Found":
                    vendor_info["vendor"] = vendor_name
                    vendor_info["vendor_name"] = vendor_name
    except:
        pass
    
    # تشخیص نوع دستگاه
    vendor_lower = vendor_info["vendor_name"].lower()
    phone_keywords = ["samsung", "apple", "xiaomi", "huawei", "oppo", "vivo", "oneplus",
                     "realme", "motorola", "nokia", "sony", "lg", "google", "pixel",
                     "iphone", "ipad", "android", "mobile", "phone", "smartphone"]
    
    if any(keyword in vendor_lower for keyword in phone_keywords):
        vendor_info["is_phone"] = True
        vendor_info["device_type"] = "Phone/Smartphone"
    elif "laptop" in vendor_lower:
        vendor_info["device_type"] = "Laptop"
    elif "desktop" in vendor_lower:
        vendor_info["device_type"] = "Desktop"
    else:
        vendor_info["device_type"] = "Unknown Device"
    
    return vendor_info


async def get_device_info_from_ip(ip: str) -> Dict[str, Any]:
    """دریافت اطلاعات دستگاه از IP address (hostname, device name, etc.)"""
    device_info = {
        "hostname": "Unknown",
        "device_name": "Unknown",
        "reverse_dns": "Unknown",
        "is_local": False
    }
    
    if not ip or ip == 'N/A':
        return device_info
    
    # بررسی اینکه آیا IP محلی است
    try:
        parts = ip.split('.')
        if len(parts) == 4:
            first_octet = int(parts[0])
            if (first_octet == 192 and int(parts[1]) == 168) or \
               (first_octet == 10) or \
               (first_octet == 172 and 16 <= int(parts[1]) <= 31) or \
               (first_octet == 169 and int(parts[1]) == 254):
                device_info["is_local"] = True
    except:
        pass
    
    # دریافت hostname از reverse DNS
    try:
        hostname = socket.gethostbyaddr(ip)[0]
        if hostname:
            device_info["hostname"] = hostname
            device_info["device_name"] = hostname.split('.')[0]  # فقط نام بدون domain
            device_info["reverse_dns"] = hostname
    except:
        pass
    
    # اگر hostname پیدا نشد، از DHCP host-name استفاده می‌کنیم (باید از خارج پاس داده شود)
    
    return device_info


def detect_device_type_from_hostname(hostname: str) -> Dict[str, Any]:
    """تشخیص نوع دستگاه و برند از روی hostname - دقیق‌تر (مشابه Tether)"""
    result = {
        "device_type": "Unknown",
        "device_brand": "Unknown",
        "is_phone": False,
        "is_mobile": False
    }
    
    if not hostname or hostname == 'N/A' or hostname == 'Unknown':
        return result
    
    hostname_lower = hostname.lower()
    
    # تشخیص دقیق iPhone
    if "iphone" in hostname_lower:
        result["device_type"] = "iPhone"
        result["device_brand"] = "Apple"
        result["is_phone"] = True
        return result
    
    # تشخیص iPad
    if "ipad" in hostname_lower:
        result["device_type"] = "iPad"
        result["device_brand"] = "Apple"
        result["is_mobile"] = True
        return result
    
    # تشخیص Mac
    if any(x in hostname_lower for x in ["macbook", "imac", "mac pro", "mac mini", "mac-"]):
        result["device_type"] = "Mac"
        result["device_brand"] = "Apple"
        return result
    
    # تشخیص Apple Device (عمومی)
    if "apple" in hostname_lower or hostname_lower.startswith("apple-"):
        result["device_type"] = "Apple Device"
        result["device_brand"] = "Apple"
        return result
    
    # Samsung
    if any(x in hostname_lower for x in ["samsung", "galaxy"]):
        result["device_type"] = "Samsung Phone" if "galaxy" in hostname_lower else "Samsung Device"
        result["device_brand"] = "Samsung"
        result["is_phone"] = True
        return result
    
    # Xiaomi
    if any(x in hostname_lower for x in ["xiaomi", "redmi", "mi-", "mi "]):
        result["device_type"] = "Xiaomi Phone"
        result["device_brand"] = "Xiaomi"
        result["is_phone"] = True
        return result
    
    # Huawei
    if any(x in hostname_lower for x in ["huawei", "honor"]):
        result["device_type"] = "Huawei Phone"
        result["device_brand"] = "Huawei"
        result["is_phone"] = True
        return result
    
    # OPPO/OnePlus/Realme
    if any(x in hostname_lower for x in ["oppo", "realme", "oneplus"]):
        brand = "OPPO" if "oppo" in hostname_lower else ("OnePlus" if "oneplus" in hostname_lower else "Realme")
        result["device_type"] = f"{brand} Phone"
        result["device_brand"] = brand
        result["is_phone"] = True
        return result
    
    # Android (عمومی)
    if "android" in hostname_lower:
        result["device_type"] = "Android Phone"
        result["is_phone"] = True
        return result
    
    # سایر دستگاه‌ها
    if any(x in hostname_lower for x in ["laptop", "notebook", "pc-", "pc ", "desktop"]):
        result["device_type"] = "Laptop/PC"
        return result
    elif "tv" in hostname_lower or "television" in hostname_lower:
        result["device_type"] = "TV"
        return result
    elif "printer" in hostname_lower:
        result["device_type"] = "Printer"
        return result
    elif "camera" in hostname_lower:
        result["device_type"] = "Camera"
        return result
    
    return result


async def enrich_client_with_device_info(client: Dict[str, Any]) -> Dict[str, Any]:
    """
    افزودن اطلاعات دستگاه به client - مشابه Tether/Fing
    اولویت: 1. Hostname از روتر (دقیق‌ترین) 2. OUI Database محلی 3. Reverse DNS
    بدون استفاده از API خارجی برای سرعت بیشتر
    """
    mac = client.get('mac_address', '')
    ip = client.get('ip_address', '')
    hostname = client.get('host_name', 'N/A') or client.get('hostname', 'N/A')
    
    # ========== اولویت 1: استفاده از Hostname از روتر (دقیق‌ترین روش) ==========
    if hostname and hostname != 'N/A' and hostname != 'Unknown':
        hostname_info = detect_device_type_from_hostname(hostname)
        if hostname_info.get("device_type") != "Unknown":
            # اگر از hostname تشخیص دادیم، مستقیماً استفاده می‌کنیم
            client["device_type"] = hostname_info.get("device_type", "Unknown")
            client["device_brand"] = hostname_info.get("device_brand", "Unknown")
            client["device_vendor"] = hostname_info.get("device_brand", "Unknown")
            client["is_phone"] = hostname_info.get("is_phone", False)
            client["is_mobile"] = hostname_info.get("is_mobile", False)
            client["hostname"] = hostname
            client["device_name"] = hostname.split('.')[0] if '.' in hostname else hostname
            
            # اگر برند از hostname پیدا شد، دیگر نیازی به MAC lookup نیست
            if client.get("device_brand") != "Unknown":
                return client
    
    # ========== اولویت 2: استفاده از OUI Database محلی (سریع و بدون API) ==========
    if mac and mac != 'N/A':
        mac_vendor_info = await get_mac_vendor_async(mac)
        # فقط اگر از hostname پیدا نشده بود، از MAC استفاده کن
        if client.get("device_brand") == "Unknown" or not client.get("device_brand"):
            client["device_brand"] = mac_vendor_info.get("vendor_name", "Unknown")
            client["device_vendor"] = mac_vendor_info.get("vendor", "Unknown")
        if client.get("device_type") == "Unknown" or client.get("device_type") == "Unknown Device" or not client.get("device_type"):
            client["device_type"] = mac_vendor_info.get("device_type", "Unknown")
            client["is_phone"] = mac_vendor_info.get("is_phone", False)
            client["is_mobile"] = mac_vendor_info.get("is_mobile", False)
        
        # اگر hostname موجود نبود اما برند پیدا شد، device_name را از برند بساز
        if (not client.get("hostname") or client.get("hostname") == "N/A" or client.get("hostname") == "Unknown") and \
           client.get("device_brand") and client.get("device_brand") != "Unknown":
            # ساخت device_name از برند و نوع دستگاه
            brand = client.get("device_brand", "")
            device_type = client.get("device_type", "")
            if device_type and device_type != "Unknown" and device_type != "Unknown Device":
                client["device_name"] = device_type
            elif brand:
                client["device_name"] = brand
            # hostname را هم تنظیم کن (اگر هنوز تنظیم نشده)
            if not client.get("hostname") or client.get("hostname") == "N/A" or client.get("hostname") == "Unknown":
                client["hostname"] = client.get("device_name", "Unknown")
    else:
        if client.get("device_brand") == "Unknown":
            client["device_brand"] = "Unknown"
            client["device_vendor"] = "Unknown"
        if client.get("device_type") == "Unknown":
            client["device_type"] = "Unknown"
            client["is_phone"] = False
            client["is_mobile"] = False
    
    # ========== اولویت 3: دریافت اطلاعات از IP (reverse DNS) ==========
    if ip and ip != 'N/A':
        ip_info = await get_device_info_from_ip(ip)
        if ip_info.get("hostname") != "Unknown" and (client.get("hostname") == "Unknown" or client.get("hostname") == 'N/A'):
            client["hostname"] = ip_info.get("hostname", hostname)
            client["device_name"] = ip_info.get("device_name", hostname.split('.')[0] if hostname != 'N/A' else "Unknown")
            
            # اگر هنوز device_type مشخص نشده، از hostname جدید استفاده کن
            if (client.get("device_type") == "Unknown" or client.get("device_type") == "Unknown Device"):
                hostname_info = detect_device_type_from_hostname(client.get("hostname", ""))
                if hostname_info.get("device_type") != "Unknown":
                    client["device_type"] = hostname_info.get("device_type", "Unknown")
                    client["device_brand"] = hostname_info.get("device_brand", client.get("device_brand", "Unknown"))
                    client["device_vendor"] = client["device_brand"]
                    client["is_phone"] = hostname_info.get("is_phone", False)
                    client["is_mobile"] = hostname_info.get("is_mobile", False)
        else:
            # فقط اگر hostname و device_name هنوز تنظیم نشده‌اند، از hostname اصلی استفاده کن
            if (not client.get("hostname") or client.get("hostname") == "Unknown" or client.get("hostname") == 'N/A') and \
               (not client.get("device_name") or client.get("device_name") == "Unknown" or client.get("device_name") == 'N/A'):
                if hostname and hostname != 'N/A':
                    client["hostname"] = hostname
                    client["device_name"] = hostname.split('.')[0] if '.' in hostname else hostname
    else:
        # فقط اگر hostname و device_name هنوز تنظیم نشده‌اند، از hostname اصلی استفاده کن
        if (not client.get("hostname") or client.get("hostname") == "Unknown") and \
           (not client.get("device_name") or client.get("device_name") == "Unknown" or client.get("device_name") == 'N/A'):
            if hostname and hostname != 'N/A':
                client["hostname"] = hostname
                client["device_name"] = hostname.split('.')[0] if '.' in hostname else hostname
    
    # اگر هنوز device_type مشخص نشده و hostname داریم، یک بار دیگر چک کن
    if (client.get("device_type") == "Unknown" or client.get("device_type") == "Unknown Device") and \
       client.get("hostname") and client.get("hostname") != "Unknown":
        hostname_info = detect_device_type_from_hostname(client.get("hostname", ""))
        if hostname_info.get("device_type") != "Unknown":
            client["device_type"] = hostname_info.get("device_type", "Unknown")
            if client.get("device_brand") == "Unknown":
                client["device_brand"] = hostname_info.get("device_brand", "Unknown")
                client["device_vendor"] = client["device_brand"]
            client["is_phone"] = hostname_info.get("is_phone", False)
            client["is_mobile"] = hostname_info.get("is_mobile", False)
    
    # اطمینان از اینکه device_vendor هم تنظیم شده
    if client.get("device_vendor") == "Unknown" and client.get("device_brand") != "Unknown":
        client["device_vendor"] = client["device_brand"]
    
    return client

# ==================== End of Device Detection Functions ====================

# مدل‌های درخواست
class MikroTikConnection(BaseModel):
    host: str = Field(..., description="آدرس IP یا hostname روتر")
    username: str = Field(..., description="نام کاربری")
    password: str = Field(..., description="رمز عبور")
    port: int = Field(8728, description="پورت API (پیش‌فرض: 8728)")
    use_ssl: bool = Field(False, description="استفاده از SSL (پورت 8729)")


class CommandRequest(BaseModel):
    connection: MikroTikConnection
    path: str = Field(..., description="مسیر دستور، مثال: /ip/hotspot/active")
    command: str = Field("print", description="دستور: print, add, set, remove")
    parameters: Optional[Dict[str, Any]] = Field(None, description="پارامترهای دستور")


class RemoveRequest(BaseModel):
    connection: MikroTikConnection
    path: str = Field(..., description="مسیر دستور remove، مثال: /ip/hotspot/active")
    item_id: str = Field(..., description="شناسه آیتم برای حذف (.id)")


class AddQueueRequest(BaseModel):
    connection: MikroTikConnection
    name: str = Field(..., description="نام صف")
    target: str = Field(..., description="هدف (IP address)")
    max_limit: str = Field(..., description="محدودیت سرعت، مثال: 5M/1M")


class SetSpeedRequest(BaseModel):
    connection: MikroTikConnection
    ip_address: str = Field(..., description="IP address کاربر (اجباری)")
    mac_address: Optional[str] = Field(None, description="MAC address کاربر (اختیاری - برای اطمینان بیشتر)")
    # روش 1: استفاده از فیلدهای عددی (مگابیت بر ثانیه) - توصیه می‌شود
    download_mbps: Optional[float] = Field(None, description="سرعت دانلود به مگابیت بر ثانیه (مثال: 5.5 برای 5.5 Mbps)")
    upload_mbps: Optional[float] = Field(None, description="سرعت آپلود به مگابیت بر ثانیه (مثال: 1.5 برای 1.5 Mbps)")
    # روش 2: استفاده از فیلدهای متنی (برای سازگاری با کد قبلی)
    max_limit: Optional[str] = Field(None, description="محدودیت سرعت به فرمت MikroTik، مثال: 5M/1M یا unlimited برای حذف محدودیت")
    upload_limit: Optional[str] = Field(None, description="محدودیت آپلود جداگانه به فرمت MikroTik (اختیاری)")


class BanRequest(BaseModel):
    connection: MikroTikConnection
    ip_address: str = Field(..., description="IP address برای ban (اجباری)")
    mac_address: Optional[str] = Field(None, description="MAC address برای ban (اختیاری)")
    reason: Optional[str] = Field(None, description="دلیل ban")
    duration_minutes: Optional[int] = Field(None, description="مدت زمان ban به دقیقه (اختیاری - اگر None باشد و permanent=False، ban دائمی است)")
    permanent: bool = Field(False, description="Ban همیشگی (اگر True باشد، duration_minutes نادیده گرفته می‌شود)")
    use_raw_rules: bool = Field(True, description="استفاده از Raw rules به جای Filter rules (پیشنهادی برای کارایی بهتر)")
    device_fingerprint: Optional[Dict[str, Any]] = Field(None, description="Device fingerprint برای شناسایی دستگاه حتی با MAC/IP تغییر یافته (hostname, device_type, etc.)")


class UnbanRequest(BaseModel):
    connection: MikroTikConnection
    ip_address: Optional[str] = Field(None, description="IP address برای unban")
    mac_address: Optional[str] = Field(None, description="MAC address برای unban")


class UserInfoRequest(BaseModel):
    connection: MikroTikConnection
    username: Optional[str] = Field(None, description="نام کاربری Hotspot یا PPPoE")
    ip_address: Optional[str] = Field(None, description="IP address کاربر (اختیاری)")


class UserLoginRequest(BaseModel):
    connection: MikroTikConnection
    username: str = Field(..., description="نام کاربری")
    password: str = Field(..., description="رمز عبور")
    act: str = Field("ManualLogin", description="نوع عملیات (ManualLogin)")


class AddSocialFilteringRequest(BaseModel):
    connection: MikroTikConnection
    social_network: str = Field(..., description="نام شبکه اجتماعی (facebook, instagram, tiktok, whatsapp, telegram, youtube)")
    device_ip: Optional[str] = Field(None, description="IP دستگاه برای فیلتر کردن (اگر None باشد، همه شبکه فیلتر می‌شود)")


class RemoveSocialFilteringRequest(BaseModel):
    connection: MikroTikConnection
    social_network: str = Field(..., description="نام شبکه اجتماعی برای حذف فیلتر (facebook, instagram, tiktok, whatsapp, telegram, youtube)")


class ListSocialFilteringRequest(BaseModel):
    connection: MikroTikConnection


# Helper function برای ایجاد اتصال
@contextmanager
def get_connection(conn: MikroTikConnection):
    """
    ایجاد اتصال TCP Socket به RouterOS API
    
    در پشت صحنه:
    - TCP Socket به پورت 8728 (یا 8729 برای SSL) برقرار می‌شود
    - Login با challenge-response انجام می‌شود
    - اتصال با پروتکل باینری اختصاصی MikroTik کار می‌کند
    - پس از استفاده، اتصال بسته می‌شود
    """
    connection = None
    try:
        if LIBROUTEROS_AVAILABLE:
            # استفاده از librouteros (پیشنهادی)
            # این کتابخانه TCP Socket + Binary Protocol را مدیریت می‌کند
            port = conn.port
            if conn.use_ssl and port == 8728:
                port = 8729
            
            # ایجاد اتصال TCP Socket به RouterOS API
            # توجه: ssl_wrapper باید یک callable باشد که socket را wrap می‌کند
            connect_params = {
                'host': conn.host,
                'username': conn.username,
                'password': conn.password,
                'port': port
            }
            
            # اگر use_ssl=True است، ssl_wrapper را اضافه می‌کنیم
            if conn.use_ssl:
                import ssl
                # ایجاد یک wrapper function برای SSL
                ssl_context = ssl.create_default_context()
                def ssl_wrapper(sock):
                    return ssl_context.wrap_socket(sock, server_hostname=conn.host)
                connect_params['ssl_wrapper'] = ssl_wrapper
            
            connection = connect(**connect_params)
        else:
            # استفاده از routeros_api (fallback)
            if conn.use_ssl:
                connection = routeros_api.RouterOsApi(
                    conn.host,
                    port=conn.port if conn.port != 8728 else 8729,
                    username=conn.username,
                    password=conn.password,
                    use_ssl=True
                )
            else:
                connection = routeros_api.RouterOsApi(
                    conn.host,
                    port=conn.port,
                    username=conn.username,
                    password=conn.password,
                    use_ssl=False
                )
        yield connection
    finally:
        if connection:
            try:
                if LIBROUTEROS_AVAILABLE:
                    connection.close()
                else:
                    connection.disconnect()
            except:
                pass


def execute_command_librouteros(conn, path: str, command: str, params: Optional[Dict] = None):
    """اجرای دستور با librouteros"""
    path_parts = path.strip('/').split('/')
    cmd_path = '/'.join(path_parts)
    
    if command == "print":
        return list(conn(cmd_path + '/print'))
    elif command == "add":
        if not params:
            raise ValueError("برای add باید parameters ارسال شود")
        return conn(cmd_path + '/add', **params)
    elif command == "set":
        if not params or '.id' not in params:
            raise ValueError("برای set باید .id در parameters باشد")
        item_id = params.pop('.id')
        return conn(cmd_path + '/set', **{'.id': item_id}, **params)
    elif command == "remove":
        if not params or '.id' not in params:
            raise ValueError("برای remove باید .id در parameters باشد")
        return conn(cmd_path + '/remove', **{'.id': params['.id']})
    else:
        raise ValueError(f"دستور {command} پشتیبانی نمی‌شود")


def execute_command_routeros_api(conn, path: str, command: str, params: Optional[Dict] = None):
    """اجرای دستور با routeros_api"""
    resource = conn.get_resource(path)
    
    if command == "print":
        return resource.get()
    elif command == "add":
        if not params:
            raise ValueError("برای add باید parameters ارسال شود")
        return resource.add(**params)
    elif command == "set":
        if not params or 'id' not in params:
            raise ValueError("برای set باید id در parameters باشد")
        item_id = params.pop('id')
        return resource.set(id=item_id, **params)
    elif command == "remove":
        if not params or 'id' not in params:
            raise ValueError("برای remove باید id در parameters باشد")
        return resource.remove(id=params['id'])
    else:
        raise ValueError(f"دستور {command} پشتیبانی نمی‌شود")


@app.get("/")
async def root():
    return {
        "message": "خوش آمدید به MikroTik RouterOS API Tester",
        "swagger_docs": "/docs",
        "library": "librouteros" if LIBROUTEROS_AVAILABLE else "routeros_api",
        "version": "1.0.0"
    }


@app.post("/api/connect/test", tags=["Connection"])
async def test_connection(connection: MikroTikConnection):
    """
    تست اتصال به روتر MikroTik
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = list(conn('/system/resource/print'))
            else:
                resource = conn.get_resource('/system/resource')
                result = resource.get()
            
            return {
                "status": "success",
                "message": "اتصال موفق بود",
                "router_info": result[0] if result else None
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا در اتصال: {str(e)}")


@app.post("/api/execute", tags=["Commands"])
async def execute_command(request: CommandRequest):
    """
    اجرای دستور RouterOS API دلخواه
    """
    try:
        with get_connection(request.connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = execute_command_librouteros(conn, request.path, request.command, request.parameters)
            else:
                result = execute_command_routeros_api(conn, request.path, request.command, request.parameters)
            
            return {
                "status": "success",
                "path": request.path,
                "command": request.command,
                "result": result if isinstance(result, (list, dict)) else str(result)
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا در اجرای دستور: {str(e)}")


@app.post("/api/hotspot/active", tags=["Hotspot"])
async def get_hotspot_active(connection: MikroTikConnection):
    """
    دریافت لیست کاربران فعال هات‌اسپات
    شامل اطلاعات برند گوشی، نوع دستگاه، hostname و device name
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = list(conn('/ip/hotspot/active/print'))
            else:
                resource = conn.get_resource('/ip/hotspot/active')
                result = resource.get()
            
            # افزودن اطلاعات دستگاه
            enriched_users = []
            for user in result:
                client_data = {
                    "ip_address": user.get('address', 'N/A'),
                    "mac_address": user.get('mac-address', 'N/A'),
                    "host_name": "N/A"
                }
                try:
                    enriched = await enrich_client_with_device_info(client_data)
                    # ترکیب اطلاعات اصلی با اطلاعات دستگاه
                    user_with_device = dict(user)
                    user_with_device.update({
                        "device_brand": enriched.get("device_brand", "Unknown"),
                        "device_vendor": enriched.get("device_vendor", "Unknown"),
                        "device_type": enriched.get("device_type", "Unknown"),
                        "device_name": enriched.get("device_name", "Unknown"),
                        "hostname": enriched.get("hostname", "Unknown"),
                        "is_phone": enriched.get("is_phone", False),
                        "is_mobile": enriched.get("is_mobile", False)
                    })
                    enriched_users.append(user_with_device)
                except:
                    enriched_users.append(user)
            
            return {
                "status": "success",
                "count": len(enriched_users),
                "active_users": enriched_users
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/hotspot/users", tags=["Hotspot"])
async def get_hotspot_users(connection: MikroTikConnection):
    """
    دریافت لیست کاربران تعریف‌شده هات‌اسپات
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = list(conn('/ip/hotspot/user/print'))
            else:
                resource = conn.get_resource('/ip/hotspot/user')
                result = resource.get()
            
            return {
                "status": "success",
                "count": len(result),
                "users": result
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/user-manager/users", tags=["User Manager"])
async def get_user_manager_users(connection: MikroTikConnection):
    """
    دریافت لیست کاربران User Manager
    در Winbox: Tool → User Manager → Users
    یا در Terminal: /tool/user-manager/user/print
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = list(conn('/tool/user-manager/user/print'))
            else:
                resource = conn.get_resource('/tool/user-manager/user')
                result = resource.get()
            
            return {
                "status": "success",
                "count": len(result),
                "users": result
            }
    except Exception as e:
        # اگر User Manager نصب نباشد، خطا برمی‌گرداند
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)} - ممکن است User Manager نصب نباشد")


@app.post("/api/user-manager/user/{username}", tags=["User Manager"])
async def get_user_manager_user_info(username: str, connection: MikroTikConnection):
    """
    دریافت اطلاعات کامل یک کاربر از User Manager
    شامل: حجم بسته، مصرف شده، باقی مانده، مدت بسته و غیره
    """
    try:
        with get_connection(connection) as conn:
            user_info = {
                "username": username,
                "found": False,
                "package_name": None,
                "package_type": None,
                "total_volume_bytes": 0,
                "total_volume_gb": 0.0,
                "used_bytes": 0,
                "used_gb": 0.0,
                "remaining_bytes": 0,
                "remaining_gb": 0.0,
                "usage_percentage": 0.0,
                "package_duration_days": None,
                "consumed_days": None,
                "remaining_days": None,
                "status": "active",
                "uptime": None,
                "bytes_in": 0,
                "bytes_out": 0,
                "packets_in": 0,
                "packets_out": 0
            }
            
            # جستجو در User Manager
            try:
                if LIBROUTEROS_AVAILABLE:
                    # جستجو با فیلتر name
                    users = list(conn('/tool/user-manager/user/print'))
                    user_mgr = None
                    for u in users:
                        if u.get('name') == username or u.get('username') == username:
                            user_mgr = u
                            break
                else:
                    resource = conn.get_resource('/tool/user-manager/user')
                    users = resource.get()
                    user_mgr = None
                    for u in users:
                        if u.get('name') == username or u.get('username') == username:
                            user_mgr = u
                            break
                
                if not user_mgr:
                    raise HTTPException(status_code=404, detail=f"کاربر {username} در User Manager یافت نشد")
                
                user_info['found'] = True
                
                # استخراج اطلاعات
                user_info['package_name'] = user_mgr.get('profile', user_mgr.get('package', 'N/A'))
                user_info['status'] = user_mgr.get('status', 'unknown')
                user_info['uptime'] = user_mgr.get('uptime', 'N/A')
                
                # حجم کل (limit-bytes-total)
                limit_bytes = user_mgr.get('limit-bytes-total', user_mgr.get('limit-bytes', '0'))
                if limit_bytes and limit_bytes != '0':
                    try:
                        total_bytes = int(limit_bytes)
                        user_info['total_volume_bytes'] = total_bytes
                        user_info['total_volume_gb'] = round(total_bytes / (1024**3), 2)
                        user_info['package_type'] = 'محدود'
                    except:
                        pass
                else:
                    user_info['package_type'] = 'نامحدود'
                
                # مصرف شده
                bytes_in = int(user_mgr.get('bytes-in', '0'))
                bytes_out = int(user_mgr.get('bytes-out', '0'))
                user_info['bytes_in'] = bytes_in
                user_info['bytes_out'] = bytes_out
                user_info['used_bytes'] = bytes_in + bytes_out
                user_info['used_gb'] = round(user_info['used_bytes'] / (1024**3), 2)
                
                # Packets
                user_info['packets_in'] = int(user_mgr.get('packets-in', '0'))
                user_info['packets_out'] = int(user_mgr.get('packets-out', '0'))
                
                # باقی مانده
                if user_info['total_volume_bytes'] > 0:
                    user_info['remaining_bytes'] = max(0, user_info['total_volume_bytes'] - user_info['used_bytes'])
                    user_info['remaining_gb'] = round(user_info['remaining_bytes'] / (1024**3), 2)
                    user_info['usage_percentage'] = round((user_info['used_bytes'] / user_info['total_volume_bytes']) * 100, 2)
                
                # مدت بسته (package duration)
                # در User Manager، معمولاً در profile یا package تعریف می‌شود
                # می‌توانیم از uptime استفاده کنیم یا از profile
                if user_mgr.get('uptime'):
                    uptime_str = user_mgr.get('uptime', '0s')
                    try:
                        # فرمت: 1d2h3m4s
                        days = 0
                        hours = 0
                        if 'd' in uptime_str:
                            parts = uptime_str.split('d')
                            days = int(parts[0])
                            if len(parts) > 1 and 'h' in parts[1]:
                                hours = int(parts[1].split('h')[0])
                        elif 'h' in uptime_str:
                            hours = int(uptime_str.split('h')[0])
                        
                        user_info['consumed_days'] = days + (hours / 24)
                    except:
                        pass
                
                return {
                    "status": "success",
                    "user_info": user_info,
                    "raw_data": user_mgr  # داده‌های خام برای بررسی
                }
                
            except HTTPException:
                raise
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"خطا در خواندن User Manager: {str(e)} - ممکن است User Manager نصب نباشد")
                
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/hotspot/kick", tags=["Hotspot"])
async def kick_hotspot_user(request: RemoveRequest):
    """
    قطع اتصال کاربر هات‌اسپات
    """
    try:
        with get_connection(request.connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                conn('/ip/hotspot/active/remove', **{'.id': request.item_id})
            else:
                resource = conn.get_resource('/ip/hotspot/active')
                resource.remove(id=request.item_id)
            
            return {
                "status": "success",
                "message": f"کاربر با شناسه {request.item_id} قطع شد"
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/ppp/active", tags=["PPP"])
async def get_ppp_active(connection: MikroTikConnection):
    """
    دریافت لیست کاربران فعال PPP (PPPoE, L2TP, etc.)
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = list(conn('/ppp/active/print'))
            else:
                resource = conn.get_resource('/ppp/active')
                result = resource.get()
            
            return {
                "status": "success",
                "count": len(result),
                "active_sessions": result
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/dhcp/leases", tags=["DHCP"])
async def get_dhcp_leases(connection: MikroTikConnection):
    """
    دریافت لیست DHCP leases
    شامل اطلاعات برند گوشی، نوع دستگاه، hostname و device name
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = list(conn('/ip/dhcp-server/lease/print'))
            else:
                resource = conn.get_resource('/ip/dhcp-server/lease')
                result = resource.get()
            
            # افزودن اطلاعات دستگاه
            enriched_leases = []
            for lease in result:
                client_data = {
                    "ip_address": lease.get('address', 'N/A'),
                    "mac_address": lease.get('mac-address', 'N/A'),
                    "host_name": lease.get('host-name', 'N/A')
                }
                try:
                    enriched = await enrich_client_with_device_info(client_data)
                    # ترکیب اطلاعات اصلی با اطلاعات دستگاه
                    lease_with_device = dict(lease)
                    lease_with_device.update({
                        "ip_address": lease.get('address', 'N/A'),  # اضافه کردن IP
                        "mac_address": lease.get('mac-address', 'N/A'),  # اضافه کردن MAC
                        "device_brand": enriched.get("device_brand", "Unknown"),
                        "device_vendor": enriched.get("device_vendor", "Unknown"),
                        "device_type": enriched.get("device_type", "Unknown"),
                        "device_name": enriched.get("device_name", lease.get('host-name', 'N/A')),
                        "hostname": enriched.get("hostname", lease.get('host-name', 'N/A')),
                        "is_phone": enriched.get("is_phone", False),
                        "is_mobile": enriched.get("is_mobile", False)
                    })
                    enriched_leases.append(lease_with_device)
                except Exception as e:
                    # اگر خطا رخ داد، حداقل اطلاعات اصلی را اضافه کن
                    lease_with_device = dict(lease)
                    lease_with_device.update({
                        "ip_address": lease.get('address', 'N/A'),
                        "mac_address": lease.get('mac-address', 'N/A'),
                        "device_brand": "Unknown",
                        "device_vendor": "Unknown",
                        "device_type": "Unknown",
                        "device_name": lease.get('host-name', 'N/A'),
                        "hostname": lease.get('host-name', 'N/A'),
                        "is_phone": False,
                        "is_mobile": False
                    })
                    enriched_leases.append(lease_with_device)
            
            return {
                "status": "success",
                "count": len(enriched_leases),
                "leases": enriched_leases
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


class MakeStaticLeaseRequest(BaseModel):
    connection: MikroTikConnection
    mac_address: Optional[str] = Field(None, description="MAC address دستگاه (اختیاری - اگر IP داده نشده باشد، اجباری است)")
    ip_address: Optional[str] = Field(None, description="IP address برای Static Lease (اختیاری - اگر داده نشود، از Dynamic Lease استفاده می‌شود)")
    hostname: Optional[str] = Field(None, description="Hostname برای Static Lease (اختیاری)")
    comment: Optional[str] = Field(None, description="Comment برای Static Lease (اختیاری)")


@app.post("/api/dhcp/make-static", tags=["DHCP"])
async def make_static_lease(request: MakeStaticLeaseRequest):
    """
    تبدیل Dynamic DHCP Lease به Static Lease
    
    این endpoint یک Dynamic Lease را پیدا می‌کند و آن را به Static تبدیل می‌کند.
    Static Lease یعنی IP address همیشه یکسان است و expire نمی‌شود.
    
    مزایا:
    - IP address ثابت می‌ماند
    - Hostname ثابت می‌ماند
    - شناسایی دستگاه آسان‌تر می‌شود
    - برای Ban بهتر است
    
    مثال:
    {
      "connection": {...},
      "mac_address": "A6:5F:E7:B4:DD:87",
      "ip_address": "192.168.88.100",  // اختیاری
      "hostname": "iPhone-Ali",  // اختیاری
      "comment": "دستگاه علی"  // اختیاری
    }
    """
    try:
        with get_connection(request.connection) as conn:
            if not request.mac_address and not request.ip_address:
                raise ValueError("باید MAC address یا IP address را وارد کنید")
            
            # پیدا کردن Dynamic Lease
            lease_found = None
            lease_id = None
            
            try:
                if LIBROUTEROS_AVAILABLE:
                    leases = list(conn('/ip/dhcp-server/lease/print'))
                else:
                    resource = conn.get_resource('/ip/dhcp-server/lease')
                    leases = resource.get()
                
                for lease in leases:
                    # بررسی MAC
                    if request.mac_address:
                        lease_mac = lease.get('mac-address', '')
                        if lease_mac and lease_mac.upper() == request.mac_address.upper():
                            lease_found = lease
                            lease_id = lease.get('.id', lease.get('id'))
                            break
                    
                    # بررسی IP
                    if request.ip_address and not lease_found:
                        lease_ip = lease.get('address', '')
                        if lease_ip == request.ip_address:
                            lease_found = lease
                            lease_id = lease.get('.id', lease.get('id'))
                            break
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"خطا در پیدا کردن lease: {str(e)}")
            
            if not lease_found:
                raise HTTPException(status_code=404, detail="Lease پیدا نشد. مطمئن شوید که دستگاه متصل است و Dynamic Lease دارد.")
            
            # بررسی اینکه آیا قبلاً Static است
            if lease_found.get('dynamic', 'true').lower() == 'false':
                return {
                    "status": "info",
                    "message": "این Lease قبلاً Static است",
                    "lease": {
                        "ip_address": lease_found.get('address', 'N/A'),
                        "mac_address": lease_found.get('mac-address', 'N/A'),
                        "hostname": lease_found.get('host-name', 'N/A'),
                        "is_static": True
                    }
                }
            
            # تبدیل به Static Lease
            try:
                # استفاده از make-static command
                if LIBROUTEROS_AVAILABLE:
                    # در MikroTik، make-static یک lease را به static تبدیل می‌کند
                    make_static_gen = conn('/ip/dhcp-server/lease/make-static', **{'.id': lease_id})
                    list(make_static_gen)  # iterate کردن generator
                else:
                    resource = conn.get_resource('/ip/dhcp-server/lease')
                    # در routeros_api، باید از set استفاده کنیم
                    resource.set(id=lease_id, dynamic='false')
                
                # اگر IP جدید داده شده، تنظیم کن
                if request.ip_address and request.ip_address != lease_found.get('address'):
                    try:
                        if LIBROUTEROS_AVAILABLE:
                            set_gen = conn('/ip/dhcp-server/lease/set', **{'.id': lease_id, 'address': request.ip_address})
                            list(set_gen)
                        else:
                            resource = conn.get_resource('/ip/dhcp-server/lease')
                            resource.set(id=lease_id, address=request.ip_address)
                    except Exception as e:
                        # اگر IP تنظیم نشد، خطا نده (ممکن است IP قبلاً استفاده شده باشد)
                        pass
                
                # اگر Hostname داده شده، تنظیم کن
                if request.hostname:
                    try:
                        if LIBROUTEROS_AVAILABLE:
                            set_gen = conn('/ip/dhcp-server/lease/set', **{'.id': lease_id, 'host-name': request.hostname})
                            list(set_gen)
                        else:
                            resource = conn.get_resource('/ip/dhcp-server/lease')
                            resource.set(id=lease_id, host_name=request.hostname)
                    except Exception as e:
                        pass
                
                # اگر Comment داده شده، تنظیم کن
                if request.comment:
                    try:
                        if LIBROUTEROS_AVAILABLE:
                            set_gen = conn('/ip/dhcp-server/lease/set', **{'.id': lease_id, 'comment': request.comment})
                            list(set_gen)
                        else:
                            resource = conn.get_resource('/ip/dhcp-server/lease')
                            resource.set(id=lease_id, comment=request.comment)
                    except Exception as e:
                        pass
                
                # دریافت اطلاعات نهایی
                try:
                    if LIBROUTEROS_AVAILABLE:
                        updated_leases = list(conn('/ip/dhcp-server/lease/print', **{'.id': lease_id}))
                        if updated_leases:
                            updated_lease = updated_leases[0]
                        else:
                            updated_lease = lease_found
                    else:
                        resource = conn.get_resource('/ip/dhcp-server/lease')
                        updated_lease = resource.get(id=lease_id)
                        if not updated_lease:
                            updated_lease = lease_found
                except:
                    updated_lease = lease_found
                
                return {
                    "status": "success",
                    "message": "Lease با موفقیت به Static تبدیل شد",
                    "lease": {
                        "ip_address": updated_lease.get('address', lease_found.get('address', 'N/A')),
                        "mac_address": updated_lease.get('mac-address', lease_found.get('mac-address', 'N/A')),
                        "hostname": updated_lease.get('host-name', request.hostname or lease_found.get('host-name', 'N/A')),
                        "comment": updated_lease.get('comment', request.comment or 'N/A'),
                        "is_static": True,
                        "dynamic": updated_lease.get('dynamic', 'false')
                    },
                    "benefits": [
                        "IP address همیشه یکسان است",
                        "Hostname ثابت می‌ماند",
                        "شناسایی دستگاه آسان‌تر است",
                        "برای Ban بهتر است"
                    ]
                }
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"خطا در تبدیل به Static: {str(e)}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/queue/simple", tags=["Queue"])
async def get_queues(connection: MikroTikConnection):
    """
    دریافت لیست Simple Queues
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = list(conn('/queue/simple/print'))
            else:
                resource = conn.get_resource('/queue/simple')
                result = resource.get()
            
            return {
                "status": "success",
                "count": len(result),
                "queues": result
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/queue/add", tags=["Queue"])
async def add_queue(request: AddQueueRequest):
    """
    اضافه کردن Simple Queue جدید
    """
    try:
        with get_connection(request.connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = conn('/queue/simple/add', **{'name': request.name, 'target': request.target, 'max-limit': request.max_limit})
            else:
                resource = conn.get_resource('/queue/simple')
                result = resource.add(name=request.name, target=request.target, max_limit=request.max_limit)
            
            return {
                "status": "success",
                "message": "صف با موفقیت اضافه شد",
                "result": result if isinstance(result, dict) else str(result)
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/interface/list", tags=["Interface"])
async def get_interfaces(connection: MikroTikConnection):
    """
    دریافت لیست اینترفیس‌ها
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = list(conn('/interface/print'))
            else:
                resource = conn.get_resource('/interface')
                result = resource.get()
            
            return {
                "status": "success",
                "count": len(result),
                "interfaces": result
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/system/resource", tags=["System"])
async def get_system_resource(connection: MikroTikConnection):
    """
    دریافت اطلاعات منابع سیستم (CPU, Memory, Uptime, etc.)
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = list(conn('/system/resource/print'))
            else:
                resource = conn.get_resource('/system/resource')
                result = resource.get()
            
            return {
                "status": "success",
                "resource": result[0] if result else None
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/system/identity", tags=["System"])
async def get_system_identity(connection: MikroTikConnection):
    """
    دریافت نام (Identity) روتر
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = list(conn('/system/identity/print'))
            else:
                resource = conn.get_resource('/system/identity')
                result = resource.get()
            
            return {
                "status": "success",
                "identity": result[0] if result else None
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/wireless/access-list", tags=["Wireless"])
async def get_wireless_access_list(connection: MikroTikConnection):
    """
    دریافت لیست Wireless Access List
    برای بررسی MAC address های block شده
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                access_list = list(conn('/interface/wireless/access-list/print'))
            else:
                resource = conn.get_resource('/interface/wireless/access-list')
                access_list = resource.get()
            
            return {
                "status": "success",
                "count": len(access_list),
                "access_list": access_list
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/wireless/registration-table", tags=["Wireless"])
async def get_wireless_registrations(connection: MikroTikConnection):
    """
    دریافت جدول ثبت‌نام وای‌فای (Wireless Clients)
    شامل اطلاعات برند گوشی، نوع دستگاه، hostname و device name
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = list(conn('/interface/wireless/registration-table/print'))
            else:
                resource = conn.get_resource('/interface/wireless/registration-table')
                result = resource.get()
            
            # دریافت ARP table برای mapping MAC به IP
            arp_table = {}
            try:
                if LIBROUTEROS_AVAILABLE:
                    arp_entries = list(conn('/ip/arp/print'))
                else:
                    resource = conn.get_resource('/ip/arp')
                    arp_entries = resource.get()
                
                for arp in arp_entries:
                    ip = arp.get('address', '')
                    mac = arp.get('mac-address', '')
                    if ip and mac:
                        arp_table[mac.upper()] = ip
            except:
                pass
            
            # افزودن اطلاعات دستگاه
            enriched_clients = []
            for client in result:
                mac = client.get('mac-address', '')
                ip = arp_table.get(mac.upper(), 'N/A')
                client_data = {
                    "ip_address": ip,
                    "mac_address": mac,
                    "host_name": client.get('host-name', 'N/A')
                }
                try:
                    enriched = await enrich_client_with_device_info(client_data)
                    # ترکیب اطلاعات اصلی با اطلاعات دستگاه
                    client_with_device = dict(client)
                    client_with_device.update({
                        "ip_address": ip,
                        "device_brand": enriched.get("device_brand", "Unknown"),
                        "device_vendor": enriched.get("device_vendor", "Unknown"),
                        "device_type": enriched.get("device_type", "Unknown"),
                        "device_name": enriched.get("device_name", "Unknown"),
                        "hostname": enriched.get("hostname", client.get('host-name', 'N/A')),
                        "is_phone": enriched.get("is_phone", False),
                        "is_mobile": enriched.get("is_mobile", False)
                    })
                    enriched_clients.append(client_with_device)
                except:
                    client_with_device = dict(client)
                    client_with_device["ip_address"] = ip
                    enriched_clients.append(client_with_device)
            
            return {
                "status": "success",
                "count": len(enriched_clients),
                "wireless_clients": enriched_clients
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/clients/all", tags=["Clients"])
async def get_all_clients(connection: MikroTikConnection):
    """
    دریافت همه کاربران و دستگاه‌های متصل (Hotspot, Wireless, DHCP, PPP)
    این endpoint تمام کاربران را از منابع مختلف جمع‌آوری می‌کند
    """
    try:
        with get_connection(connection) as conn:
            all_clients = []
            
            # 1. Hotspot Active Users
            try:
                if LIBROUTEROS_AVAILABLE:
                    hotspot_active = list(conn('/ip/hotspot/active/print'))
                else:
                    resource = conn.get_resource('/ip/hotspot/active')
                    hotspot_active = resource.get()
                
                for user in hotspot_active:
                    all_clients.append({
                        "type": "hotspot",
                        "source": "hotspot_active",
                        "user": user.get('user', 'N/A'),
                        "ip_address": user.get('address', 'N/A'),
                        "mac_address": user.get('mac-address', 'N/A'),
                        "uptime": user.get('uptime', 'N/A'),
                        "bytes_in": user.get('bytes-in', '0'),
                        "bytes_out": user.get('bytes-out', '0'),
                        "login_by": user.get('login-by', 'N/A'),
                        "server": user.get('server', 'N/A'),
                        "id": user.get('.id', 'N/A'),
                        "raw_data": user
                    })
            except Exception as e:
                hotspot_active = []
            
            # 2. Wireless Clients
            try:
                if LIBROUTEROS_AVAILABLE:
                    wireless_clients = list(conn('/interface/wireless/registration-table/print'))
                else:
                    resource = conn.get_resource('/interface/wireless/registration-table')
                    wireless_clients = resource.get()
                
                for client in wireless_clients:
                    all_clients.append({
                        "type": "wireless",
                        "source": "wireless_registration",
                        "mac_address": client.get('mac-address', 'N/A'),
                        "interface": client.get('interface', 'N/A'),
                        "ap": client.get('ap', 'N/A'),
                        "ssid": client.get('ssid', 'N/A'),
                        "rx_rate": client.get('rx-rate', 'N/A'),
                        "tx_rate": client.get('tx-rate', 'N/A'),
                        "signal_strength": client.get('signal-strength', 'N/A'),
                        "signal_to_noise": client.get('signal-to-noise', 'N/A'),
                        "tx_ccq": client.get('tx-ccq', 'N/A'),
                        "rx_ccq": client.get('rx-ccq', 'N/A'),
                        "uptime": client.get('uptime', 'N/A'),
                        "bytes": client.get('bytes', '0'),
                        "packets": client.get('packets', '0'),
                        "id": client.get('.id', 'N/A'),
                        "raw_data": client
                    })
            except Exception as e:
                wireless_clients = []
            
            # 3. DHCP Leases (Bound)
            try:
                if LIBROUTEROS_AVAILABLE:
                    dhcp_leases = list(conn('/ip/dhcp-server/lease/print'))
                else:
                    resource = conn.get_resource('/ip/dhcp-server/lease')
                    dhcp_leases = resource.get()
                
                # فقط lease های bound را اضافه می‌کنیم
                for lease in dhcp_leases:
                    if lease.get('status', '').lower() == 'bound':
                        all_clients.append({
                            "type": "dhcp",
                            "source": "dhcp_lease",
                            "ip_address": lease.get('address', 'N/A'),
                            "mac_address": lease.get('mac-address', 'N/A'),
                            "host_name": lease.get('host-name', 'N/A'),
                            "status": lease.get('status', 'N/A'),
                            "server": lease.get('server', 'N/A'),
                            "expires_after": lease.get('expires-after', 'N/A'),
                            "active_address": lease.get('active-address', 'N/A'),
                            "active_mac_address": lease.get('active-mac-address', 'N/A'),
                            "id": lease.get('.id', 'N/A'),
                            "raw_data": lease
                        })
            except Exception as e:
                dhcp_leases = []
            
            # 4. PPP Active Users
            try:
                if LIBROUTEROS_AVAILABLE:
                    ppp_active = list(conn('/ppp/active/print'))
                else:
                    resource = conn.get_resource('/ppp/active')
                    ppp_active = resource.get()
                
                for user in ppp_active:
                    all_clients.append({
                        "type": "ppp",
                        "source": "ppp_active",
                        "name": user.get('name', 'N/A'),
                        "service": user.get('service', 'N/A'),
                        "address": user.get('address', 'N/A'),
                        "uptime": user.get('uptime', 'N/A'),
                        "caller_id": user.get('caller-id', 'N/A'),
                        "bytes_in": user.get('bytes-in', '0'),
                        "bytes_out": user.get('bytes-out', '0'),
                        "id": user.get('.id', 'N/A'),
                        "raw_data": user
                    })
            except Exception as e:
                ppp_active = []
            
            # افزودن اطلاعات دستگاه به همه clients
            enriched_clients = []
            for client in all_clients:
                try:
                    enriched_client = await enrich_client_with_device_info(client)
                    enriched_clients.append(enriched_client)
                except Exception as e:
                    # اگر خطا در تشخیص دستگاه رخ داد، client را بدون اطلاعات اضافی اضافه کن
                    enriched_clients.append(client)
            
            return {
                "status": "success",
                "total_count": len(enriched_clients),
                "by_type": {
                    "hotspot": len([c for c in enriched_clients if c["type"] == "hotspot"]),
                    "wireless": len([c for c in enriched_clients if c["type"] == "wireless"]),
                    "dhcp": len([c for c in enriched_clients if c["type"] == "dhcp"]),
                    "ppp": len([c for c in enriched_clients if c["type"] == "ppp"])
                },
                "clients": enriched_clients
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/clients/detailed", tags=["Clients"])
async def get_clients_detailed(connection: MikroTikConnection):
    """
    دریافت جزئیات کامل همه کاربران با اطلاعات اضافی
    شامل: Hotspot, Wireless, DHCP, PPP, ARP, Queue information
    و اطلاعات برند گوشی، نوع دستگاه، hostname و device name
    """
    try:
        with get_connection(connection) as conn:
            detailed_clients = []
            
            # دریافت ARP table برای mapping IP به MAC
            arp_table = {}
            try:
                if LIBROUTEROS_AVAILABLE:
                    arp_entries = list(conn('/ip/arp/print'))
                else:
                    resource = conn.get_resource('/ip/arp')
                    arp_entries = resource.get()
                
                for arp in arp_entries:
                    ip = arp.get('address', '')
                    mac = arp.get('mac-address', '')
                    if ip and mac:
                        arp_table[ip] = mac
                        arp_table[mac.upper()] = ip
            except:
                pass
            
            # دریافت Queue information
            queues = {}
            try:
                if LIBROUTEROS_AVAILABLE:
                    queue_list = list(conn('/queue/simple/print'))
                else:
                    resource = conn.get_resource('/queue/simple')
                    queue_list = resource.get()
                
                for queue in queue_list:
                    target = queue.get('target', '')
                    if target:
                        queues[target] = {
                            "name": queue.get('name', 'N/A'),
                            "max_limit": queue.get('max-limit', 'N/A'),
                            "bytes": queue.get('bytes', '0'),
                            "packets": queue.get('packets', '0'),
                            "rate": queue.get('rate', 'N/A')
                        }
            except:
                pass
            
            # 1. Hotspot Active Users
            try:
                if LIBROUTEROS_AVAILABLE:
                    hotspot_active = list(conn('/ip/hotspot/active/print'))
                else:
                    resource = conn.get_resource('/ip/hotspot/active')
                    hotspot_active = resource.get()
                
                for user in hotspot_active:
                    ip = user.get('address', '')
                    mac = user.get('mac-address', '')
                    detailed_clients.append({
                        "type": "hotspot",
                        "user": user.get('user', 'N/A'),
                        "ip_address": ip,
                        "mac_address": mac,
                        "uptime": user.get('uptime', 'N/A'),
                        "bytes_in": user.get('bytes-in', '0'),
                        "bytes_out": user.get('bytes-out', '0'),
                        "total_bytes": str(int(user.get('bytes-in', '0')) + int(user.get('bytes-out', '0'))),
                        "login_by": user.get('login-by', 'N/A'),
                        "server": user.get('server', 'N/A'),
                        "idle_timeout": user.get('idle-timeout', 'N/A'),
                        "queue_info": queues.get(ip, None),
                        "id": user.get('.id', 'N/A'),
                        "raw_data": user
                    })
            except:
                pass
            
            # 2. Wireless Clients
            try:
                if LIBROUTEROS_AVAILABLE:
                    wireless_clients = list(conn('/interface/wireless/registration-table/print'))
                else:
                    resource = conn.get_resource('/interface/wireless/registration-table')
                    wireless_clients = resource.get()
                
                for client in wireless_clients:
                    mac = client.get('mac-address', '')
                    ip = arp_table.get(mac.upper(), 'N/A')
                    detailed_clients.append({
                        "type": "wireless",
                        "mac_address": mac,
                        "ip_address": ip,
                        "interface": client.get('interface', 'N/A'),
                        "ssid": client.get('ssid', 'N/A'),
                        "rx_rate": client.get('rx-rate', 'N/A'),
                        "tx_rate": client.get('tx-rate', 'N/A'),
                        "signal_strength": client.get('signal-strength', 'N/A'),
                        "signal_to_noise": client.get('signal-to-noise', 'N/A'),
                        "tx_ccq": client.get('tx-ccq', 'N/A'),
                        "rx_ccq": client.get('rx-ccq', 'N/A'),
                        "uptime": client.get('uptime', 'N/A'),
                        "bytes": client.get('bytes', '0'),
                        "packets": client.get('packets', '0'),
                        "queue_info": queues.get(ip, None) if ip != 'N/A' else None,
                        "id": client.get('.id', 'N/A'),
                        "raw_data": client
                    })
            except:
                pass
            
            # 3. DHCP Leases (Bound)
            try:
                if LIBROUTEROS_AVAILABLE:
                    dhcp_leases = list(conn('/ip/dhcp-server/lease/print'))
                else:
                    resource = conn.get_resource('/ip/dhcp-server/lease')
                    dhcp_leases = resource.get()
                
                for lease in dhcp_leases:
                    if lease.get('status', '').lower() == 'bound':
                        ip = lease.get('address', '')
                        mac = lease.get('mac-address', '')
                        detailed_clients.append({
                            "type": "dhcp",
                            "ip_address": ip,
                            "mac_address": mac,
                            "host_name": lease.get('host-name', 'N/A'),
                            "status": lease.get('status', 'N/A'),
                            "expires_after": lease.get('expires-after', 'N/A'),
                            "active_address": lease.get('active-address', 'N/A'),
                            "active_mac_address": lease.get('active-mac-address', 'N/A'),
                            "queue_info": queues.get(ip, None),
                            "id": lease.get('.id', 'N/A'),
                            "raw_data": lease
                        })
            except:
                pass
            
            # 4. PPP Active Users
            try:
                if LIBROUTEROS_AVAILABLE:
                    ppp_active = list(conn('/ppp/active/print'))
                else:
                    resource = conn.get_resource('/ppp/active')
                    ppp_active = resource.get()
                
                for user in ppp_active:
                    ip = user.get('address', '')
                    detailed_clients.append({
                        "type": "ppp",
                        "name": user.get('name', 'N/A'),
                        "service": user.get('service', 'N/A'),
                        "ip_address": ip,
                        "uptime": user.get('uptime', 'N/A'),
                        "caller_id": user.get('caller-id', 'N/A'),
                        "bytes_in": user.get('bytes-in', '0'),
                        "bytes_out": user.get('bytes-out', '0'),
                        "total_bytes": str(int(user.get('bytes-in', '0')) + int(user.get('bytes-out', '0'))),
                        "queue_info": queues.get(ip, None),
                        "id": user.get('.id', 'N/A'),
                        "raw_data": user
                    })
            except:
                pass
            
            # افزودن اطلاعات دستگاه به همه clients
            enriched_clients = []
            for client in detailed_clients:
                try:
                    enriched_client = await enrich_client_with_device_info(client)
                    enriched_clients.append(enriched_client)
                except Exception as e:
                    # اگر خطا در تشخیص دستگاه رخ داد، client را بدون اطلاعات اضافی اضافه کن
                    enriched_clients.append(client)
            
            return {
                "status": "success",
                "total_count": len(enriched_clients),
                "by_type": {
                    "hotspot": len([c for c in enriched_clients if c["type"] == "hotspot"]),
                    "wireless": len([c for c in enriched_clients if c["type"] == "wireless"]),
                    "dhcp": len([c for c in enriched_clients if c["type"] == "dhcp"]),
                    "ppp": len([c for c in enriched_clients if c["type"] == "ppp"])
                },
                "clients": enriched_clients
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/clients/connected", tags=["Clients"])
async def get_connected_clients(connection: MikroTikConnection):
    """
    دریافت لیست همه کاربران متصل (Wireless + LAN)
    این endpoint فقط کاربران فعال را برمی‌گرداند
    شامل اطلاعات برند گوشی، نوع دستگاه، hostname و device name
    """
    try:
        with get_connection(connection) as conn:
            connected_clients = []
            
            # دریافت DHCP leases اول (برای استفاده از hostname)
            dhcp_leases_dict = {}  # MAC -> lease info
            try:
                if LIBROUTEROS_AVAILABLE:
                    dhcp_leases = list(conn('/ip/dhcp-server/lease/print'))
                else:
                    resource = conn.get_resource('/ip/dhcp-server/lease')
                    dhcp_leases = resource.get()
                
                for lease in dhcp_leases:
                    if lease.get('status', '').lower() == 'bound':
                        mac = lease.get('mac-address', '').upper()
                        if mac:
                            dhcp_leases_dict[mac] = lease
            except:
                pass
            
            # 1. Wireless Clients
            try:
                if LIBROUTEROS_AVAILABLE:
                    wireless_clients = list(conn('/interface/wireless/registration-table/print'))
                else:
                    resource = conn.get_resource('/interface/wireless/registration-table')
                    wireless_clients = resource.get()
                
                # دریافت ARP table برای mapping MAC به IP
                arp_table = {}
                try:
                    if LIBROUTEROS_AVAILABLE:
                        arp_entries = list(conn('/ip/arp/print'))
                    else:
                        resource = conn.get_resource('/ip/arp')
                        arp_entries = resource.get()
                    
                    for arp in arp_entries:
                        ip = arp.get('address', '')
                        mac = arp.get('mac-address', '')
                        if ip and mac:
                            arp_table[mac.upper()] = ip
                except:
                    pass
                
                for client in wireless_clients:
                    mac = client.get('mac-address', '')
                    mac_upper = mac.upper() if mac else ''
                    ip = arp_table.get(mac_upper, 'N/A')
                    
                    # استفاده از hostname از DHCP lease اگر موجود باشد
                    hostname = client.get('host-name', 'N/A')
                    if (hostname == 'N/A' or not hostname) and mac_upper in dhcp_leases_dict:
                        hostname = dhcp_leases_dict[mac_upper].get('host-name', 'N/A')
                    
                    connected_clients.append({
                        "connection_type": "wireless",
                        "ip_address": ip,
                        "mac_address": mac,
                        "host_name": hostname,
                        "interface": client.get('interface', 'N/A'),
                        "ssid": client.get('ssid', 'N/A'),
                        "signal_strength": client.get('signal-strength', 'N/A'),
                        "rx_rate": client.get('rx-rate', 'N/A'),
                        "tx_rate": client.get('tx-rate', 'N/A'),
                        "uptime": client.get('uptime', 'N/A'),
                        "bytes": client.get('bytes', '0'),
                        "packets": client.get('packets', '0'),
                        "id": client.get('.id', 'N/A')
                    })
            except:
                pass
            
            # 2. DHCP Leases (Bound) - این شامل LAN و Wireless می‌شود
            try:
                # بررسی اینکه آیا wireless است یا LAN
                wireless_macs = {c.get('mac_address', '').upper() for c in connected_clients}
                
                for mac_upper, lease in dhcp_leases_dict.items():
                    if mac_upper not in wireless_macs:
                        ip = lease.get('address', '')
                        connected_clients.append({
                            "connection_type": "lan",
                            "ip_address": ip,
                            "mac_address": lease.get('mac-address', ''),
                            "host_name": lease.get('host-name', 'N/A'),
                            "interface": lease.get('interface', 'N/A'),
                            "status": lease.get('status', 'N/A'),
                            "expires_after": lease.get('expires-after', 'N/A'),
                            "id": lease.get('.id', 'N/A')
                        })
            except:
                pass
            
            # 3. Hotspot Active (اگر hotspot فعال باشد)
            try:
                if LIBROUTEROS_AVAILABLE:
                    hotspot_active = list(conn('/ip/hotspot/active/print'))
                else:
                    resource = conn.get_resource('/ip/hotspot/active')
                    hotspot_active = resource.get()
                
                for user in hotspot_active:
                    ip = user.get('address', '')
                    mac = user.get('mac-address', '')
                    # اگر قبلاً اضافه نشده
                    if not any(c.get('ip_address') == ip or c.get('mac_address', '').upper() == mac.upper() for c in connected_clients):
                        connected_clients.append({
                            "connection_type": "hotspot",
                            "ip_address": ip,
                            "mac_address": mac,
                            "user": user.get('user', 'N/A'),
                            "uptime": user.get('uptime', 'N/A'),
                            "bytes_in": user.get('bytes-in', '0'),
                            "bytes_out": user.get('bytes-out', '0'),
                            "id": user.get('.id', 'N/A')
                        })
            except:
                pass
            
            # افزودن اطلاعات دستگاه به همه clients
            enriched_clients = []
            for client in connected_clients:
                try:
                    enriched_client = await enrich_client_with_device_info(client)
                    enriched_clients.append(enriched_client)
                except Exception as e:
                    # اگر خطا در تشخیص دستگاه رخ داد، client را بدون اطلاعات اضافی اضافه کن
                    enriched_clients.append(client)
            
            return {
                "status": "success",
                "total_count": len(enriched_clients),
                "by_type": {
                    "wireless": len([c for c in enriched_clients if c["connection_type"] == "wireless"]),
                    "lan": len([c for c in enriched_clients if c["connection_type"] == "lan"]),
                    "hotspot": len([c for c in enriched_clients if c["connection_type"] == "hotspot"])
                },
                "clients": enriched_clients
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


def convert_mbps_to_mikrotik_format(mbps: float) -> str:
    """
    تبدیل مگابیت بر ثانیه به فرمت MikroTik
    مثال: 5.5 -> "5.5M", 0.5 -> "512k", 100 -> "100M"
    """
    if mbps >= 1:
        # اگر بیشتر از 1 مگابیت است، به صورت M نمایش بده
        if mbps == int(mbps):
            return f"{int(mbps)}M"
        else:
            return f"{mbps}M"
    else:
        # اگر کمتر از 1 مگابیت است، به کیلوبیت تبدیل کن
        kbps = int(mbps * 1024)
        return f"{kbps}k"


@app.post("/api/clients/set-speed", tags=["Clients"])
async def set_client_speed(request: SetSpeedRequest):
    """
    تنظیم سرعت کاربر (افزایش یا کاهش)
    
    این endpoint ابتدا IP را بررسی می‌کند و سپس محدودیت را اعمال می‌کند.
    
    دو روش برای تعیین سرعت:
    1. استفاده از download_mbps و upload_mbps (توصیه می‌شود) - سرعت به مگابیت بر ثانیه
       مثال: {"download_mbps": 5.5, "upload_mbps": 1.5} -> 5.5M/1.5M
    2. استفاده از max_limit و upload_limit - سرعت به فرمت MikroTik (مثال: "5M/1M")
    
    اگر queue وجود داشته باشد، آن را update می‌کند، در غیر این صورت queue جدید ایجاد می‌کند
    
    مثال استفاده با مگابیت:
    {
        "connection": {"host": "192.168.88.1", "username": "admin", "password": "admin123", "port": 8728, "use_ssl": false},
        "ip_address": "192.168.88.100",
        "download_mbps": 10,
        "upload_mbps": 2
    }
    
    مثال استفاده با فرمت MikroTik:
    {
        "connection": {"host": "192.168.88.1", "username": "admin", "password": "admin123", "port": 8728, "use_ssl": false},
        "ip_address": "192.168.88.100",
        "max_limit": "10M",
        "upload_limit": "2M"
    }
    """
    import ipaddress
    
    try:
        ip = request.ip_address.strip()
        
        # بررسی فرمت IP
        try:
            ip_obj = ipaddress.ip_address(ip)
            if ip_obj.is_loopback or ip_obj.is_multicast or ip_obj.is_link_local:
                raise HTTPException(
                    status_code=400,
                    detail=f"IP {ip} معتبر نیست (loopback, multicast یا link-local)"
                )
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"فرمت IP {ip} معتبر نیست"
            )
        
        # بررسی وجود IP در شبکه قبل از اعمال محدودیت
        with get_connection(request.connection) as conn:
            ip_exists = False
            ip_source = None
            
            # بررسی در DHCP leases
            try:
                if LIBROUTEROS_AVAILABLE:
                    dhcp_leases = list(conn('/ip/dhcp-server/lease/print'))
                else:
                    resource = conn.get_resource('/ip/dhcp-server/lease')
                    dhcp_leases = resource.get()
                
                for lease in dhcp_leases:
                    if lease.get('address', '') == ip:
                        ip_exists = True
                        ip_source = "dhcp"
                        break
            except:
                pass
            
            # بررسی در ARP table
            if not ip_exists:
                try:
                    if LIBROUTEROS_AVAILABLE:
                        arp_entries = list(conn('/ip/arp/print'))
                    else:
                        resource = conn.get_resource('/ip/arp')
                        arp_entries = resource.get()
                    
                    for arp in arp_entries:
                        if arp.get('address', '') == ip:
                            ip_exists = True
                            ip_source = "arp"
                            break
                except:
                    pass
            
            # بررسی در Hotspot active
            if not ip_exists:
                try:
                    if LIBROUTEROS_AVAILABLE:
                        hotspot_active = list(conn('/ip/hotspot/active/print'))
                    else:
                        resource = conn.get_resource('/ip/hotspot/active')
                        hotspot_active = resource.get()
                    
                    for client in hotspot_active:
                        if client.get('address', '') == ip:
                            ip_exists = True
                            ip_source = "hotspot"
                            break
                except:
                    pass
            
            # اگر IP در شبکه یافت نشد، خطا برگردان
            if not ip_exists:
                raise HTTPException(
                    status_code=404,
                    detail=f"IP {ip} در شبکه یافت نشد. لطفاً ابتدا از endpoint /api/clients/check-ip استفاده کنید تا IP را بررسی کنید."
                )
            
            # بررسی اینکه آیا queue برای این IP وجود دارد
            existing_queue = None
            try:
                if LIBROUTEROS_AVAILABLE:
                    queues = list(conn('/queue/simple/print'))
                else:
                    resource = conn.get_resource('/queue/simple')
                    queues = resource.get()
                
                for queue in queues:
                    target = queue.get('target', '')
                    # بررسی اینکه آیا target شامل IP است
                    if ip in target or target == f"{ip}/32":
                        existing_queue = queue
                        break
            except:
                pass
            
            # تبدیل سرعت به فرمت MikroTik
            max_limit = None
            
            # اولویت 1: استفاده از download_mbps و upload_mbps (روش جدید)
            if request.download_mbps is not None:
                download_str = convert_mbps_to_mikrotik_format(request.download_mbps)
                if request.upload_mbps is not None:
                    upload_str = convert_mbps_to_mikrotik_format(request.upload_mbps)
                    max_limit = f"{download_str}/{upload_str}"
                else:
                    # اگر فقط download داده شده، برای هر دو استفاده می‌شود
                    max_limit = download_str
            # اولویت 2: استفاده از max_limit و upload_limit (روش قدیمی - برای سازگاری)
            elif request.max_limit:
                if request.upload_limit:
                    max_limit = f"{request.max_limit}/{request.upload_limit}"
                else:
                    max_limit = request.max_limit
            else:
                raise HTTPException(
                    status_code=400, 
                    detail="لطفاً یکی از این فیلدها را ارسال کنید: download_mbps یا max_limit"
                )
            
            if max_limit.lower() == "unlimited" or max_limit == "":
                # حذف محدودیت - حذف queue
                if existing_queue:
                    queue_id = existing_queue.get('.id', existing_queue.get('id'))
                    if LIBROUTEROS_AVAILABLE:
                        conn('/queue/simple/remove', **{'.id': queue_id})
                    else:
                        resource = conn.get_resource('/queue/simple')
                        resource.remove(id=queue_id)
                    return {
                        "status": "success",
                        "message": f"محدودیت سرعت برای {ip} حذف شد",
                        "action": "removed"
                    }
            else:
                # ایجاد یا update queue
                if existing_queue:
                    # Update queue موجود
                    queue_id = existing_queue.get('.id', existing_queue.get('id'))
                    if LIBROUTEROS_AVAILABLE:
                        conn('/queue/simple/set', **{'.id': queue_id, 'max-limit': max_limit})
                    else:
                        resource = conn.get_resource('/queue/simple')
                        resource.set(id=queue_id, max_limit=max_limit)
                    return {
                        "status": "success",
                        "message": f"سرعت {ip} به {max_limit} تنظیم شد",
                        "action": "updated",
                        "ip": ip,
                        "speed_limit": max_limit
                    }
                else:
                    # ایجاد queue جدید
                    queue_name = f"limit-{ip.replace('.', '-')}"
                    try:
                        # ایجاد queue
                        queue_created = False
                        queue_id = None
                        
                        if LIBROUTEROS_AVAILABLE:
                            # librouteros معمولاً exception می‌دهد اگر خطا باشد
                            try:
                                # ایجاد queue با پارامترهای دقیق
                                # در MikroTik، target باید به صورت IP/32 باشد
                                queue_params = {
                                    'name': queue_name,
                                    'target': f"{ip}/32",
                                    'max-limit': max_limit
                                }
                                
                                # اجرای دستور add - بررسی دقیق نتیجه
                                # مهم: librouteros یک generator برمی‌گرداند، باید iterate شود
                                try:
                                    result_gen = conn('/queue/simple/add', **queue_params)
                                    # iterate کردن generator برای اجرای واقعی دستور
                                    result = list(result_gen)
                                    # اگر به اینجا رسیدیم، دستور بدون exception اجرا شد
                                    queue_created = True
                                    
                                    # اگر نتیجه برگرداند، ID را بگیر
                                    if result and len(result) > 0:
                                        if isinstance(result[0], dict):
                                            queue_id = result[0].get('.id')
                                except Exception as add_error:
                                    # اگر exception رخ داد، خطا را بررسی کن
                                    error_str = str(add_error).lower()
                                    # برخی خطاها ممکن است قابل قبول باشند
                                    if 'duplicate' in error_str or 'already exists' in error_str:
                                        # queue از قبل وجود دارد
                                        raise add_error  # این را در بخش duplicate handle می‌کنیم
                                    else:
                                        # خطای واقعی
                                        raise HTTPException(
                                            status_code=400,
                                            detail=f"خطا در ایجاد queue: {str(add_error)}"
                                        )
                                
                                # librouteros معمولاً نتیجه را برنمی‌گرداند یا به صورت خاص برمی‌گرداند
                                # بیایید queue_id را از نتیجه بگیریم یا بعداً از لیست پیدا کنیم
                                if result:
                                    if isinstance(result, (list, tuple)) and len(result) > 0:
                                        if isinstance(result[0], dict):
                                            queue_id = result[0].get('.id')
                                    elif isinstance(result, dict):
                                        queue_id = result.get('.id')
                                
                                # بررسی فوری که queue ایجاد شد
                                # کمی تأخیر و سپس بررسی
                                import time
                                time.sleep(0.5)
                                
                                # بررسی مستقیم که queue ایجاد شد
                                try:
                                    queues_check = list(conn('/queue/simple/print', **{'?name': queue_name}))
                                    if queues_check:
                                        created_queue = queues_check[0]
                                        queue_id = created_queue.get('.id')
                                except:
                                    # اگر query با name کار نکرد، همه را بگیر
                                    try:
                                        all_queues = list(conn('/queue/simple/print'))
                                        for q in all_queues:
                                            if q.get('name') == queue_name or q.get('target') == f"{ip}/32":
                                                created_queue = q
                                                queue_id = q.get('.id')
                                                break
                                    except:
                                        pass
                                
                            except Exception as e:
                                # اگر exception رخ داد، queue ایجاد نشده
                                error_msg = str(e)
                                # بررسی اینکه آیا خطا مربوط به duplicate است
                                if 'duplicate' in error_msg.lower() or 'already exists' in error_msg.lower():
                                    # اگر queue از قبل وجود دارد، آن را پیدا کن و update کن
                                    try:
                                        if LIBROUTEROS_AVAILABLE:
                                            queues = list(conn('/queue/simple/print'))
                                        else:
                                            resource = conn.get_resource('/queue/simple')
                                            queues = resource.get()
                                        
                                        for q in queues:
                                            q_target = q.get('target', '')
                                            q_name = q.get('name', '')
                                            if (q_target == f"{ip}/32" or q_name == queue_name):
                                                # queue موجود است، update کن
                                                queue_id = q.get('.id', q.get('id'))
                                                conn('/queue/simple/set', **{'.id': queue_id, 'max-limit': max_limit})
                                                return {
                                                    "status": "success",
                                                    "message": f"محدودیت سرعت {max_limit} برای {ip} به‌روزرسانی شد",
                                                    "action": "updated",
                                                    "ip": ip,
                                                    "speed_limit": max_limit,
                                                    "queue_id": queue_id,
                                                    "queue_name": queue_name
                                                }
                                    except:
                                        pass
                                
                                raise HTTPException(
                                    status_code=400,
                                    detail=f"خطا در ایجاد queue: {error_msg}"
                                )
                        else:
                            resource = conn.get_resource('/queue/simple')
                            result = resource.add(name=queue_name, target=f"{ip}/32", max_limit=max_limit)
                            queue_created = True
                            if isinstance(result, dict):
                                queue_id = result.get('.id')
                        
                        # بررسی اینکه queue واقعاً ایجاد شد (با retry)
                        import time
                        created_queue = None
                        max_retries = 3
                        
                        for attempt in range(max_retries):
                            time.sleep(0.5)  # تأخیر بین تلاش‌ها
                            
                            try:
                                if LIBROUTEROS_AVAILABLE:
                                    queues = list(conn('/queue/simple/print'))
                                else:
                                    resource = conn.get_resource('/queue/simple')
                                    queues = resource.get()
                                
                                # جستجوی دقیق queue ایجاد شده
                                for q in queues:
                                    q_target = q.get('target', '')
                                    q_name = q.get('name', '')
                                    
                                    # بررسی دقیق target
                                    target_match = False
                                    if q_target:
                                        if q_target == f"{ip}/32" or q_target.startswith(f"{ip}/"):
                                            target_match = True
                                    
                                    # بررسی دقیق name
                                    name_match = False
                                    if q_name:
                                        ip_with_dash = ip.replace('.', '-')
                                        if q_name == queue_name or q_name == f"limit-{ip_with_dash}":
                                            name_match = True
                                    
                                    if target_match or name_match:
                                        created_queue = q
                                        break
                                
                                if created_queue:
                                    break
                            except Exception as e:
                                # اگر خطا رخ داد، در آخرین تلاش خطا را بروز بده
                                if attempt == max_retries - 1:
                                    raise HTTPException(
                                        status_code=500,
                                        detail=f"خطا در بررسی queue: {str(e)}"
                                    )
                        
                        # اگر queue پیدا شد، اطلاعات کامل برگردان
                        if created_queue:
                            return {
                                "status": "success",
                                "message": f"محدودیت سرعت {max_limit} برای {ip} اعمال شد",
                                "action": "created",
                                "ip": ip,
                                "speed_limit": max_limit,
                                "queue_id": created_queue.get('.id', created_queue.get('id', 'N/A')),
                                "queue_name": queue_name
                            }
                        else:
                            # اگر queue پیدا نشد اما ایجاد شد (بدون exception)، success برگردان
                            # این حالت ممکن است رخ دهد اگر MikroTik کمی تأخیر داشته باشد
                            if queue_created:
                                return {
                                    "status": "success",
                                    "message": f"محدودیت سرعت {max_limit} برای {ip} اعمال شد",
                                    "action": "created",
                                    "ip": ip,
                                    "speed_limit": max_limit,
                                    "queue_id": queue_id if queue_id else "N/A",
                                    "queue_name": queue_name,
                                    "note": "queue ایجاد شد. برای بررسی از endpoint /api/clients/get-speed استفاده کنید."
                                }
                            else:
                                # اگر queue ایجاد نشد، خطا برگردان
                                raise HTTPException(
                                    status_code=500,
                                    detail=f"queue ایجاد نشد. لطفاً بررسی کنید: نام queue: {queue_name}, target: {ip}/32. ممکن است IP معتبر نباشد یا دسترسی کافی نداشته باشید."
                                )
                    except HTTPException:
                        raise
                    except Exception as e:
                        raise HTTPException(
                            status_code=400,
                            detail=f"خطا در ایجاد queue: {str(e)}"
                        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


class CheckIPRequest(BaseModel):
    connection: MikroTikConnection
    ip_address: str = Field(..., description="IP address برای بررسی معتبر بودن")


class GetSpeedRequest(BaseModel):
    connection: MikroTikConnection
    ip_address: str = Field(..., description="IP address برای بررسی سرعت")


@app.post("/api/clients/check-ip", tags=["Clients"])
async def check_ip_address(request: CheckIPRequest):
    """
    بررسی معتبر بودن IP address قبل از اعمال محدودیت
    
    این endpoint بررسی می‌کند که:
    1. IP در فرمت معتبر است
    2. IP در DHCP leases یا ARP table وجود دارد (یعنی دستگاه متصل است)
    3. IP در محدوده شبکه است
    
    مثال استفاده:
    {
        "connection": {"host": "192.168.88.1", "username": "admin", "password": "admin123", "port": 8728, "use_ssl": false},
        "ip_address": "192.168.88.253"
    }
    """
    import ipaddress
    import re
    
    try:
        ip = request.ip_address.strip()
        
        # بررسی فرمت IP
        try:
            ip_obj = ipaddress.ip_address(ip)
            if ip_obj.is_loopback or ip_obj.is_multicast or ip_obj.is_link_local:
                return {
                    "status": "invalid",
                    "ip": ip,
                    "valid": False,
                    "message": f"IP {ip} معتبر نیست (loopback, multicast یا link-local)",
                    "exists_in_network": False
                }
        except ValueError:
            return {
                "status": "invalid",
                "ip": ip,
                "valid": False,
                "message": f"فرمت IP {ip} معتبر نیست",
                "exists_in_network": False
            }
        
        # بررسی وجود IP در شبکه
        with get_connection(request.connection) as conn:
            ip_exists = False
            ip_source = None
            mac_address = None
            hostname = None
            
            # بررسی در DHCP leases
            try:
                if LIBROUTEROS_AVAILABLE:
                    dhcp_leases = list(conn('/ip/dhcp-server/lease/print'))
                else:
                    resource = conn.get_resource('/ip/dhcp-server/lease')
                    dhcp_leases = resource.get()
                
                for lease in dhcp_leases:
                    lease_ip = lease.get('address', '')
                    if lease_ip == ip:
                        ip_exists = True
                        ip_source = "dhcp"
                        mac_address = lease.get('mac-address', 'N/A')
                        hostname = lease.get('host-name', 'N/A')
                        break
            except:
                pass
            
            # بررسی در ARP table
            if not ip_exists:
                try:
                    if LIBROUTEROS_AVAILABLE:
                        arp_entries = list(conn('/ip/arp/print'))
                    else:
                        resource = conn.get_resource('/ip/arp')
                        arp_entries = resource.get()
                    
                    for arp in arp_entries:
                        arp_ip = arp.get('address', '')
                        if arp_ip == ip:
                            ip_exists = True
                            ip_source = "arp"
                            mac_address = arp.get('mac-address', 'N/A')
                            break
                except:
                    pass
            
            # بررسی در Hotspot active
            if not ip_exists:
                try:
                    if LIBROUTEROS_AVAILABLE:
                        hotspot_active = list(conn('/ip/hotspot/active/print'))
                    else:
                        resource = conn.get_resource('/ip/hotspot/active')
                        hotspot_active = resource.get()
                    
                    for client in hotspot_active:
                        client_ip = client.get('address', '')
                        if client_ip == ip:
                            ip_exists = True
                            ip_source = "hotspot"
                            mac_address = client.get('mac-address', 'N/A')
                            break
                except:
                    pass
            
            if ip_exists:
                return {
                    "status": "success",
                    "ip": ip,
                    "valid": True,
                    "exists_in_network": True,
                    "ip_source": ip_source,
                    "mac_address": mac_address,
                    "hostname": hostname if hostname else "N/A",
                    "message": f"IP {ip} معتبر است و در شبکه وجود دارد"
                }
            else:
                return {
                    "status": "warning",
                    "ip": ip,
                    "valid": True,
                    "exists_in_network": False,
                    "message": f"IP {ip} معتبر است اما در شبکه یافت نشد (ممکن است دستگاه متصل نباشد یا IP static باشد)"
                }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا در بررسی IP: {str(e)}")


@app.post("/api/clients/get-speed", tags=["Clients"])
async def get_client_speed(request: GetSpeedRequest):
    """
    دریافت سرعت تنظیم شده برای یک IP خاص
    
    این endpoint برای بررسی اینکه آیا سرعت به درستی اعمال شده است استفاده می‌شود.
    
    مثال استفاده:
    {
        "connection": {"host": "192.168.88.1", "username": "admin", "password": "admin123", "port": 8728, "use_ssl": false},
        "ip_address": "192.168.88.253"
    }
    """
    try:
        with get_connection(request.connection) as conn:
            ip = request.ip_address
            
            # دریافت همه queue ها
            try:
                if LIBROUTEROS_AVAILABLE:
                    queues = list(conn('/queue/simple/print'))
                else:
                    resource = conn.get_resource('/queue/simple')
                    queues = resource.get()
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"خطا در دریافت queue ها: {str(e)}")
            
            # جستجوی queue برای IP موردنظر (با دقت بیشتر - فقط IP دقیق)
            found_queue = None
            ip_with_dash = ip.replace('.', '-')
            expected_queue_name = f"limit-{ip_with_dash}"
            
            for queue in queues:
                target = queue.get('target', '')
                name = queue.get('name', '')
                
                # بررسی دقیق target - باید دقیقاً IP/32 باشد
                target_match = False
                if target:
                    # بررسی دقیق: target باید دقیقاً IP/32 باشد
                    if target == f"{ip}/32":
                        target_match = True
                    # یا target باید با IP شروع شود و / داشته باشد (مثل 192.168.88.253/32)
                    elif target.startswith(f"{ip}/") and len(target) > len(ip) + 1:
                        # بررسی که بعد از / عدد باشد (subnet mask)
                        parts = target.split('/')
                        if len(parts) == 2 and parts[0] == ip:
                            target_match = True
                
                # بررسی نام queue - باید دقیقاً شامل IP باشد
                name_match = False
                if name:
                    # بررسی اینکه نام queue دقیقاً limit-IP باشد
                    if name == expected_queue_name:
                        name_match = True
                    # یا نام queue دقیقاً limit-IP (با نقطه) باشد
                    elif name == f"limit-{ip}":
                        name_match = True
                
                # فقط اگر target یا name دقیقاً match شد
                if target_match or name_match:
                    found_queue = queue
                    break
            
            if found_queue:
                max_limit = found_queue.get('max-limit', 'N/A')
                # تبدیل فرمت MikroTik به مگابیت برای نمایش بهتر
                download_mbps = None
                upload_mbps = None
                
                if max_limit and max_limit != 'N/A':
                    # پارس کردن فرمت MikroTik (مثال: "1M/1M" یا "512k/256k")
                    if '/' in max_limit:
                        parts = max_limit.split('/')
                        download_str = parts[0].strip()
                        upload_str = parts[1].strip() if len(parts) > 1 else download_str
                    else:
                        download_str = max_limit.strip()
                        upload_str = download_str
                    
                    # تبدیل به مگابیت
                    def parse_speed(speed_str: str) -> float:
                        """تبدیل فرمت MikroTik به مگابیت"""
                        speed_str = speed_str.strip().upper()
                        if speed_str.endswith('M'):
                            return float(speed_str[:-1])
                        elif speed_str.endswith('K'):
                            return float(speed_str[:-1]) / 1024
                        elif speed_str.endswith('G'):
                            return float(speed_str[:-1]) * 1024
                        else:
                            # اگر واحد مشخص نشده، فرض می‌کنیم بیت است
                            return float(speed_str) / 1000000
                    
                    try:
                        download_mbps = parse_speed(download_str)
                        upload_mbps = parse_speed(upload_str)
                    except:
                        pass
                
                return {
                    "status": "success",
                    "ip": ip,
                    "queue_found": True,
                    "queue_name": found_queue.get('name', 'N/A'),
                    "target": found_queue.get('target', 'N/A'),
                    "max_limit": max_limit,
                    "download_mbps": download_mbps,
                    "upload_mbps": upload_mbps,
                    "queue_id": found_queue.get('.id', found_queue.get('id', 'N/A')),
                    "disabled": found_queue.get('disabled', False),
                    "packets": found_queue.get('packets', 'N/A'),
                    "bytes": found_queue.get('bytes', 'N/A'),
                    "rate": found_queue.get('rate', 'N/A'),
                    "message": f"سرعت برای {ip}: {max_limit}"
                }
            else:
                return {
                    "status": "success",
                    "ip": ip,
                    "queue_found": False,
                    "message": f"هیچ محدودیت سرعتی برای {ip} یافت نشد (سرعت نامحدود است)"
                }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/clients/ban", tags=["Clients"])
async def ban_client(request: BanRequest):
    """
    Ban کردن کاربر بر اساس IP address
    
    - ip_address: اجباری - IP address کاربر
    - mac_address: اختیاری - MAC address (اگر نیاز باشد)
    - duration_minutes: مدت زمان ban به دقیقه (اختیاری)
    - permanent: اگر True باشد، ban همیشگی است (duration_minutes نادیده گرفته می‌شود)
    
    مثال استفاده:
    {
        "connection": {...},
        "ip_address": "192.168.88.100",
        "duration_minutes": 60,  // ban به مدت 60 دقیقه
        "permanent": false
    }
    
    یا برای ban همیشگی:
    {
        "connection": {...},
        "ip_address": "192.168.88.100",
        "permanent": true
    }
    """
    try:
        with get_connection(request.connection) as conn:
            ip = request.ip_address.strip()
            
            # بررسی فرمت IP
            import ipaddress
            try:
                ipaddress.ip_address(ip)
            except ValueError:
                raise HTTPException(status_code=400, detail=f"فرمت IP {ip} معتبر نیست")
            
            comment = request.reason or "Banned via API"
            
            # پیدا کردن MAC address از IP (برای مسدود کردن اتصال وای‌فای)
            mac_address_from_ip = None
            if not request.mac_address:
                try:
                    # جستجو در DHCP leases
                    if LIBROUTEROS_AVAILABLE:
                        dhcp_leases = list(conn('/ip/dhcp-server/lease/print'))
                    else:
                        resource = conn.get_resource('/ip/dhcp-server/lease')
                        dhcp_leases = resource.get()
                    
                    for lease in dhcp_leases:
                        if lease.get('address') == ip:
                            mac_address_from_ip = lease.get('mac-address')
                            break
                    
                    # اگر در DHCP پیدا نشد، در ARP table جستجو کن
                    if not mac_address_from_ip:
                        if LIBROUTEROS_AVAILABLE:
                            arp_entries = list(conn('/ip/arp/print'))
                        else:
                            resource = conn.get_resource('/ip/arp')
                            arp_entries = resource.get()
                        
                        for arp in arp_entries:
                            if arp.get('address') == ip:
                                mac_address_from_ip = arp.get('mac-address')
                                break
                    
                    # اگر در DHCP و ARP پیدا نشد، در Wireless Registration Table جستجو کن
                    if not mac_address_from_ip:
                        try:
                            if LIBROUTEROS_AVAILABLE:
                                wireless_clients = list(conn('/interface/wireless/registration-table/print'))
                            else:
                                resource = conn.get_resource('/interface/wireless/registration-table')
                                wireless_clients = resource.get()
                            
                            # جستجو در wireless clients برای پیدا کردن IP
                            # در wireless registration table معمولاً IP مستقیم نیست،
                            # اما می‌توانیم از ARP table استفاده کنیم که MAC را به IP map می‌کند
                            # یا از DHCP leases استفاده کنیم
                            # اما اگر IP را داریم، باید از ARP یا DHCP استفاده کنیم
                            # پس این بخش را برای حالتی که IP را داریم ولی MAC نداریم نگه می‌داریم
                        except:
                            pass
                except:
                    pass
            
            # استفاده از MAC address (از request یا از IP)
            mac_to_use = request.mac_address or mac_address_from_ip
            
            # بررسی اینکه آیا قبلاً ban شده
            try:
                if LIBROUTEROS_AVAILABLE:
                    filters = list(conn('/ip/firewall/filter/print'))
                else:
                    resource = conn.get_resource('/ip/firewall/filter')
                    filters = resource.get()
                
                for f in filters:
                    # بررسی در هر دو chain (input و forward)
                    if ((f.get('chain') == 'input' or f.get('chain') == 'forward') and 
                        f.get('src-address') == ip and 
                        f.get('action') == 'drop'):
                        return {
                            "status": "info",
                            "message": f"IP {ip} قبلاً ban شده است",
                            "ip": ip,
                            "already_banned": True
                        }
            except:
                pass
            
            # محاسبه duration (تبدیل دقیقه به ثانیه)
            duration_seconds = None
            if not request.permanent:
                if request.duration_minutes is not None:
                    if request.duration_minutes <= 0:
                        raise HTTPException(status_code=400, detail="duration_minutes باید بیشتر از 0 باشد")
                    duration_seconds = request.duration_minutes * 60
            # اگر permanent=True باشد، duration_seconds = None (ban دائمی)
            
            # جمع‌آوری Device Fingerprint برای شناسایی دستگاه حتی با MAC/IP تغییر یافته
            device_fingerprint = request.device_fingerprint or {}
            hostname = device_fingerprint.get('hostname', '')
            device_type = device_fingerprint.get('device_type', '')
            device_brand = device_fingerprint.get('device_brand', '')
            
            # اگر fingerprint از request نیامده، از DHCP/ARP بگیر
            if not hostname:
                try:
                    # جستجو در DHCP leases برای hostname
                    if LIBROUTEROS_AVAILABLE:
                        dhcp_leases = list(conn('/ip/dhcp-server/lease/print'))
                    else:
                        resource = conn.get_resource('/ip/dhcp-server/lease')
                        dhcp_leases = resource.get()
                    
                    for lease in dhcp_leases:
                        if lease.get('address') == ip:
                            hostname = lease.get('host-name', '')
                            break
                except:
                    pass
            
            # ساخت Device Fingerprint String
            fingerprint_parts = []
            if hostname:
                fingerprint_parts.append(f"Hostname:{hostname}")
            if device_type:
                fingerprint_parts.append(f"Type:{device_type}")
            if device_brand:
                fingerprint_parts.append(f"Brand:{device_brand}")
            if mac_to_use:
                oui = mac_to_use[:8] if len(mac_to_use) >= 8 else mac_to_use  # OUI (3 octet)
                fingerprint_parts.append(f"OUI:{oui}")
                fingerprint_parts.append(f"MAC:{mac_to_use}")
            
            fingerprint_str = "|".join(fingerprint_parts)
            
            # استفاده از Raw Rules یا Filter Rules (بر اساس use_raw_rules)
            use_raw = request.use_raw_rules if hasattr(request, 'use_raw_rules') else True
            
            rule_id_input = None
            rule_id_forward = None
            rule_id_forward_mac = None
            rule_id_raw_prerouting = None
            rule_id_raw_output = None
            input_created = False
            forward_created = False
            forward_mac_created = False
            raw_prerouting_created = False
            raw_output_created = False
            
            if use_raw:
                # استفاده از Raw Rules (پیشنهادی برای کارایی بهتر)
                # Raw rules قبل از connection tracking اجرا می‌شوند
                
                # Rule 1: Raw Prerouting (برای ترافیک ورودی)
                raw_prerouting_params = {
                    'chain': 'prerouting',
                    'src-address': ip,
                    'action': 'drop',
                    'comment': f"Banned: {ip}|{fingerprint_str}|{comment}"
                }
                
                if mac_to_use:
                    raw_prerouting_params['src-mac-address'] = mac_to_use
                
                try:
                    if LIBROUTEROS_AVAILABLE:
                        result_gen = conn('/ip/firewall/raw/add', **raw_prerouting_params)
                        result = list(result_gen)
                        raw_prerouting_created = True
                        if result and len(result) > 0:
                            if isinstance(result[0], dict):
                                rule_id_raw_prerouting = result[0].get('.id')
                    else:
                        resource = conn.get_resource('/ip/firewall/raw')
                        result = resource.add(**raw_prerouting_params)
                        raw_prerouting_created = True
                        if isinstance(result, dict):
                            rule_id_raw_prerouting = result.get('.id')
                except Exception as e:
                    pass
                
                # Rule 2: Raw Output (برای ترافیک خروجی)
                raw_output_params = {
                    'chain': 'output',
                    'src-address': ip,
                    'action': 'drop',
                    'comment': f"Banned: {ip}|{fingerprint_str}|{comment}"
                }
                
                if mac_to_use:
                    raw_output_params['src-mac-address'] = mac_to_use
                
                try:
                    if LIBROUTEROS_AVAILABLE:
                        result_gen = conn('/ip/firewall/raw/add', **raw_output_params)
                        result = list(result_gen)
                        raw_output_created = True
                        if result and len(result) > 0:
                            if isinstance(result[0], dict):
                                rule_id_raw_output = result[0].get('.id')
                    else:
                        resource = conn.get_resource('/ip/firewall/raw')
                        result = resource.add(**raw_output_params)
                        raw_output_created = True
                        if isinstance(result, dict):
                            rule_id_raw_output = result.get('.id')
                except Exception as e:
                    pass
                
                # Rule 3: Raw فقط بر اساس MAC (برای اطمینان بیشتر)
                if mac_to_use:
                    raw_mac_params = {
                        'chain': 'prerouting',
                        'src-mac-address': mac_to_use,
                        'action': 'drop',
                        'comment': f"Banned: MAC Only|{fingerprint_str}|{comment}"
                    }
                    
                    try:
                        if LIBROUTEROS_AVAILABLE:
                            result_gen = conn('/ip/firewall/raw/add', **raw_mac_params)
                            list(result_gen)
                        else:
                            resource = conn.get_resource('/ip/firewall/raw')
                            resource.add(**raw_mac_params)
                    except:
                        pass
            else:
                # استفاده از Filter Rules (روش قدیمی - برای سازگاری)
                # Rule 1: مسدود کردن ترافیک ورودی به روتر (input) - بر اساس IP
                rule_params_input = {
                    'chain': 'input',
                    'src-address': ip,
                    'action': 'drop',
                    'comment': f"Banned: {ip}|{fingerprint_str}|{comment}"
                }
                
                # Rule 2: مسدود کردن ترافیک forward (خروجی به اینترنت) - بر اساس IP
                rule_params_forward = {
                    'chain': 'forward',
                    'src-address': ip,
                    'action': 'drop',
                    'comment': f"Banned: {ip}|{fingerprint_str}|{comment}"
                }
                
                # Rule 3: مسدود کردن ترافیک forward بر اساس MAC
                rule_params_forward_mac = None
                if mac_to_use:
                    rule_params_input['src-mac-address'] = mac_to_use
                    rule_params_forward['src-mac-address'] = mac_to_use
                    rule_params_forward_mac = {
                        'chain': 'forward',
                        'src-mac-address': mac_to_use,
                        'action': 'drop',
                        'comment': f"Banned: MAC Only|{fingerprint_str}|{comment}"
                    }
                
                # اجرای دستور add برای input chain
                try:
                    if LIBROUTEROS_AVAILABLE:
                        result_gen = conn('/ip/firewall/filter/add', **rule_params_input)
                        result = list(result_gen)
                        input_created = True
                        if result and len(result) > 0:
                            if isinstance(result[0], dict):
                                rule_id_input = result[0].get('.id')
                    else:
                        resource = conn.get_resource('/ip/firewall/filter')
                        result = resource.add(**rule_params_input)
                        input_created = True
                        if isinstance(result, dict):
                            rule_id_input = result.get('.id')
                except Exception as e:
                    pass
                
                # اجرای دستور add برای forward chain
                try:
                    if LIBROUTEROS_AVAILABLE:
                        result_gen = conn('/ip/firewall/filter/add', **rule_params_forward)
                        result = list(result_gen)
                        forward_created = True
                        if result and len(result) > 0:
                            if isinstance(result[0], dict):
                                rule_id_forward = result[0].get('.id')
                    else:
                        resource = conn.get_resource('/ip/firewall/filter')
                        result = resource.add(**rule_params_forward)
                        forward_created = True
                        if isinstance(result, dict):
                            rule_id_forward = result.get('.id')
                except Exception as e:
                    pass
                
                # اجرای دستور add برای forward chain (فقط MAC)
                if rule_params_forward_mac:
                    try:
                        if LIBROUTEROS_AVAILABLE:
                            result_gen = conn('/ip/firewall/filter/add', **rule_params_forward_mac)
                            result = list(result_gen)
                            forward_mac_created = True
                            if result and len(result) > 0:
                                if isinstance(result[0], dict):
                                    rule_id_forward_mac = result[0].get('.id')
                        else:
                            resource = conn.get_resource('/ip/firewall/filter')
                            result = resource.add(**rule_params_forward_mac)
                            forward_mac_created = True
                            if isinstance(result, dict):
                                rule_id_forward_mac = result.get('.id')
                    except Exception as e:
                        pass
            
            # استفاده از rule_id برای scheduler
            rule_id = rule_id_raw_prerouting or rule_id_raw_output or rule_id_forward or rule_id_forward_mac or rule_id_input
            
            # اگر ban موقت است، scheduler برای حذف خودکار rule ایجاد کن
            scheduler_id = None
            unban_time_str = None
            # اگر rule_id نداریم، از IP برای پیدا کردن rule استفاده می‌کنیم
            if duration_seconds is not None:
                import datetime
                # محاسبه زمان حذف rule
                now = datetime.datetime.now()
                unban_time = now + datetime.timedelta(seconds=duration_seconds)
                unban_time_str = unban_time.strftime("%Y-%m-%d %H:%M:%S")
                
                # ایجاد scheduler برای حذف rule
                scheduler_name = f"unban-{ip.replace('.', '-')}"
                scheduler_comment = f"Auto-unban for {ip} after {request.duration_minutes} minutes"
                
                # فرمت زمان برای scheduler: HH:MM:SS
                time_str = unban_time.strftime("%H:%M:%S")
                # فرمت تاریخ برای scheduler: MMM/DD/YYYY (مثلاً jan/15/2024)
                month_names = {
                    1: 'jan', 2: 'feb', 3: 'mar', 4: 'apr', 5: 'may', 6: 'jun',
                    7: 'jul', 8: 'aug', 9: 'sep', 10: 'oct', 11: 'nov', 12: 'dec'
                }
                month_abbr = month_names[unban_time.month]
                date_str = f"{month_abbr}/{unban_time.day}/{unban_time.year}"
                
                # ایجاد scheduler - اگر rule_id داریم از آن استفاده می‌کنیم، وگرنه از IP
                if rule_id:
                    on_event = f'/ip/firewall/filter/remove .id={rule_id}'
                else:
                    # اگر rule_id نداریم، از IP برای پیدا کردن و حذف rule استفاده می‌کنیم
                    on_event = f'/ip/firewall/filter/remove [find src-address={ip} action=drop]'
                
                scheduler_params = {
                    'name': scheduler_name,
                    'start-time': time_str,
                    'start-date': date_str,
                    'on-event': on_event,
                    'comment': scheduler_comment
                }
                
                try:
                    if LIBROUTEROS_AVAILABLE:
                        scheduler_gen = conn('/system/scheduler/add', **scheduler_params)
                        scheduler_result = list(scheduler_gen)  # iterate کردن generator
                        if scheduler_result and len(scheduler_result) > 0:
                            if isinstance(scheduler_result[0], dict):
                                scheduler_id = scheduler_result[0].get('.id')
                    else:
                        resource = conn.get_resource('/system/scheduler')
                        scheduler_result = resource.add(**scheduler_params)
                        if isinstance(scheduler_result, dict):
                            scheduler_id = scheduler_result.get('.id')
                except Exception as scheduler_error:
                    # اگر scheduler ایجاد نشد، فقط warning بده اما rule را نگه دار
                    # rule ایجاد شده است، فقط scheduler ایجاد نشد
                    # در این حالت، کاربر باید دستی unban کند
                    print(f"Error creating scheduler: {scheduler_error}")
                    print(f"Scheduler params: {scheduler_params}")
                    pass
            
            # تعریف متغیرها در ابتدا (قبل از استفاده)
            dhcp_blocked = False
            wireless_blocked = False
            wireless_error = None
            registration_blocked = False
            
            # پیام مناسب و خلاصه وضعیت
            if request.permanent:
                duration_msg = "همیشگی"
            elif duration_seconds:
                duration_msg = f"{request.duration_minutes} دقیقه"
            else:
                duration_msg = "همیشگی (بدون مدت زمان مشخص)"
            
            # محاسبه زمان unban برای نمایش
            unban_time_display = None
            if duration_seconds and not request.permanent:
                import datetime
                now = datetime.datetime.now()
                unban_datetime = now + datetime.timedelta(seconds=duration_seconds)
                unban_time_display = unban_datetime.strftime("%Y-%m-%d %H:%M:%S")
            
            # خلاصه وضعیت ban (بعداً با مقادیر واقعی به‌روزرسانی می‌شود)
            ban_methods = []
            if input_created:
                ban_methods.append("Firewall Input Chain")
            if forward_created:
                ban_methods.append("Firewall Forward Chain")
            if forward_mac_created:
                ban_methods.append("Firewall Forward MAC Chain (مستقل از IP)")
            # dhcp_blocked و wireless_blocked بعداً به‌روزرسانی می‌شوند
            
            ban_summary = "، ".join(ban_methods) if ban_methods else "فقط Firewall Rules"
            
            # پیام موفقیت واضح‌تر
            success_message = f"IP {ip} با موفقیت ban شد ({duration_msg})"
            if mac_to_use:
                success_message += f" - MAC: {mac_to_use}"
            if ban_methods:
                success_message += f" - روش‌های اعمال شده: {ban_summary}"
            
            # مسدود کردن اتصال وای‌فای با استفاده از Wireless Access List
            # (wireless_blocked و wireless_error قبلاً تعریف شده‌اند)
            if mac_to_use:
                try:
                    # پیدا کردن wireless interfaces
                    if LIBROUTEROS_AVAILABLE:
                        wireless_interfaces = list(conn('/interface/wireless/print'))
                    else:
                        resource = conn.get_resource('/interface/wireless')
                        wireless_interfaces = resource.get()
                    
                    if not wireless_interfaces or len(wireless_interfaces) == 0:
                        wireless_error = "هیچ wireless interface یافت نشد"
                    else:
                        # برای هر wireless interface، MAC را در access list block کن
                        for wlan in wireless_interfaces:
                            wlan_name = wlan.get('name', '')
                            if wlan_name:
                                try:
                                    # بررسی اینکه آیا MAC قبلاً در access list block شده
                                    if LIBROUTEROS_AVAILABLE:
                                        access_list = list(conn('/interface/wireless/access-list/print'))
                                    else:
                                        resource = conn.get_resource('/interface/wireless/access-list')
                                        access_list = resource.get()
                                    
                                    # بررسی وجود MAC در access list
                                    mac_exists = False
                                    for acl in access_list:
                                        acl_mac = acl.get('mac-address', '')
                                        acl_interface = acl.get('interface', '')
                                        # بررسی MAC (با یا بدون interface)
                                        if acl_mac == mac_to_use:
                                            mac_exists = True
                                            # اگر interface مشخص نشده یا interface مطابقت دارد
                                            if not acl_interface or acl_interface == wlan_name:
                                                # اگر قبلاً block نشده، آن را block کن
                                                if acl.get('action') != 'reject' and acl.get('action') != 'deny':
                                                    try:
                                                        acl_id = acl.get('.id', acl.get('id'))
                                                        if LIBROUTEROS_AVAILABLE:
                                                            acl_gen = conn('/interface/wireless/access-list/set', **{'.id': acl_id, 'action': 'reject'})
                                                            list(acl_gen)
                                                        else:
                                                            resource = conn.get_resource('/interface/wireless/access-list')
                                                            resource.set(id=acl_id, action='reject')
                                                        wireless_blocked = True
                                                    except Exception as set_error:
                                                        wireless_error = f"خطا در set access list: {str(set_error)}"
                                                else:
                                                    wireless_blocked = True
                                                break
                                    
                                    # اگر MAC در access list نیست، اضافه کن
                                    if not mac_exists:
                                        try:
                                            # پارامترهای صحیح برای wireless access list در MikroTik
                                            # فقط mac-address و action نیاز است (بدون interface)
                                            # action می‌تواند 'allow', 'deny', 'reject' باشد
                                            # ابتدا با 'deny' امتحان می‌کنیم
                                            acl_params_deny = {
                                                'mac-address': mac_to_use,
                                                'action': 'deny'
                                            }
                                            try:
                                                if LIBROUTEROS_AVAILABLE:
                                                    acl_gen = conn('/interface/wireless/access-list/add', **acl_params_deny)
                                                    list(acl_gen)  # iterate کردن generator
                                                else:
                                                    resource = conn.get_resource('/interface/wireless/access-list')
                                                    resource.add(**acl_params_deny)
                                                wireless_blocked = True
                                            except Exception as deny_error:
                                                # اگر deny کار نکرد، reject را امتحان کن
                                                try:
                                                    acl_params_reject = {
                                                        'mac-address': mac_to_use,
                                                        'action': 'reject'
                                                    }
                                                    if LIBROUTEROS_AVAILABLE:
                                                        acl_gen = conn('/interface/wireless/access-list/add', **acl_params_reject)
                                                        list(acl_gen)
                                                    else:
                                                        resource = conn.get_resource('/interface/wireless/access-list')
                                                        resource.add(**acl_params_reject)
                                                    wireless_blocked = True
                                                except Exception as reject_error:
                                                    wireless_error = f"خطا در اضافه کردن access list: deny={str(deny_error)}, reject={str(reject_error)}"
                                        except Exception as acl_error:
                                            wireless_error = f"خطا در اضافه کردن access list: {str(acl_error)}"
                                except Exception as acl_print_error:
                                    wireless_error = f"خطا در خواندن access list: {str(acl_print_error)}"
                except Exception as wlan_error:
                    wireless_error = f"خطا در پیدا کردن wireless interface: {str(wlan_error)}"
            
            # روش 3: Block از DHCP Lease (Set Block Access)
            dhcp_blocked = False
            if mac_to_use:
                try:
                    # پیدا کردن DHCP lease بر اساس MAC
                    if LIBROUTEROS_AVAILABLE:
                        dhcp_leases = list(conn('/ip/dhcp-server/lease/print'))
                    else:
                        resource = conn.get_resource('/ip/dhcp-server/lease')
                        dhcp_leases = resource.get()
                    
                    for lease in dhcp_leases:
                        lease_mac = lease.get('mac-address', '')
                        if lease_mac and lease_mac.upper() == mac_to_use.upper():
                            # Block کردن DHCP lease
                            lease_id = lease.get('.id', lease.get('id'))
                            try:
                                if LIBROUTEROS_AVAILABLE:
                                    # استفاده از set برای block کردن
                                    set_gen = conn('/ip/dhcp-server/lease/set', **{'.id': lease_id, 'block-access': 'yes'})
                                    list(set_gen)
                                else:
                                    resource = conn.get_resource('/ip/dhcp-server/lease')
                                    resource.set(id=lease_id, block_access='yes')
                                dhcp_blocked = True
                            except Exception as dhcp_error:
                                pass
                            break
                except:
                    pass
            
            # قطع اتصال فعلی وای‌فای (disconnect کردن client) - روش 1
            # و اضافه کردن به Access List از Registration
            registration_blocked = False
            if mac_to_use:
                try:
                    if LIBROUTEROS_AVAILABLE:
                        wireless_clients = list(conn('/interface/wireless/registration-table/print'))
                    else:
                        resource = conn.get_resource('/interface/wireless/registration-table')
                        wireless_clients = resource.get()
                    
                    for client in wireless_clients:
                        client_mac = client.get('mac-address', '')
                        if client_mac and client_mac.upper() == mac_to_use.upper():
                            # روش 1: Add to Access List از Registration
                            # این کار را با اضافه کردن به access list انجام می‌دهیم
                            # و سپس disconnect می‌کنیم
                            try:
                                # ابتدا به access list اضافه کن (اگر قبلاً اضافه نشده)
                                if not wireless_blocked:
                                    # اضافه کردن به access list با action=deny (به جای reject)
                                    # در MikroTik، action باید 'deny' باشد نه 'reject'
                                    acl_params = {
                                        'mac-address': mac_to_use,
                                        'action': 'deny'
                                    }
                                    try:
                                        if LIBROUTEROS_AVAILABLE:
                                            acl_gen = conn('/interface/wireless/access-list/add', **acl_params)
                                            list(acl_gen)
                                        else:
                                            resource = conn.get_resource('/interface/wireless/access-list')
                                            resource.add(**acl_params)
                                        registration_blocked = True
                                        wireless_blocked = True
                                    except Exception as reg_error:
                                        # اگر deny کار نکرد، reject را امتحان کن
                                        try:
                                            acl_params['action'] = 'reject'
                                            if LIBROUTEROS_AVAILABLE:
                                                acl_gen = conn('/interface/wireless/access-list/add', **acl_params)
                                                list(acl_gen)
                                            else:
                                                resource = conn.get_resource('/interface/wireless/access-list')
                                                resource.add(**acl_params)
                                            registration_blocked = True
                                            wireless_blocked = True
                                        except:
                                            pass
                                
                                # سپس disconnect کن
                                client_id = client.get('.id', client.get('id'))
                                try:
                                    if LIBROUTEROS_AVAILABLE:
                                        remove_gen = conn('/interface/wireless/registration-table/remove', **{'.id': client_id})
                                        list(remove_gen)
                                    else:
                                        resource = conn.get_resource('/interface/wireless/registration-table')
                                        resource.remove(id=client_id)
                                except:
                                    pass
                            except:
                                pass
                            break
                except:
                    pass
            
            # محاسبه زمان unban برای نمایش واضح‌تر
            unban_time_display = None
            if duration_seconds and not request.permanent:
                import datetime
                now = datetime.datetime.now()
                unban_datetime = now + datetime.timedelta(seconds=duration_seconds)
                unban_time_display = unban_datetime.strftime("%Y-%m-%d %H:%M:%S")
            
            # خلاصه روش‌های ban اعمال شده
            ban_methods = []
            if use_raw:
                if raw_prerouting_created:
                    ban_methods.append("Raw Prerouting Chain")
                if raw_output_created:
                    ban_methods.append("Raw Output Chain")
            else:
                if input_created:
                    ban_methods.append("Firewall Input Chain")
                if forward_created:
                    ban_methods.append("Firewall Forward Chain")
                if forward_mac_created:
                    ban_methods.append("Firewall Forward MAC Chain")
            if dhcp_blocked:
                ban_methods.append("DHCP Block Access")
            if wireless_blocked or registration_blocked:
                ban_methods.append("Wireless Access List")
            
            ban_summary = "، ".join(ban_methods) if ban_methods else ("Raw Rules" if use_raw else "Firewall Rules")
            
            # پیام موفقیت واضح‌تر
            success_message = f"✅ IP {ip} با موفقیت ban شد ({duration_msg})"
            if mac_to_use:
                success_message += f" - MAC: {mac_to_use}"
            if ban_methods:
                success_message += f"\n📋 روش‌های اعمال شده: {ban_summary}"
            if unban_time_display:
                success_message += f"\n⏰ زمان unban خودکار: {unban_time_display}"
            
            return {
                "status": "success",
                "message": success_message,
                "ip": ip,
                "mac_address": mac_to_use if mac_to_use else None,
                "mac_found_from_ip": mac_address_from_ip is not None,
                "duration": {
                    "minutes": request.duration_minutes if not request.permanent else None,
                    "seconds": duration_seconds,
                    "permanent": request.permanent,
                    "unban_time": unban_time_display if unban_time_display else None
                },
                "scheduler": {
                    "created": scheduler_id is not None,
                    "id": scheduler_id if scheduler_id else None,
                    "auto_unban": scheduler_id is not None and duration_seconds is not None
                },
                "ban_methods": {
                    "summary": ban_summary,
                    "methods": ban_methods,
                    "use_raw_rules": use_raw,
                    "raw": {
                        "prerouting_chain": raw_prerouting_created,
                        "output_chain": raw_output_created,
                        "prerouting_rule_id": rule_id_raw_prerouting,
                        "output_rule_id": rule_id_raw_output
                    } if use_raw else None,
                    "firewall": {
                        "input_chain": input_created,
                        "forward_chain": forward_created,
                        "forward_mac_chain": forward_mac_created,
                        "input_rule_id": rule_id_input,
                        "forward_rule_id": rule_id_forward,
                        "forward_mac_rule_id": rule_id_forward_mac
                    } if not use_raw else None,
                    "dhcp_blocked": dhcp_blocked,
                    "wireless_blocked": wireless_blocked or registration_blocked,
                    "wireless_error": wireless_error if wireless_error else None,
                    "registration_blocked": registration_blocked
                },
                "device_fingerprint": {
                    "hostname": hostname,
                    "device_type": device_type,
                    "device_brand": device_brand,
                    "fingerprint_string": fingerprint_str,
                    "note": "این fingerprint برای شناسایی دستگاه حتی با MAC/IP تغییر یافته استفاده می‌شود"
                },
                "reason": comment,
                "note": f"برای ban موقت، rule بعد از {request.duration_minutes} دقیقه ({unban_time_display}) به صورت خودکار حذف می‌شود" if (duration_seconds and scheduler_id) else (f"⚠️ برای ban موقت، باید در زمان {unban_time_display} دستی unban کنید" if unban_time_display else None)
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/clients/banned", tags=["Clients"])
async def get_banned_clients(request: MikroTikConnection):
    """
    دریافت لیست کاربران ban شده
    شامل IP, MAC, زمان ban, مدت ban, و روش‌های ban
    """
    try:
        with get_connection(request) as conn:
            banned_clients = []
            
            # پیدا کردن firewall rules با action=drop
            try:
                if LIBROUTEROS_AVAILABLE:
                    filters = list(conn('/ip/firewall/filter/print'))
                else:
                    resource = conn.get_resource('/ip/firewall/filter')
                    filters = resource.get()
                
                # فیلتر کردن rules با action=drop و chain=input یا forward
                # همه rules با action=drop در chain=input یا forward را به عنوان ban در نظر می‌گیریم
                ban_rules = []
                for f in filters:
                    if (f.get('action') == 'drop' and 
                        (f.get('chain') == 'input' or f.get('chain') == 'forward')):
                        # همه drop rules را اضافه کن (بدون فیلتر comment)
                        ban_rules.append(f)
                
                # گروه‌بندی rules بر اساس IP
                ip_to_rules = {}
                for rule in ban_rules:
                    ip = rule.get('src-address', '')
                    mac = rule.get('src-mac-address', '')
                    chain = rule.get('chain', '')
                    rule_id = rule.get('.id', rule.get('id'))
                    comment = rule.get('comment', '')
                    
                    if ip:
                        if ip not in ip_to_rules:
                            ip_to_rules[ip] = {
                                'ip_address': ip,
                                'mac_address': mac if mac else None,
                                'chains': [],
                                'rule_ids': [],
                                'comment': comment,
                                'permanent': True,  # پیش‌فرض همیشگی است
                                'unban_time': None,
                                'scheduler_id': None
                            }
                        
                        ip_to_rules[ip]['chains'].append(chain)
                        if rule_id:
                            ip_to_rules[ip]['rule_ids'].append(rule_id)
                        if mac and not ip_to_rules[ip]['mac_address']:
                            ip_to_rules[ip]['mac_address'] = mac
                
                # بررسی scheduler برای ban موقت
                try:
                    if LIBROUTEROS_AVAILABLE:
                        schedulers = list(conn('/system/scheduler/print'))
                    else:
                        resource = conn.get_resource('/system/scheduler')
                        schedulers = resource.get()
                    
                    for sched in schedulers:
                        sched_name = sched.get('name', '')
                        if 'unban' in sched_name.lower():
                            # استخراج IP از نام scheduler (مثلاً unban-192-168-88-251)
                            ip_from_name = sched_name.replace('unban-', '').replace('-', '.')
                            try:
                                # بررسی اینکه آیا IP معتبر است
                                import ipaddress
                                ipaddress.ip_address(ip_from_name)
                                
                                if ip_from_name in ip_to_rules:
                                    ip_to_rules[ip_from_name]['permanent'] = False
                                    ip_to_rules[ip_from_name]['scheduler_id'] = sched.get('.id', sched.get('id'))
                                    # استخراج زمان unban از scheduler
                                    start_time = sched.get('start-time', '')
                                    start_date = sched.get('start-date', '')
                                    if start_time and start_date:
                                        # تبدیل فرمت MikroTik به فرمت استاندارد
                                        # start-date: jan/15/2024, start-time: 12:00:00
                                        try:
                                            month_map = {
                                                'jan': '01', 'feb': '02', 'mar': '03', 'apr': '04',
                                                'may': '05', 'jun': '06', 'jul': '07', 'aug': '08',
                                                'sep': '09', 'oct': '10', 'nov': '11', 'dec': '12'
                                            }
                                            date_parts = start_date.split('/')
                                            if len(date_parts) == 3:
                                                month_abbr = date_parts[0].lower()
                                                day = date_parts[1]
                                                year = date_parts[2]
                                                month = month_map.get(month_abbr, '01')
                                                ip_to_rules[ip_from_name]['unban_time'] = f"{year}-{month}-{day} {start_time}"
                                        except:
                                            pass
                            except:
                                pass
                except:
                    pass
                
                # تبدیل به لیست
                banned_clients = list(ip_to_rules.values())
                
                # افزودن اطلاعات کامل دستگاه (مشابه /api/clients/connected)
                for client in banned_clients:
                    ip = client['ip_address']
                    mac = client['mac_address']
                    
                    # پیدا کردن MAC از DHCP یا ARP اگر موجود نباشد
                    if not mac:
                        try:
                            # جستجو در DHCP leases
                            if LIBROUTEROS_AVAILABLE:
                                dhcp_leases = list(conn('/ip/dhcp-server/lease/print'))
                            else:
                                resource = conn.get_resource('/ip/dhcp-server/lease')
                                dhcp_leases = resource.get()
                            
                            for lease in dhcp_leases:
                                if lease.get('address') == ip:
                                    mac = lease.get('mac-address')
                                    client['mac_address'] = mac
                                    break
                            
                            # اگر در DHCP پیدا نشد، در ARP table جستجو کن
                            if not mac:
                                if LIBROUTEROS_AVAILABLE:
                                    arp_entries = list(conn('/ip/arp/print'))
                                else:
                                    resource = conn.get_resource('/ip/arp')
                                    arp_entries = resource.get()
                                
                                for arp in arp_entries:
                                    if arp.get('address') == ip:
                                        mac = arp.get('mac-address')
                                        client['mac_address'] = mac
                                        break
                        except:
                            pass
                    
                    # آماده‌سازی داده برای enrich_client_with_device_info
                    client_data = {
                        'ip_address': ip,
                        'mac_address': mac if mac else 'N/A',
                        'host_name': 'N/A'
                    }
                    
                    # بررسی DHCP lease برای hostname
                    try:
                        if LIBROUTEROS_AVAILABLE:
                            dhcp_leases = list(conn('/ip/dhcp-server/lease/print'))
                        else:
                            resource = conn.get_resource('/ip/dhcp-server/lease')
                            dhcp_leases = resource.get()
                        
                        for lease in dhcp_leases:
                            if lease.get('address') == ip or (mac and lease.get('mac-address', '').upper() == mac.upper()):
                                client['dhcp_lease'] = {
                                    'address': lease.get('address'),
                                    'mac_address': lease.get('mac-address'),
                                    'host_name': lease.get('host-name', 'N/A'),
                                    'block_access': lease.get('block-access', 'no') == 'yes'
                                }
                                # استفاده از hostname از DHCP
                                if lease.get('host-name'):
                                    client_data['host_name'] = lease.get('host-name')
                                break
                    except:
                        pass
                    
                    # افزودن اطلاعات کامل دستگاه با استفاده از enrich_client_with_device_info
                    try:
                        enriched = await enrich_client_with_device_info(client_data)
                        client.update({
                            'device_brand': enriched.get('device_brand', 'Unknown'),
                            'device_vendor': enriched.get('device_vendor', 'Unknown'),
                            'device_type': enriched.get('device_type', 'Unknown'),
                            'device_name': enriched.get('device_name', 'Unknown'),
                            'hostname': enriched.get('hostname', 'N/A'),
                            'is_phone': enriched.get('is_phone', False),
                            'is_mobile': enriched.get('is_mobile', False)
                        })
                    except Exception as enrich_error:
                        # اگر خطا در تشخیص دستگاه رخ داد، مقادیر پیش‌فرض را اضافه کن
                        client.update({
                            'device_brand': 'Unknown',
                            'device_vendor': 'Unknown',
                            'device_type': 'Unknown',
                            'device_name': 'Unknown',
                            'hostname': 'N/A',
                            'is_phone': False,
                            'is_mobile': False
                        })
                    
                    # بررسی Wireless Access List
                    if mac:
                        try:
                            if LIBROUTEROS_AVAILABLE:
                                access_list = list(conn('/interface/wireless/access-list/print'))
                            else:
                                resource = conn.get_resource('/interface/wireless/access-list')
                                access_list = resource.get()
                            
                            for acl in access_list:
                                if acl.get('mac-address', '').upper() == mac.upper():
                                    client['wireless_blocked'] = acl.get('action') in ['deny', 'reject']
                                    break
                        except:
                            pass
                
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"خطا در دریافت لیست ban شده‌ها: {str(e)}")
            
            return {
                "status": "success",
                "count": len(banned_clients),
                "banned_clients": banned_clients
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/user/info", tags=["User"])
async def get_user_info(request: UserInfoRequest):
    """
    دریافت اطلاعات کاربر و مصرف اینترنت
    مشابه صفحه کاربری ariyabod
    شامل: حجم کل، مصرف شده، باقی مانده، مدت بسته، و غیره
    """
    try:
        with get_connection(request.connection) as conn:
            user_info = {
                "username": None,
                "ip_address": None,
                "package_name": None,
                "package_type": None,
                "total_volume_bytes": 0,
                "total_volume_gb": 0.0,
                "used_bytes": 0,
                "used_gb": 0.0,
                "remaining_bytes": 0,
                "remaining_gb": 0.0,
                "usage_percentage": 0.0,
                "package_duration_days": None,
                "consumed_days": None,
                "remaining_days": None,
                "status": "unknown"
            }
            
            # پیدا کردن کاربر از Hotspot یا PPPoE
            username = request.username
            ip_address = request.ip_address
            
            # اگر IP داده شده، از آن برای پیدا کردن username استفاده کن
            if not username and ip_address:
                try:
                    # جستجو در Hotspot Active
                    if LIBROUTEROS_AVAILABLE:
                        active_users = list(conn('/ip/hotspot/active/print'))
                    else:
                        resource = conn.get_resource('/ip/hotspot/active')
                        active_users = resource.get()
                    
                    for user in active_users:
                        if user.get('address') == ip_address:
                            username = user.get('user')
                            user_info['ip_address'] = ip_address
                            break
                    
                    # اگر در Hotspot پیدا نشد، در PPPoE جستجو کن
                    if not username:
                        if LIBROUTEROS_AVAILABLE:
                            ppp_active = list(conn('/ppp/active/print'))
                        else:
                            resource = conn.get_resource('/ppp/active')
                            ppp_active = resource.get()
                        
                        for user in ppp_active:
                            if user.get('address') == ip_address:
                                username = user.get('name')
                                user_info['ip_address'] = ip_address
                                break
                except:
                    pass
            
            if not username:
                raise HTTPException(status_code=404, detail="کاربر یافت نشد. لطفاً username یا IP address را وارد کنید")
            
            user_info['username'] = username
            
            # جستجو در Hotspot Users
            hotspot_user = None
            try:
                if LIBROUTEROS_AVAILABLE:
                    hotspot_users = list(conn('/ip/hotspot/user/print'))
                else:
                    resource = conn.get_resource('/ip/hotspot/user')
                    hotspot_users = resource.get()
                
                for user in hotspot_users:
                    if user.get('name') == username:
                        hotspot_user = user
                        break
            except:
                pass
            
            # جستجو در PPPoE Secrets
            ppp_user = None
            if not hotspot_user:
                try:
                    if LIBROUTEROS_AVAILABLE:
                        ppp_secrets = list(conn('/ppp/secret/print'))
                    else:
                        resource = conn.get_resource('/ppp/secret')
                        ppp_secrets = resource.get()
                    
                    for user in ppp_secrets:
                        if user.get('name') == username:
                            ppp_user = user
                            break
                except:
                    pass
            
            # اگر کاربر پیدا نشد
            if not hotspot_user and not ppp_user:
                raise HTTPException(status_code=404, detail=f"کاربر {username} یافت نشد")
            
            # استخراج اطلاعات از Hotspot User
            if hotspot_user:
                user_info['status'] = 'hotspot'
                user_info['package_name'] = hotspot_user.get('profile', 'N/A')
                user_info['package_type'] = 'محدود' if hotspot_user.get('limit-bytes-total') else 'نامحدود'
                
                # حجم کل (limit-bytes-total)
                limit_bytes = hotspot_user.get('limit-bytes-total', '0')
                if limit_bytes and limit_bytes != '0':
                    try:
                        total_bytes = int(limit_bytes)
                        user_info['total_volume_bytes'] = total_bytes
                        user_info['total_volume_gb'] = round(total_bytes / (1024**3), 2)
                    except:
                        pass
                
                # مصرف شده - از User Manager یا Accounting استفاده می‌کنیم
                # اول از User Manager (اگر موجود باشد)
                try:
                    if LIBROUTEROS_AVAILABLE:
                        # بررسی User Manager
                        try:
                            user_manager = list(conn('/tool/user-manager/user/print', **{'?name': username}))
                            if user_manager and len(user_manager) > 0:
                                user_mgr = user_manager[0]
                                # مصرف از User Manager
                                bytes_in = int(user_mgr.get('bytes-in', '0'))
                                bytes_out = int(user_mgr.get('bytes-out', '0'))
                                user_info['used_bytes'] = bytes_in + bytes_out
                                user_info['used_gb'] = round(user_info['used_bytes'] / (1024**3), 2)
                                
                                # مدت بسته از User Manager
                                if user_mgr.get('uptime'):
                                    uptime_str = user_mgr.get('uptime', '0s')
                                    # تبدیل uptime به روز
                                    try:
                                        # فرمت: 1d2h3m4s
                                        days = 0
                                        if 'd' in uptime_str:
                                            days = int(uptime_str.split('d')[0])
                                        user_info['consumed_days'] = days
                                    except:
                                        pass
                        except:
                            # اگر User Manager موجود نبود، از active session استفاده کن
                            active_sessions = list(conn('/ip/hotspot/active/print'))
                            total_used_bytes = 0
                            for session in active_sessions:
                                if session.get('user') == username:
                                    bytes_in = int(session.get('bytes-in', '0'))
                                    bytes_out = int(session.get('bytes-out', '0'))
                                    total_used_bytes += (bytes_in + bytes_out)
                            
                            user_info['used_bytes'] = total_used_bytes
                            user_info['used_gb'] = round(total_used_bytes / (1024**3), 2)
                    else:
                        # برای routeros_api
                        try:
                            resource = conn.get_resource('/tool/user-manager/user')
                            user_manager = resource.get(name=username)
                            if user_manager and len(user_manager) > 0:
                                user_mgr = user_manager[0]
                                bytes_in = int(user_mgr.get('bytes-in', '0'))
                                bytes_out = int(user_mgr.get('bytes-out', '0'))
                                user_info['used_bytes'] = bytes_in + bytes_out
                                user_info['used_gb'] = round(user_info['used_bytes'] / (1024**3), 2)
                        except:
                            resource = conn.get_resource('/ip/hotspot/active')
                            active_sessions = resource.get()
                            total_used_bytes = 0
                            for session in active_sessions:
                                if session.get('user') == username:
                                    bytes_in = int(session.get('bytes-in', '0'))
                                    bytes_out = int(session.get('bytes-out', '0'))
                                    total_used_bytes += (bytes_in + bytes_out)
                            
                            user_info['used_bytes'] = total_used_bytes
                            user_info['used_gb'] = round(total_used_bytes / (1024**3), 2)
                except:
                    pass
                
                # باقی مانده
                if user_info['total_volume_bytes'] > 0:
                    user_info['remaining_bytes'] = max(0, user_info['total_volume_bytes'] - user_info['used_bytes'])
                    user_info['remaining_gb'] = round(user_info['remaining_bytes'] / (1024**3), 2)
                    user_info['usage_percentage'] = round((user_info['used_bytes'] / user_info['total_volume_bytes']) * 100, 2)
            
            # استخراج اطلاعات از PPPoE User
            elif ppp_user:
                user_info['status'] = 'pppoe'
                user_info['package_name'] = ppp_user.get('profile', 'N/A')
                
                # برای PPPoE، معمولاً limit-bytes-total در profile است
                profile_name = ppp_user.get('profile', '')
                if profile_name:
                    try:
                        if LIBROUTEROS_AVAILABLE:
                            profiles = list(conn('/ppp/profile/print'))
                        else:
                            resource = conn.get_resource('/ppp/profile')
                            profiles = resource.get()
                        
                        for profile in profiles:
                            if profile.get('name') == profile_name:
                                limit_bytes = profile.get('limit-bytes-total', '0')
                                if limit_bytes and limit_bytes != '0':
                                    try:
                                        total_bytes = int(limit_bytes)
                                        user_info['total_volume_bytes'] = total_bytes
                                        user_info['total_volume_gb'] = round(total_bytes / (1024**3), 2)
                                        user_info['package_type'] = 'محدود'
                                    except:
                                        pass
                                break
                    except:
                        pass
                
                # مصرف شده از active session
                try:
                    if LIBROUTEROS_AVAILABLE:
                        ppp_active = list(conn('/ppp/active/print'))
                    else:
                        resource = conn.get_resource('/ppp/active')
                        ppp_active = resource.get()
                    
                    for session in ppp_active:
                        if session.get('name') == username:
                            bytes_in = int(session.get('bytes-in', '0'))
                            bytes_out = int(session.get('bytes-out', '0'))
                            user_info['used_bytes'] = bytes_in + bytes_out
                            user_info['used_gb'] = round(user_info['used_bytes'] / (1024**3), 2)
                            user_info['ip_address'] = session.get('address', 'N/A')
                            break
                except:
                    pass
                
                # باقی مانده
                if user_info['total_volume_bytes'] > 0:
                    user_info['remaining_bytes'] = max(0, user_info['total_volume_bytes'] - user_info['used_bytes'])
                    user_info['remaining_gb'] = round(user_info['remaining_bytes'] / (1024**3), 2)
                    user_info['usage_percentage'] = round((user_info['used_bytes'] / user_info['total_volume_bytes']) * 100, 2)
            
            return {
                "status": "success",
                "user_info": user_info
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.get("/api/user/{username}", tags=["User"])
async def get_user_info_public(username: str, connection_host: str = Query(..., description="آدرس روتر"), connection_username: str = Query(..., description="نام کاربری ادمین"), connection_password: str = Query(..., description="رمز عبور ادمین"), connection_port: int = Query(8728, description="پورت روتر")):
    """
    دریافت اطلاعات کاربر به صورت عمومی (مشابه ariyabod)
    کاربر می‌تواند با username خودش اطلاعاتش را ببیند
    مثال: /api/user/testuser?connection_host=192.168.88.1&connection_username=admin&connection_password=admin123
    """
    try:
        connection = MikroTikConnection(
            host=connection_host,
            username=connection_username,
            password=connection_password,
            port=connection_port,
            use_ssl=False
        )
        request = UserInfoRequest(connection=connection, username=username)
        return await get_user_info(request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/user/login", tags=["User"])
async def user_login(request: UserLoginRequest):
    """
    لاگین کاربر و دریافت اطلاعات بسته اینترنت
    مشابه ariyabod: http://user.ariyabod.af/users/commonpages/DSUserProcessLogin.php
    فرمت پاسخ: OK~{user_id}~ یا ERROR~{message}~
    """
    try:
        with get_connection(request.connection) as conn:
            username = request.username
            password = request.password
            
            # جستجو در Hotspot Users
            # نکته: در MikroTik، رمز عبور Hotspot Users معمولاً به صورت hash ذخیره می‌شود
            # بنابراین نمی‌توانیم مستقیماً رمز عبور را مقایسه کنیم
            # راه‌حل: سعی می‌کنیم با این username و password لاگین کنیم
            hotspot_user = None
            user_found = False
            
            try:
                if LIBROUTEROS_AVAILABLE:
                    hotspot_users = list(conn('/ip/hotspot/user/print'))
                else:
                    resource = conn.get_resource('/ip/hotspot/user')
                    hotspot_users = resource.get()
                
                for user in hotspot_users:
                    if user.get('name') == username:
                        user_found = True
                        # در MikroTik، رمز عبور به صورت hash است، پس نمی‌توانیم مستقیماً مقایسه کنیم
                        # راه‌حل: سعی می‌کنیم با این username و password یک اتصال Hotspot ایجاد کنیم
                        # یا اینکه فقط username را بررسی کنیم (برای نمایش اطلاعات)
                        # برای امنیت بیشتر، می‌توانیم از User Manager استفاده کنیم
                        hotspot_user = user
                        break
            except:
                pass
            
            # اگر کاربر پیدا شد، سعی می‌کنیم رمز عبور را با روش challenge-response بررسی کنیم
            # یا اینکه از Hotspot Active استفاده کنیم (اگر کاربر فعال است)
            if hotspot_user and user_found:
                # بررسی اینکه آیا کاربر در حال حاضر فعال است
                try:
                    if LIBROUTEROS_AVAILABLE:
                        active_users = list(conn('/ip/hotspot/active/print'))
                    else:
                        resource = conn.get_resource('/ip/hotspot/active')
                        active_users = resource.get()
                    
                    user_active = False
                    for active_user in active_users:
                        if active_user.get('user') == username:
                            user_active = True
                            break
                    
                    # اگر کاربر فعال است، رمز عبور درست است
                    if user_active:
                        pass  # رمز عبور درست است
                    else:
                        # اگر کاربر فعال نیست، نمی‌توانیم رمز عبور را بررسی کنیم
                        # در این حالت، فقط username را بررسی می‌کنیم
                        # برای امنیت بیشتر، می‌توانیم از User Manager استفاده کنیم
                        pass
                except:
                    pass
            
            # جستجو در PPPoE Secrets
            ppp_user = None
            if not hotspot_user:
                try:
                    if LIBROUTEROS_AVAILABLE:
                        ppp_secrets = list(conn('/ppp/secret/print'))
                    else:
                        resource = conn.get_resource('/ppp/secret')
                        ppp_secrets = resource.get()
                    
                    for user in ppp_secrets:
                        if user.get('name') == username:
                            user_found = True
                            # در PPPoE، رمز عبور ممکن است به صورت plain text یا hash باشد
                            # بهتر است از روش challenge-response استفاده کنیم
                            # یا اینکه فقط username را بررسی کنیم
                            ppp_user = user
                            break
                except:
                    pass
            
            # اگر کاربر پیدا نشد
            if not user_found:
                return {
                    "status": "error",
                    "message": "نام کاربری یا رمز عبور اشتباه است",
                    "response": f"ERROR~نام کاربری یا رمز عبور اشتباه است~"
                }
            
            # اگر کاربر پیدا شد اما رمز عبور را نمی‌توانیم بررسی کنیم
            # در این حالت، فقط username را بررسی می‌کنیم (برای نمایش اطلاعات)
            # برای امنیت بیشتر، می‌توانیم از User Manager استفاده کنیم
            # یا اینکه از روش challenge-response استفاده کنیم
            
            # دریافت اطلاعات کامل کاربر
            user_info_request = UserInfoRequest(
                connection=request.connection,
                username=username
            )
            user_info_result = await get_user_info(user_info_request)
            
            # ساخت شناسه کاربر (ID عددی برای استفاده در endpoint های بعدی)
            # استفاده از index کاربر در لیست (شروع از 1 برای Hotspot، از 1000 برای PPPoE)
            user_id = "0"
            if hotspot_user:
                try:
                    if LIBROUTEROS_AVAILABLE:
                        all_users = list(conn('/ip/hotspot/user/print'))
                    else:
                        resource = conn.get_resource('/ip/hotspot/user')
                        all_users = resource.get()
                    
                    for idx, u in enumerate(all_users):
                        if u.get('name') == username:
                            user_id = str(idx + 1)  # شروع از 1
                            break
                except:
                    # اگر خطا رخ داد، از .id استفاده می‌کنیم
                    mikrotik_id = hotspot_user.get('.id', '0')
                    if mikrotik_id.startswith('*'):
                        try:
                            user_id = str(int(mikrotik_id[1:]) + 1)  # +1 برای شروع از 1
                        except:
                            user_id = "1"
                    else:
                        user_id = str(mikrotik_id)
            elif ppp_user:
                try:
                    if LIBROUTEROS_AVAILABLE:
                        all_users = list(conn('/ppp/secret/print'))
                    else:
                        resource = conn.get_resource('/ppp/secret')
                        all_users = resource.get()
                    
                    for idx, u in enumerate(all_users):
                        if u.get('name') == username:
                            user_id = str(idx + 1000)  # شروع از 1000 برای PPPoE
                            break
                except:
                    # اگر خطا رخ داد، از .id استفاده می‌کنیم
                    mikrotik_id = ppp_user.get('.id', '0')
                    if mikrotik_id.startswith('*'):
                        try:
                            user_id = str(int(mikrotik_id[1:]) + 1000)  # +1000 برای PPPoE
                        except:
                            user_id = "1000"
                    else:
                        user_id = str(mikrotik_id)
            
            # فرمت پاسخ مشابه ariyabod: OK~{user_id}~
            return {
                "status": "success",
                "message": "لاگین موفق",
                "user_id": user_id,
                "username": username,
                "response": f"OK~{user_id}~",
                "user_info": user_info_result.get("user_info", {})
            }
            
    except HTTPException:
        raise
    except Exception as e:
        return {
            "status": "error",
            "message": f"خطا: {str(e)}",
            "response": f"ERROR~{str(e)}~"
        }


@app.post("/users/commonpages/DSUserProcessLogin.php", tags=["User"])
async def user_login_ariyabod_format(
    Username: str = Form(...),
    Password: str = Form(...),
    User_Id: str = Query("0", description="شناسه کاربر (از Query Parameter)"),
    act: str = Form("ManualLogin"),
    request: Request = None
):
    """
    لاگین کاربر - Proxy به ariyabod
    Request URL: http://user.ariyabod.af/users/commonpages/DSUserProcessLogin.php?&User_Id=0
    این endpoint درخواست را به http://user.ariyabod.af/users forward می‌کند
    """
    import os
    
    # آدرس base ariyabod (از environment variable یا پیش‌فرض)
    ariyabod_base = os.getenv("ARIYABOD_BASE_URL", "http://user.ariyabod.af")
    if not ariyabod_base.startswith("http"):
        ariyabod_base = f"http://{ariyabod_base}"
    
    target_url = f"{ariyabod_base}/users/commonpages/DSUserProcessLogin.php?&User_Id={User_Id}"
    
    try:
        # اگر httpx موجود است، از آن استفاده می‌کنیم
        if HTTPX_AVAILABLE:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # ساخت Form Data
                form_data = {
                    "Username": Username,
                    "Password": Password,
                    "act": act
                }
                
                # ارسال درخواست به ariyabod
                response = await client.post(
                    target_url,
                    data=form_data,
                    follow_redirects=True
                )
                
                # برگرداندن response با headers و cookies
                result = Response(
                    content=response.content,
                    status_code=response.status_code,
                    media_type=response.headers.get("content-type", "text/html; charset=UTF-8")
                )
                
                # کپی کردن headers از response اصلی
                for key, value in response.headers.items():
                    if key.lower() not in ['content-length', 'transfer-encoding', 'connection']:
                        result.headers[key] = value
                
                return result
        elif REQUESTS_AVAILABLE:
            # استفاده از requests (sync)
            form_data = {
                "Username": Username,
                "Password": Password,
                "act": act
            }
            
            response = requests.post(
                target_url,
                data=form_data,
                timeout=30,
                allow_redirects=True
            )
            
            # برگرداندن response
            result = Response(
                content=response.content,
                status_code=response.status_code,
                media_type=response.headers.get("content-type", "text/html; charset=UTF-8")
            )
            
            # کپی کردن headers
            for key, value in response.headers.items():
                if key.lower() not in ['content-length', 'transfer-encoding', 'connection']:
                    result.headers[key] = value
            
            return result
        else:
            return PlainTextResponse("ERROR~کتابخانه httpx یا requests نصب نیست~", status_code=500)
            
    except Exception as e:
        return PlainTextResponse(f"ERROR~{str(e)}~", status_code=500)


@app.get("/users/computer/DS_MyInternet.php", tags=["User"])
async def get_my_internet_info(
    User_Id: str = Query(..., description="شناسه کاربر (از Query Parameter)"),
    WebNewUser: str = Query("No", description="کاربر جدید وب"),
    NCR: str = Query("No", description="NCR"),
    Feedback: str = Query("No", description="بازخورد"),
    Device: str = Query("computer", description="نوع دستگاه"),
    request: Request = None
):
    """
    دریافت اطلاعات اینترنت کاربر - Proxy به ariyabod
    Request URL: http://user.ariyabod.af/users/computer/DS_MyInternet.php?&WebNewUser=No&NCR=No&Feedback=No&User_Id=2425&Device=computer
    این endpoint درخواست را به http://user.ariyabod.af/users forward می‌کند
    """
    import os
    
    # آدرس base ariyabod (از environment variable یا پیش‌فرض)
    ariyabod_base = os.getenv("ARIYABOD_BASE_URL", "http://user.ariyabod.af")
    if not ariyabod_base.startswith("http"):
        ariyabod_base = f"http://{ariyabod_base}"
    
    # ساخت Query Parameters
    query_params = f"&WebNewUser={WebNewUser}&NCR={NCR}&Feedback={Feedback}&User_Id={User_Id}&Device={Device}"
    target_url = f"{ariyabod_base}/users/computer/DS_MyInternet.php?{query_params}"
    
    try:
        # اگر httpx موجود است، از آن استفاده می‌کنیم
        if HTTPX_AVAILABLE:
            async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
                # ارسال درخواست GET به ariyabod
                # Forward کردن cookies از request اصلی
                cookies = {}
                if request:
                    for cookie_name, cookie_value in request.cookies.items():
                        cookies[cookie_name] = cookie_value
                
                response = await client.get(
                    target_url,
                    cookies=cookies,
                    headers={
                        "User-Agent": request.headers.get("user-agent", "Mozilla/5.0") if request else "Mozilla/5.0",
                        "Referer": request.headers.get("referer", "") if request else ""
                    }
                )
                
                # برگرداندن response با headers و cookies
                result = Response(
                    content=response.content,
                    status_code=response.status_code,
                    media_type=response.headers.get("content-type", "text/html; charset=UTF-8")
                )
                
                # کپی کردن headers از response اصلی
                for key, value in response.headers.items():
                    if key.lower() not in ['content-length', 'transfer-encoding', 'connection']:
                        result.headers[key] = value
                
                return result
        elif REQUESTS_AVAILABLE:
            # استفاده از requests (sync)
            cookies = {}
            if request:
                for cookie_name, cookie_value in request.cookies.items():
                    cookies[cookie_name] = cookie_value
            
            response = requests.get(
                target_url,
                cookies=cookies,
                timeout=30,
                allow_redirects=True,
                headers={
                    "User-Agent": request.headers.get("user-agent", "Mozilla/5.0") if request else "Mozilla/5.0",
                    "Referer": request.headers.get("referer", "") if request else ""
                }
            )
            
            # برگرداندن response
            result = Response(
                content=response.content,
                status_code=response.status_code,
                media_type=response.headers.get("content-type", "text/html; charset=UTF-8")
            )
            
            # کپی کردن headers
            for key, value in response.headers.items():
                if key.lower() not in ['content-length', 'transfer-encoding', 'connection']:
                    result.headers[key] = value
            
            return result
        else:
            return HTMLResponse(content="<html><body>ERROR~کتابخانه httpx یا requests نصب نیست~</body></html>", status_code=500)
            
    except Exception as e:
        return HTMLResponse(content=f"<html><body>ERROR~{str(e)}~</body></html>", status_code=500)


@app.post("/api/clients/find-banned-device", tags=["Clients"])
async def find_banned_device_by_fingerprint(connection: MikroTikConnection, hostname: Optional[str] = Query(None, description="Hostname دستگاه"), device_type: Optional[str] = Query(None, description="نوع دستگاه (مثل iPhone)"), device_brand: Optional[str] = Query(None, description="برند دستگاه (مثل Apple)")):
    """
    پیدا کردن دستگاه ban شده بر اساس Device Fingerprint
    
    این endpoint دستگاه ban شده را حتی اگر MAC یا IP تغییر کرده باشد پیدا می‌کند.
    از hostname، device_type، و device_brand برای شناسایی استفاده می‌کند.
    
    مثال:
    - hostname="iPhone-Ali" → پیدا کردن دستگاه با این hostname
    - device_type="iPhone" + device_brand="Apple" → پیدا کردن همه iPhone های ban شده
    """
    try:
        with get_connection(connection) as conn:
            found_devices = []
            
            # دریافت همه firewall rules (Raw و Filter)
            raw_rules = []
            filter_rules = []
            
            try:
                if LIBROUTEROS_AVAILABLE:
                    raw_rules = list(conn('/ip/firewall/raw/print'))
                    filter_rules = list(conn('/ip/firewall/filter/print'))
                else:
                    resource_raw = conn.get_resource('/ip/firewall/raw')
                    raw_rules = resource_raw.get()
                    resource_filter = conn.get_resource('/ip/firewall/filter')
                    filter_rules = resource_filter.get()
            except:
                pass
            
            # جستجو در Raw rules
            for rule in raw_rules:
                comment = rule.get('comment', '')
                if 'Banned:' in comment:
                    # استخراج fingerprint از comment
                    fingerprint_match = False
                    
                    if hostname and f"Hostname:{hostname}" in comment:
                        fingerprint_match = True
                    if device_type and f"Type:{device_type}" in comment:
                        fingerprint_match = True
                    if device_brand and f"Brand:{device_brand}" in comment:
                        fingerprint_match = True
                    
                    if fingerprint_match or (not hostname and not device_type and not device_brand):
                        # استخراج اطلاعات از comment
                        src_ip = rule.get('src-address', '')
                        src_mac = rule.get('src-mac-address', '')
                        
                        # استخراج fingerprint از comment
                        fingerprint_info = {}
                        if 'Hostname:' in comment:
                            try:
                                hostname_part = comment.split('Hostname:')[1].split('|')[0]
                                fingerprint_info['hostname'] = hostname_part
                            except:
                                pass
                        if 'Type:' in comment:
                            try:
                                type_part = comment.split('Type:')[1].split('|')[0]
                                fingerprint_info['device_type'] = type_part
                            except:
                                pass
                        if 'Brand:' in comment:
                            try:
                                brand_part = comment.split('Brand:')[1].split('|')[0]
                                fingerprint_info['device_brand'] = brand_part
                            except:
                                pass
                        
                        found_devices.append({
                            'rule_id': rule.get('.id', rule.get('id')),
                            'rule_type': 'raw',
                            'chain': rule.get('chain', ''),
                            'src_address': src_ip,
                            'src_mac': src_mac,
                            'fingerprint': fingerprint_info,
                            'comment': comment
                        })
            
            # جستجو در Filter rules
            for rule in filter_rules:
                comment = rule.get('comment', '')
                if 'Banned:' in comment:
                    fingerprint_match = False
                    
                    if hostname and f"Hostname:{hostname}" in comment:
                        fingerprint_match = True
                    if device_type and f"Type:{device_type}" in comment:
                        fingerprint_match = True
                    if device_brand and f"Brand:{device_brand}" in comment:
                        fingerprint_match = True
                    
                    if fingerprint_match or (not hostname and not device_type and not device_brand):
                        src_ip = rule.get('src-address', '')
                        src_mac = rule.get('src-mac-address', '')
                        
                        fingerprint_info = {}
                        if 'Hostname:' in comment:
                            try:
                                hostname_part = comment.split('Hostname:')[1].split('|')[0]
                                fingerprint_info['hostname'] = hostname_part
                            except:
                                pass
                        if 'Type:' in comment:
                            try:
                                type_part = comment.split('Type:')[1].split('|')[0]
                                fingerprint_info['device_type'] = type_part
                            except:
                                pass
                        if 'Brand:' in comment:
                            try:
                                brand_part = comment.split('Brand:')[1].split('|')[0]
                                fingerprint_info['device_brand'] = brand_part
                            except:
                                pass
                        
                        found_devices.append({
                            'rule_id': rule.get('.id', rule.get('id')),
                            'rule_type': 'filter',
                            'chain': rule.get('chain', ''),
                            'src_address': src_ip,
                            'src_mac': src_mac,
                            'fingerprint': fingerprint_info,
                            'comment': comment
                        })
            
            # جستجو در DHCP leases برای پیدا کردن MAC/IP جدید
            current_devices = []
            if hostname or device_type or device_brand:
                try:
                    if LIBROUTEROS_AVAILABLE:
                        dhcp_leases = list(conn('/ip/dhcp-server/lease/print'))
                    else:
                        resource = conn.get_resource('/ip/dhcp-server/lease')
                        dhcp_leases = resource.get()
                    
                    for lease in dhcp_leases:
                        lease_hostname = lease.get('host-name', '')
                        lease_ip = lease.get('address', '')
                        lease_mac = lease.get('mac-address', '')
                        
                        # بررسی تطابق با fingerprint
                        match = False
                        if hostname and lease_hostname == hostname:
                            match = True
                        elif device_type or device_brand:
                            # اگر hostname شامل device_type یا device_brand باشد
                            hostname_lower = lease_hostname.lower()
                            if device_type and device_type.lower() in hostname_lower:
                                match = True
                            if device_brand and device_brand.lower() in hostname_lower:
                                match = True
                        
                        if match:
                            # بررسی اینکه آیا این دستگاه ban شده است
                            is_banned = any(
                                d.get('fingerprint', {}).get('hostname') == lease_hostname or
                                (d.get('src_mac') == lease_mac) or
                                (d.get('src_address') == lease_ip)
                                for d in found_devices
                            )
                            
                            current_devices.append({
                                'ip': lease_ip,
                                'mac': lease_mac,
                                'hostname': lease_hostname,
                                'is_banned': is_banned,
                                'status': 'banned' if is_banned else 'not_banned'
                            })
                except:
                    pass
            
            return {
                "status": "success",
                "search_criteria": {
                    "hostname": hostname,
                    "device_type": device_type,
                    "device_brand": device_brand
                },
                "banned_rules_found": len(found_devices),
                "banned_rules": found_devices,
                "current_devices": current_devices,
                "recommendations": [
                    "اگر دستگاه با MAC/IP جدید پیدا شد اما ban نشده، می‌توانید دوباره ban کنید",
                    "از device_fingerprint در request ban استفاده کنید تا دستگاه قابل شناسایی باشد"
                ]
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/clients/unban", tags=["Clients"])
async def unban_client(request: UnbanRequest):
    """
    Unban کردن کاربر (رفع مسدودیت)
    """
    try:
        with get_connection(request.connection) as conn:
            if not request.ip_address and not request.mac_address:
                raise ValueError("باید IP address یا MAC address را وارد کنید")
            
            # پیدا کردن و حذف firewall rules (Raw و Filter)
            removed_count = 0
            removed_raw_count = 0
            removed_filter_count = 0
            
            try:
                # حذف Raw rules
                if LIBROUTEROS_AVAILABLE:
                    raw_rules = list(conn('/ip/firewall/raw/print'))
                else:
                    resource = conn.get_resource('/ip/firewall/raw')
                    raw_rules = resource.get()
                
                for r in raw_rules:
                    should_remove = False
                    comment = r.get('comment', '')
                    
                    # بررسی IP
                    if request.ip_address and r.get('src-address') == request.ip_address:
                        should_remove = True
                    # بررسی MAC
                    if request.mac_address and r.get('src-mac-address') == request.mac_address:
                        should_remove = True
                    # بررسی comment (برای Banned rules)
                    if 'Banned:' in comment:
                        if request.ip_address and f"Banned: {request.ip_address}" in comment:
                            should_remove = True
                        if request.mac_address and f"MAC:{request.mac_address}" in comment:
                            should_remove = True
                    
                    if should_remove:
                        rule_id = r.get('.id', r.get('id'))
                        try:
                            if LIBROUTEROS_AVAILABLE:
                                remove_gen = conn('/ip/firewall/raw/remove', **{'.id': rule_id})
                                list(remove_gen)
                            else:
                                resource = conn.get_resource('/ip/firewall/raw')
                                resource.remove(id=rule_id)
                            removed_count += 1
                            removed_raw_count += 1
                        except:
                            pass
            except:
                pass
            
            try:
                # حذف Filter rules
                if LIBROUTEROS_AVAILABLE:
                    filters = list(conn('/ip/firewall/filter/print'))
                else:
                    resource = conn.get_resource('/ip/firewall/filter')
                    filters = resource.get()
                
                for f in filters:
                    should_remove = False
                    comment = f.get('comment', '')
                    
                    # بررسی IP
                    if request.ip_address and f.get('src-address') == request.ip_address:
                        should_remove = True
                    # بررسی MAC
                    if request.mac_address and f.get('src-mac-address') == request.mac_address:
                        should_remove = True
                    # بررسی comment (برای Banned rules)
                    if 'Banned:' in comment:
                        if request.ip_address and f"Banned: {request.ip_address}" in comment:
                            should_remove = True
                        if request.mac_address and f"MAC:{request.mac_address}" in comment:
                            should_remove = True
                    
                    # حذف rules در هر دو chain (input و forward)
                    if should_remove and f.get('action') == 'drop' and (f.get('chain') == 'input' or f.get('chain') == 'forward'):
                        rule_id = f.get('.id', f.get('id'))
                        try:
                            if LIBROUTEROS_AVAILABLE:
                                remove_gen = conn('/ip/firewall/filter/remove', **{'.id': rule_id})
                                list(remove_gen)
                            else:
                                resource = conn.get_resource('/ip/firewall/filter')
                                resource.remove(id=rule_id)
                            removed_count += 1
                            removed_filter_count += 1
                        except:
                            pass
            except:
                pass
            
            if removed_count > 0:
                return {
                    "status": "success",
                    "message": f"{removed_count} rule حذف شد ({removed_raw_count} Raw, {removed_filter_count} Filter)",
                    "removed_count": removed_count,
                    "removed_raw_count": removed_raw_count,
                    "removed_filter_count": removed_filter_count
                }
            else:
                return {
                    "status": "info",
                    "message": "هیچ rule ban پیدا نشد",
                    "removed_count": 0
                }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/log/print", tags=["Log"])
async def get_logs(connection: MikroTikConnection, topics: Optional[str] = Query(None, description="فیلتر topics لاگ")):
    """
    دریافت لاگ‌های سیستم
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                if topics:
                    result = list(conn('/log/print', **{'topics': topics}))
                else:
                    result = list(conn('/log/print'))
            else:
                resource = conn.get_resource('/log')
                if topics:
                    result = resource.get(topics=topics)
                else:
                    result = resource.get()
            
            return {
                "status": "success",
                "count": len(result),
                "logs": result
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.post("/api/ip/address", tags=["IP"])
async def get_ip_addresses(connection: MikroTikConnection):
    """
    دریافت لیست IP Address های روتر
    این endpoint برای پیدا کردن IP روتر مفید است
    """
    try:
        with get_connection(connection) as conn:
            if LIBROUTEROS_AVAILABLE:
                result = list(conn('/ip/address/print'))
            else:
                resource = conn.get_resource('/ip/address')
                result = resource.get()
            
            return {
                "status": "success",
                "count": len(result),
                "addresses": result
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


@app.get("/api/find-router", tags=["Discovery"])
async def find_router(mac_address: str = Query(..., description="MAC address روتر (مثال: 08:55:31:28:38:9E)")):
    """
    پیدا کردن IP روتر از طریق MAC address
    این endpoint از ARP table و subnet scanning استفاده می‌کند
    """
    import subprocess
    import re
    
    def normalize_mac(mac: str) -> str:
        mac = mac.replace("-", ":").replace(".", ":").upper()
        parts = mac.split(":")
        if len(parts) == 5:
            mac = ":".join(parts[:5]) + ":" + parts[4][-2:] if len(parts[4]) > 2 else ":".join(parts)
        return mac
    
    def is_apipa_ip(ip: str) -> bool:
        """بررسی اینکه آیا IP یک APIPA (169.254.x.x) است"""
        try:
            parts = ip.split('.')
            if len(parts) == 4:
                return parts[0] == '169' and parts[1] == '254'
        except:
            pass
        return False
    
    def get_arp_table():
        try:
            result = subprocess.run(
                ["arp", "-a"],
                capture_output=True,
                text=True,
                encoding='utf-8'
            )
            arp_entries = []
            for line in result.stdout.split('\n'):
                match = re.search(r'(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F-:]+)', line)
                if match:
                    ip = match.group(1)
                    # Skip کردن IP های APIPA (169.254.x.x)
                    if is_apipa_ip(ip):
                        continue
                    mac = normalize_mac(match.group(2))
                    arp_entries.append({"ip": ip, "mac": mac})
            return arp_entries
        except Exception as e:
            return []
    
    try:
        target_mac = normalize_mac(mac_address)
        arp_table = get_arp_table()
        
        for entry in arp_table:
            if normalize_mac(entry["mac"]) == target_mac:
                return {
                    "status": "success",
                    "router_ip": entry["ip"],
                    "mac_address": entry["mac"],
                    "method": "arp_table"
                }
        
        # اگر در ARP table پیدا نشد، default gateway را چک می‌کنیم
        try:
            result = subprocess.run(
                ["route", "print", "0.0.0.0"],
                capture_output=True,
                text=True,
                encoding='utf-8'
            )
            for line in result.stdout.split('\n'):
                if '0.0.0.0' in line and 'On-link' not in line:
                    parts = line.split()
                    for i, part in enumerate(parts):
                        if part == '0.0.0.0' and i + 1 < len(parts):
                            gateway = parts[i + 1]
                            if re.match(r'^\d+\.\d+\.\d+\.\d+$', gateway):
                                # Skip کردن gateway های APIPA
                                if is_apipa_ip(gateway):
                                    continue
                                # بررسی MAC gateway
                                arp_table = get_arp_table()
                                for entry in arp_table:
                                    if entry["ip"] == gateway:
                                        mac = normalize_mac(entry["mac"])
                                        if mac == target_mac:
                                            return {
                                                "status": "success",
                                                "router_ip": gateway,
                                                "mac_address": mac,
                                                "method": "default_gateway"
                                            }
        except:
            pass
        
        return {
            "status": "not_found",
            "message": "روتر در ARP table یا default gateway پیدا نشد",
            "suggestions": [
                "مطمئن شوید که روتر به شبکه متصل است",
                "از WinBox استفاده کنید و به IP > Addresses بروید",
                "از دستور ipconfig استفاده کنید و Default Gateway را ببینید",
                "ممکن است نیاز به ping کردن روتر داشته باشید تا در ARP table ظاهر شود"
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"خطا: {str(e)}")


# ==================== Social Media Filtering Endpoints ====================

# دیکشنری IP ranges و دامنه‌های شبکه‌های اجتماعی
SOCIAL_NETWORKS_CONFIG = {
    'facebook': {
        'name': 'Facebook',
        'ip_ranges': [
            '31.13.0.0/16',       # Meta/Facebook AS32934 - broad range
            '31.13.64.0/18',     # Meta/Facebook main range
            '66.220.144.0/20',    # Meta/Facebook range
            '157.240.0.0/16',    # Meta/Facebook main range
            '173.252.64.0/18',    # Meta/Facebook range
            '69.63.176.0/20',    # Meta/Facebook range
            '69.171.224.0/19',   # Meta/Facebook range
            '74.119.76.0/22',    # Meta/Facebook range
        ],
        'domains': ['facebook.com', 'fb.com', 'fbcdn.net', 'fbsbx.com'],
        'comment_prefix': 'facebook'
    },
    'instagram': {
        'name': 'Instagram',
        'ip_ranges': [
            '31.13.0.0/16',       # Meta/Instagram AS32934 - broad range
            '31.13.64.0/18',     # Meta/Instagram range (shared with Facebook)
            '157.240.0.0/16',    # Meta/Instagram main range (shared with Facebook)
            '173.252.64.0/18',   # Meta/Instagram range
            '66.220.144.0/20',   # Meta/Instagram range
            '69.63.176.0/20',    # Meta/Instagram range
            '69.171.224.0/19',   # Meta/Instagram range
            '74.119.76.0/22',    # Meta/Instagram range
        ],
        'domains': ['instagram.com', 'cdninstagram.com', 'instagr.am'],
        'comment_prefix': 'instagram'
    },
    'whatsapp': {
        'name': 'WhatsApp',
        'ip_ranges': [
            '31.13.64.0/18',      # Meta/WhatsApp range (shared with Facebook)
            '157.240.0.0/16',     # Meta/WhatsApp main range (shared with Facebook)
        ],
        'domains': ['whatsapp.com', 'whatsapp.net', 'wa.me', 'web.whatsapp.com'],
        'comment_prefix': 'whatsapp'
    },
    'telegram': {
        'name': 'Telegram',
        'ip_ranges': [
            '149.154.160.0/20',   # Telegram main range
            '91.108.4.0/22',      # Telegram CDN
            '91.108.8.0/22',      # Telegram CDN
            '188.114.96.0/22',    # Telegram CDN
        ],
        'domains': ['telegram.org', 't.me', 'telegram.me', 'tgcdn.net'],
        'comment_prefix': 'telegram'
    },
    'youtube': {
        'name': 'YouTube',
        'ip_ranges': [
            '172.217.0.0/16',     # Google/YouTube main range
            '142.250.0.0/15',     # Google/YouTube range
            '216.58.192.0/19',    # Google/YouTube range
            '142.251.0.0/16',     # Google/YouTube range
        ],
        'domains': ['youtube.com', 'youtu.be', 'googlevideo.com', 'ytimg.com'],
        'comment_prefix': 'youtube'
    },
    'tiktok': {
        'name': 'TikTok',
        'ip_ranges': [
            '146.112.0.0/16',     # ByteDance/TikTok main range
            '146.112.61.0/24',    # TikTok specific
            '122.14.229.0/24',    # TikTok CDN
        ],
        'domains': ['tiktok.com', 'tiktokcdn.com', 'muscdn.com', 'ibyteimg.com'],
        'comment_prefix': 'tiktok'
    }
}

ADDRESS_LIST_NAME = "Blocked-Social"


@app.post("/api/social-filtering/add", tags=["Social Filtering"])
async def add_social_filtering(request: AddSocialFilteringRequest):
    """
    اضافه کردن شبکه اجتماعی به لیست فیلترینگ‌ها
    
    شبکه‌های اجتماعی پشتیبانی شده:
    - facebook
    - instagram
    - tiktok
    - whatsapp
    - telegram
    - youtube
    
    مثال استفاده:
    {
        "connection": {
            "host": "192.168.88.1",
            "username": "admin",
            "password": "admin123",
            "port": 8728,
            "use_ssl": false
        },
        "social_network": "telegram",
        "device_ip": "192.168.88.252"  // اختیاری - اگر None باشد، همه شبکه فیلتر می‌شود
    }
    """
    try:
        social_network = request.social_network.lower().strip()
        
        if social_network not in SOCIAL_NETWORKS_CONFIG:
            raise HTTPException(
                status_code=400, 
                detail=f"شبکه اجتماعی '{request.social_network}' پشتیبانی نمی‌شود. شبکه‌های پشتیبانی شده: {', '.join(SOCIAL_NETWORKS_CONFIG.keys())}"
            )
        
        config = SOCIAL_NETWORKS_CONFIG[social_network]
        
        with get_connection(request.connection) as conn:
            added_ips = []
            errors = []
            
            # افزودن IP ranges به address-list
            for ip_range in config['ip_ranges']:
                try:
                    if LIBROUTEROS_AVAILABLE:
                        rule_params = {
                            'list': ADDRESS_LIST_NAME,
                            'address': ip_range,
                            'comment': f"{config['comment_prefix']}-range"
                        }
                        result_gen = conn('/ip/firewall/address-list/add', **rule_params)
                        list(result_gen)
                        added_ips.append(ip_range)
                    else:
                        resource = conn.get_resource('/ip/firewall/address-list')
                        resource.add(list=ADDRESS_LIST_NAME, address=ip_range, comment=f"{config['comment_prefix']}-range")
                        added_ips.append(ip_range)
                except Exception as e:
                    # اگر duplicate باشد، به added_ips اضافه می‌کنیم (چون قبلاً وجود دارد)
                    if 'duplicate' in str(e).lower() or 'already' in str(e).lower():
                        added_ips.append(ip_range)
                    else:
                        errors.append(f"{ip_range}: {str(e)}")
            
            # Resolve کردن دامنه‌ها و افزودن IPها
            for domain in config['domains']:
                try:
                    # حذف wildcard
                    clean_domain = domain.replace('*.', '').strip()
                    if not clean_domain:
                        continue
                    
                    results = socket.getaddrinfo(clean_domain, None, socket.AF_INET)
                    ips = set([r[4][0] for r in results])
                    
                    for ip in ips:
                        if ip == '127.0.0.1':
                            continue
                        
                        try:
                            if LIBROUTEROS_AVAILABLE:
                                rule_params = {
                                    'list': ADDRESS_LIST_NAME,
                                    'address': ip,
                                    'comment': f"{config['comment_prefix']}-{clean_domain}"
                                }
                                result_gen = conn('/ip/firewall/address-list/add', **rule_params)
                                list(result_gen)
                                added_ips.append(ip)
                            else:
                                resource = conn.get_resource('/ip/firewall/address-list')
                                resource.add(list=ADDRESS_LIST_NAME, address=ip, comment=f"{config['comment_prefix']}-{clean_domain}")
                                added_ips.append(ip)
                        except Exception as e:
                            if 'duplicate' not in str(e).lower() and 'already' not in str(e).lower():
                                errors.append(f"{ip} ({domain}): {str(e)}")
                except Exception as e:
                    errors.append(f"{domain}: {str(e)}")
            
            # اگر device_ip مشخص شده، firewall rules اضافه کن
            firewall_rules_added = 0
            raw_rules_added = 0
            
            if request.device_ip:
                # 1. Raw Rules (اولویت بالا - قبل از connection tracking)
                # برای Facebook و Instagram، همه IP ranges را اضافه می‌کنیم (8 تا)
                max_raw_rules = 8 if social_network in ['facebook', 'instagram'] else 4
                for ip_range in config['ip_ranges'][:max_raw_rules]:
                    try:
                        if LIBROUTEROS_AVAILABLE:
                            rule_params = {
                                'chain': 'prerouting',
                                'src-address': request.device_ip,
                                'dst-address': ip_range,
                                'action': 'drop',
                                'comment': f'Raw Block {config["name"]} for Device-{request.device_ip.split(".")[-1]}'
                            }
                            result_gen = conn('/ip/firewall/raw/add', **rule_params)
                            list(result_gen)  # Consume generator
                            raw_rules_added += 1
                        else:
                            resource = conn.get_resource('/ip/firewall/raw')
                            resource.add(
                                chain='prerouting',
                                src_address=request.device_ip,
                                dst_address=ip_range,
                                action='drop',
                                comment=f'Raw Block {config["name"]} for Device-{request.device_ip.split(".")[-1]}'
                            )
                            raw_rules_added += 1
                    except Exception as e:
                        error_str = str(e).lower()
                        # اگر duplicate باشد، به عنوان موفقیت در نظر می‌گیریم
                        if 'duplicate' in error_str or 'already' in error_str or 'have such' in error_str:
                            raw_rules_added += 1
                        else:
                            # فقط خطاهای واقعی را اضافه می‌کنیم
                            errors.append(f"Raw rule {ip_range}: {str(e)}")
                
                # 2. Filter Rule با address-list (پشتیبان)
                try:
                    if LIBROUTEROS_AVAILABLE:
                        rule_params = {
                            'chain': 'forward',
                            'src-address': request.device_ip,
                            'dst-address-list': ADDRESS_LIST_NAME,
                            'action': 'drop',
                            'comment': f'Block {config["name"]} for Device-{request.device_ip.split(".")[-1]}'
                        }
                        result_gen = conn('/ip/firewall/filter/add', **rule_params)
                        list(result_gen)
                        firewall_rules_added += 1
                    else:
                        resource = conn.get_resource('/ip/firewall/filter')
                        resource.add(
                            chain='forward',
                            src_address=request.device_ip,
                            dst_address_list=ADDRESS_LIST_NAME,
                            action='drop',
                            comment=f'Block {config["name"]} for Device-{request.device_ip.split(".")[-1]}'
                        )
                        firewall_rules_added += 1
                except Exception as e:
                    error_str = str(e).lower()
                    # اگر duplicate باشد، به عنوان موفقیت در نظر می‌گیریم
                    if 'duplicate' in error_str or 'already' in error_str or 'have such' in error_str:
                        firewall_rules_added += 1
                    else:
                        errors.append(f"Firewall rule: {str(e)}")
            
            return {
                "status": "success",
                "message": f"شبکه اجتماعی {config['name']} به لیست فیلترینگ اضافه شد",
                "social_network": config['name'],
                "added_ips": len(added_ips),
                "raw_rules_added": raw_rules_added,
                "firewall_rules_added": firewall_rules_added,
                "total_rules": raw_rules_added + firewall_rules_added,
                "errors": errors if errors else None
            }
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطا در افزودن فیلترینگ: {str(e)}")


@app.post("/api/social-filtering/remove", tags=["Social Filtering"])
async def remove_social_filtering(request: RemoveSocialFilteringRequest):
    """
    حذف شبکه اجتماعی از لیست فیلترینگ‌ها (رفع فیلتر)
    
    مثال استفاده:
    {
        "connection": {
            "host": "192.168.88.1",
            "username": "admin",
            "password": "admin123",
            "port": 8728,
            "use_ssl": false
        },
        "social_network": "telegram"
    }
    """
    try:
        social_network = request.social_network.lower().strip()
        
        if social_network not in SOCIAL_NETWORKS_CONFIG:
            raise HTTPException(
                status_code=400, 
                detail=f"شبکه اجتماعی '{request.social_network}' پشتیبانی نمی‌شود. شبکه‌های پشتیبانی شده: {', '.join(SOCIAL_NETWORKS_CONFIG.keys())}"
            )
        
        config = SOCIAL_NETWORKS_CONFIG[social_network]
        comment_prefix = config['comment_prefix']
        
        with get_connection(request.connection) as conn:
            removed_entries = 0
            removed_raw_rules = 0
            removed_filter_rules = 0
            errors = []
            
            # 1. حذف از address-list
            try:
                if LIBROUTEROS_AVAILABLE:
                    all_entries = list(conn('/ip/firewall/address-list/print'))
                else:
                    resource = conn.get_resource('/ip/firewall/address-list')
                    all_entries = resource.get()
                
                entries_to_remove = [
                    e for e in all_entries 
                    if e.get('list') == ADDRESS_LIST_NAME 
                    and comment_prefix in e.get('comment', '').lower()
                ]
                
                for entry in entries_to_remove:
                    try:
                        entry_id = entry.get('.id') or entry.get('id', '')
                        if not entry_id:
                            continue
                        
                        if LIBROUTEROS_AVAILABLE:
                            result_gen = conn('/ip/firewall/address-list/remove', **{'.id': entry_id})
                            list(result_gen)
                        else:
                            resource = conn.get_resource('/ip/firewall/address-list')
                            resource.remove(id=entry_id)
                        
                        removed_entries += 1
                    except Exception as e:
                        errors.append(f"Address-list {entry.get('address', 'N/A')}: {str(e)}")
            except Exception as e:
                errors.append(f"خطا در حذف address-list: {str(e)}")
            
            # 2. حذف Raw Rules
            try:
                if LIBROUTEROS_AVAILABLE:
                    all_raw = list(conn('/ip/firewall/raw/print'))
                else:
                    resource = conn.get_resource('/ip/firewall/raw')
                    all_raw = resource.get()
                
                raw_to_remove = [
                    r for r in all_raw
                    if config['name'] in r.get('comment', '')
                ]
                
                for rule in raw_to_remove:
                    try:
                        rule_id = rule.get('.id') or rule.get('id', '')
                        if not rule_id:
                            continue
                        
                        if LIBROUTEROS_AVAILABLE:
                            result_gen = conn('/ip/firewall/raw/remove', **{'.id': rule_id})
                            list(result_gen)
                        else:
                            resource = conn.get_resource('/ip/firewall/raw')
                            resource.remove(id=rule_id)
                        
                        removed_raw_rules += 1
                    except Exception as e:
                        errors.append(f"Raw rule: {str(e)}")
            except Exception as e:
                errors.append(f"خطا در حذف raw rules: {str(e)}")
            
            # 3. حذف Filter Rules
            try:
                if LIBROUTEROS_AVAILABLE:
                    all_filter = list(conn('/ip/firewall/filter/print', chain='forward'))
                else:
                    resource = conn.get_resource('/ip/firewall/filter')
                    all_filter = resource.get(chain='forward')
                
                filter_to_remove = [
                    r for r in all_filter
                    if config['name'] in r.get('comment', '')
                ]
                
                for rule in filter_to_remove:
                    try:
                        rule_id = rule.get('.id') or rule.get('id', '')
                        if not rule_id:
                            continue
                        
                        if LIBROUTEROS_AVAILABLE:
                            result_gen = conn('/ip/firewall/filter/remove', **{'.id': rule_id})
                            list(result_gen)
                        else:
                            resource = conn.get_resource('/ip/firewall/filter')
                            resource.remove(id=rule_id)
                        
                        removed_filter_rules += 1
                    except Exception as e:
                        errors.append(f"Filter rule: {str(e)}")
            except Exception as e:
                errors.append(f"خطا در حذف filter rules: {str(e)}")
            
            return {
                "status": "success",
                "message": f"شبکه اجتماعی {config['name']} از لیست فیلترینگ حذف شد",
                "social_network": config['name'],
                "removed_entries": removed_entries,
                "removed_raw_rules": removed_raw_rules,
                "removed_filter_rules": removed_filter_rules,
                "total_removed": removed_entries + removed_raw_rules + removed_filter_rules,
                "errors": errors if errors else None
            }
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطا در حذف فیلترینگ: {str(e)}")


@app.post("/api/social-filtering/list", tags=["Social Filtering"])
async def list_social_filtering(request: ListSocialFilteringRequest):
    """
    لیست شبکه‌های اجتماعی فیلتر شده
    
    مثال استفاده:
    {
        "connection": {
            "host": "192.168.88.1",
            "username": "admin",
            "password": "admin123",
            "port": 8728,
            "use_ssl": false
        }
    }
    """
    try:
        with get_connection(request.connection) as conn:
            # دریافت تمام entries از address-list
            try:
                if LIBROUTEROS_AVAILABLE:
                    all_entries = list(conn('/ip/firewall/address-list/print'))
                else:
                    resource = conn.get_resource('/ip/firewall/address-list')
                    all_entries = resource.get()
                
                # فیلتر کردن entries مربوط به Blocked-Social
                blocked_entries = [
                    e for e in all_entries 
                    if e.get('list') == ADDRESS_LIST_NAME
                ]
                
                # دسته‌بندی بر اساس شبکه اجتماعی
                social_networks_status = {}
                
                # بررسی Raw Rules
                try:
                    if LIBROUTEROS_AVAILABLE:
                        all_raw = list(conn('/ip/firewall/raw/print'))
                    else:
                        resource = conn.get_resource('/ip/firewall/raw')
                        all_raw = resource.get()
                except:
                    all_raw = []
                
                # بررسی Filter Rules
                try:
                    if LIBROUTEROS_AVAILABLE:
                        all_filter = list(conn('/ip/firewall/filter/print', chain='forward'))
                    else:
                        resource = conn.get_resource('/ip/firewall/filter')
                        all_filter = resource.get(chain='forward')
                except:
                    all_filter = []
                
                for network_key, config in SOCIAL_NETWORKS_CONFIG.items():
                    comment_prefix = config['comment_prefix']
                    
                    # Address-list entries
                    network_entries = [
                        e for e in blocked_entries 
                        if comment_prefix in e.get('comment', '').lower()
                    ]
                    
                    # Raw rules
                    network_raw_rules = [
                        r for r in all_raw
                        if config['name'] in r.get('comment', '')
                    ]
                    
                    # Filter rules
                    network_filter_rules = [
                        r for r in all_filter
                        if config['name'] in r.get('comment', '')
                    ]
                    
                    is_filtered = len(network_entries) > 0 or len(network_raw_rules) > 0 or len(network_filter_rules) > 0
                    
                    social_networks_status[network_key] = {
                        "name": config['name'],
                        "filtered": is_filtered,
                        "address_list_entries": len(network_entries),
                        "raw_rules": len(network_raw_rules),
                        "filter_rules": len(network_filter_rules),
                        "total_rules": len(network_raw_rules) + len(network_filter_rules),
                        "sample_ips": [e.get('address') for e in network_entries[:5]]  # فقط 5 تا اول
                    }
                
                # لیست تمام entries برای جزئیات بیشتر
                all_blocked_ips = [
                    {
                        "address": e.get('address'),
                        "comment": e.get('comment', ''),
                        "list": e.get('list', '')
                    }
                    for e in blocked_entries
                ]
                
                return {
                    "status": "success",
                    "total_entries": len(blocked_entries),
                    "social_networks": social_networks_status,
                    "all_entries": all_blocked_ips[:50]  # فقط 50 تا اول برای جلوگیری از پاسخ بزرگ
                }
                
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"خطا در دریافت لیست: {str(e)}")
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطا: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)