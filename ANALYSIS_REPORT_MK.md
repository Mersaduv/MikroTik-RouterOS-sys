عالی — می‌رم سراغ یک **راهنمای جامع و قابل اجرا**: چطوری از یک اپ Flutter به **MikroTik RouterOS v6** وصل بشی، چه چیزهایی باید از کاربر بگیری، چه داده‌هایی قابل‌دسترسی‌اند و چه چیزهایی «internal / محرمانه» هستند، نمونه‌‌کدهای عملی، الگوی معماری اپ و نکات امنیتی/عملیاتی.
همه‌چیز قدم‌به‌قدم و قابلِ پیاده‌سازی — بدون پرسش‌های اضافی. در انتها چند مثال عملی با کد Dart/Flutter میذارم.

> **تصویر مرجع (ارسالی شما):** `/mnt/data/8259b18f-3910-4175-a256-c0a186ec58c4.png`

---

# چکیده سریع (یک‌خطی)

در RouterOS v6 روش استاندارد برنامه‌نویسی، **RouterOS API (TCP دودویی، پورت پیش‌فرض 8728 / api-ssl 8729)** هست. در Flutter بهتر است از یک کلاینت موجود (پکیج دارت) یا یک سوکت TCP پایدار استفاده کنی؛ اطلاعاتی مثل IP، پورت، نام کاربری و رمز لازم است؛ برخی داده‌های حساس (پسوردها، کلیدهای شبکه، گواهی‌ها) قابل‌دریافت نیستند مگر خود روتر آن‌ها را افشا کند یا دسترسی مدیریتی کامل داشته باشی.

---

# ۱ — روش‌های دسترسی به RouterOS v6 (کدام روش مناسب اپ ماست)

| روش              |                                  پروتکل/پورت | مزایا                                                            | معایب / یادداشت                                                                      |
| ---------------- | -------------------------------------------: | ---------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| **RouterOS API** | TCP باینری، پورت 8728 (یا 8729 برای api-ssl) | رسمی، سریع، امکان ارسال دستور CLI معادل و گرفتن خروجی ساخت‌یافته | نیاز به فعال‌سازی `api` در /ip service؛ پروتکل باینری (نیاز به کلاینت یا پیاده‌سازی) |
| **API-SSL**      |                        TCP با TLS، پورت 8729 | امن‌تر از api ساده                                               | نیاز به گواهی/پیکربندی TLS                                                           |
| **SSH**          |                                 TCP، پورت 22 | امن، اجرای دستورات CLI؛ استاندارد و ساده‌تر برای برخی کارها      | باید خروجی CLI پارس کنی؛ نه API ساخت‌یافته                                           |
| **Telnet**       |                                 TCP، پورت 23 | ساده‌ترین در متن                                                 | غیراِمن — اصلاً توصیه نمی‌شود                                                        |
| **HTTP(WebFig)** |                         HTTP/HTTPS — واسط وب | فقط برای UI وب؛ *نسخه 6 REST API رسمی ندارد*                     | نه مناسب برای اپ موبایل به‌عنوان API                                                 |

**توصیه کلی:** اگر می‌خواهی عملکرد واقعی و پاسخ آنی (لیست دستگاه‌ها، حذف نشست‌ها، اعمال صف‌ها) داشته باشی، از **RouterOS API** یا **API-SSL** استفاده کن. در صورت عدم دسترسی به `api` یا تمایل به امن‌تر شدن، از **SSH** استفاده کن.

---

# ۲ — چه چیزهایی باید از کاربر در اپ بگیری (ورودی‌های ضروری و اختیاری)

**الزامی (برای هر اتصال):**

1. **آدرس روتر** — IP یا hostname (مثلاً `192.168.88.1` یا `router.example.com`)
2. **روش اتصال** — `api` / `api-ssl` / `ssh` (به کاربر اجازه انتخاب بده یا از تنظیمات شرکت بخوان)
3. **پورت** — اگر پورت پیش‌فرض تغییر کرده باشد (مثلاً 8728/8729/22)
4. **نام کاربری و رمز عبور** — حسابی با دسترسی لازم (معمولاً ادمین یا کاربر محدود با پرمیشن‌های لازم)

**اختیاری اما مهم:**

* **استفاده از TLS/SSL؟** (برای api-ssl) — و در صورت SSL، آیا باید گواهی معتبر بررسی شود یا اجازه گواهی self-signed باشد.
* **روش احراز هویت اضافی**: (مثلاً OTP) — اگر روتر سازمان OTP می‌خواهد، باید UI برای وارد کردن آن بسازی.
* **Timeout / Retries** — تنظیمات شبکه برای اتصالات ناپایدار.
* **NAT / Port forward info** — اگر از بیرون شبکه به روتر وصل می‌شوی، کاربر باید پورت فورواردینگ/VPN را فراهم کند.

**ذخیره‌سازی امن:** هرگونه credential را فقط با کتابخانه‌هایی مثل `flutter_secure_storage` یا Keystore/Keychain ذخیره کن، هرگز در SharedPreferences ساده ذخیره نشود.

---

# ۳ — چه داده‌هایی از MikroTik می‌تونی بخونی (مثال‌ها، دستورات معادل CLI)

RouterOS API معادل دستورات CLI را اجرا می‌کند و خروجی را به صورت مجموعه‌ی جفت key/value برمی‌گرداند. چند مثال کاربردی:

* **لیست کاربران فعال هات‌اسپات**
  CLI: `/ip/hotspot/active/print`
  API: درخواست معادل `/ip/hotspot/active/print` → لیستی با فیلدها: `user`, `address`, `mac-address`, `uptime`, `bytes-in`, `bytes-out`, `.id` و غیره.

* **لیست کاربران تعریف‌شده (hotspot users / ppp secrets)**
  `/ip/hotspot/user/print` یا `/ppp/secret/print` → نام کاربر، بسته مربوطه، تاریخ انقضا (اگر استفاده‌شده)، و غیره.

* **لیست DHCP leases / دستگاه‌های متصل**
  `/ip/dhcp-server/lease/print` → IP, MAC, status.

* **مشاهده ترافیک روی یک اینترفیس**
  `/interface/monitor-traffic interface=ether1 once=yes` → rx/tx بیت‌ها/بایت‌ها.

* **لیست صف‌ها (simple/queue)**
  `/queue/simple/print` → برای محدود کردن پهنای‌باند کاربران/آی‌پی‌ها.

* **حذف نشست کاربر (kick)**
  `/ip/hotspot/active/remove .id=<id>` — حذف فوری نشست کاربر.

* **ایجاد یا ویرایش Queue برای محدودیت سرعت**
  `/queue/simple/add name="limit-<ip>" target=<ip>/32 max-limit=500k/100k` و یا استفاده از `/queue/simple/set` برای تغییر.

**نکته:** خروجی API داده‌هایی مثل پسورد کاربران، pre-shared-keys و private keys را معمولاً برنمی‌گرداند یا فقط با دسترسی ویژه/دیدن تنظیمات قابل‌مشاهده است. فیلدهای `.id` و `.name` و سایر شناسه‌ها برای عملیات تغییر/حذف استفاده می‌شوند.

---

# ۴ — چه چیزهایی «internal / محرمانه» حساب می‌شوند (قابل‌دسترس نیستند یا نباید نمایش دهی)

* **گذرواژه‌ها و secretهای متنی** (پسوردهای PPP/Hotspot) — نمایش واضح آنها در خروجی غیرمعمول است.
* **WPA/WPA2 pre-shared keys** برای وای‌فای (معمولاً فیلد رمزنگاری‌شده یا پنهان است).
* **کلیدها و گواهی‌های خصوصی TLS/SSL**
* **فایل پیکربندی کامل سیستم** ممکن است محدودیت داشته باشد و برخی فیلدهای امنیتی نشان داده نشود.
* **داده‌هایی که با لاگ گذاری محدود شده‌اند** یا توسط admin پنهان شده‌اند.

> نتیجه عملی: هر داده‌ای که در CLI بصورت plain دیده نشود احتمالاً از API هم برنمی‌گردد. برای کارهای مدیریتی (بلاک کردن، قطع اتصال، محدودیت پهنای‌باند) معمولاً فیلدهای لازم در دسترس‌اند ولی نمایش رمزها یا کلیدها خیر.

---

# ۵ — ساختار پیشنهادی اپ Flutter (معماری، لایه‌ها، جریان‌ها)

پیشنهاد: از معماری **feature-driven + service layer + secure storage** استفاده کن:

```
UI (Flutter Widgets / Screens)
  ↕
Bloc / Provider / Riverpod (State Management)
  ↕
MikroTikService (single place to manage connections, login, commands)
  ↕
RouterOS Client (package or raw socket implementation)
  ↕
Storage (flutter_secure_storage for credentials, local db for cache e.g. sembast/sqflite)
```

**ماژول‌ها / صفحات اصلی اپ:**

* صفحه ورود/تنظیمات اتصال (IP, port, user, method)
* داشبورد (کاربر متصل، مصرف، مانیتور)
* لیست دستگاه‌ها / نشسته‌ها (kick / block)
* بسته‌ها و خرید/اعمال بسته (در صورت وجود backend شرکت)
* مدیریت صف‌ها (limit user, create/edit queue)
* صفحه لاگ و پشتیبانی (ارسال درخواست، مشاهده لاگ‌ها در صورت نیاز)

**اتصالات در پس‌زمینه:**

* برای داده‌های زنده: یا اتصال دائمی TCP به API را نگه‌دار (persistent socket + listener) یا poll (هر X ثانیه) — هر دو روش خوب‌اند اما persistent کمتر latency دارد و به realtime نزدیک‌تر است. حواست باشه مصرف باتری و قطع/کانکت مجدد را مدیریت کنی.

---

# ۶ — پیاده‌سازی: گزینه‌ها در Flutter و پکیج‌های پیشنهادی

1. **استفاده از پکیج دارت آماده**
   اگر پکیج معتبری روی pub.dev باشد (مثلاً `router_os_client` یا نام‌های مشابه)، از آن استفاده کن چون پیاده‌سازی پروتکل باینری API را برایت حل می‌کند.

   * مزایا: سریع، خطاهای پروتکل را مدیریت کرده، نمونه کد و توابع آماده دارد.
   * معایب: ممکن است آخرین قابلیت‌ها را نداشته باشد؛ بررسی compatibility لازم است.

2. **استفاده از Socket مستقیم (dart:io)**

   * باز کردن `Socket.connect(host, port)`
   * پیاده‌سازی handshake و encoding/decoding جملات (sentence/words) براساس پروتکل RouterOS API
   * پیچیده‌تر اما کامل در کنترل.

3. **استفاده از SSH**

   * پکیج‌هایی مثل `ssh` یا `dartssh` (یا native bridges) برای باز کردن SSH و اجرای دستورات CLI
   * خروجی CLI را parse کن (نیاز به parse متن دارد).

4. **Poll vs Persistent**

   * Persistent: نگه داشتن connection و subscribe-like behavior (مناسب برای realtime).
   * Polling: هر N ثانیه GET … ساده‌تر اما overhead شبکه و تاخیر دارد.

---

# ۷ — مثال عملی — کد نمونه با پکیج فرضی (روشی امن و ساده)

> مثال زیر یک نمونه‌ی عملی و خوانا است که نشان می‌دهد چگونه در Flutter با یک کلاینت RouterOS وصل شویم، لیست active hotspot را بگیریم، و یک کاربر را Kick کنیم. این کد فرض می‌کند پکیجی شبیه `router_os_client` وجود دارد که متدهای `login`, `talk`, `close` را فراهم می‌کند. (اگر پکیج نام متفاوت داشت، روش مشابه خواهد بود.)

```dart
// file: services/mikrotik_service.dart
import 'package:flutter/foundation.dart';
import 'package:router_os_client/router_os_client.dart'; // فرضی
import 'package:flutter_secure_storage/flutter_secure_storage.dart';

class MikroTikService {
  final _secureStorage = FlutterSecureStorage();

  RouterOSClient? _client;
  final String host;
  final int port;
  final bool useSsl;

  MikroTikService({
    required this.host,
    this.port = 8728,
    this.useSsl = false,
  });

  Future<bool> login(String username, String password) async {
    _client = RouterOSClient(address: host, user: username, password: password, useSsl: useSsl, port: port);
    final ok = await _client!.login();
    if (ok) {
      // اختیاری: ذخیره امن credential
      await _secureStorage.write(key: 'mikrotik_user', value: username);
      await _secureStorage.write(key: 'mikrotik_pass', value: password);
    }
    return ok;
  }

  Future<List<Map<String, dynamic>>> getHotspotActive() async {
    if (_client == null) throw Exception('Not connected');
    final result = await _client!.talk(['/ip/hotspot/active/print']);
    // result ممکنه List<Map<String,String>> باشه؛ تبدیل به dynamic
    return result.map((e) => Map<String, dynamic>.from(e)).toList();
  }

  Future<bool> kickHotspotUserById(String id) async {
    if (_client == null) throw Exception('Not connected');
    // سه راه: remove by .id یا find by user و سپس remove
    final resp = await _client!.talk(['/ip/hotspot/active/remove', '=numbers=$id']);
    // بررسی نتیجه برگرداند (بسته به پکیج)
    return resp.isNotEmpty; // این خط بسته به پکیج واقعیتا متفاوت است
  }

  void close() {
    _client?.close();
    _client = null;
  }
}
```

**نحوه استفاده در UI (مثال ساده):**

```dart
final service = MikroTikService(host: '192.168.88.1');
final ok = await service.login('admin', 'mypassword');
if (!ok) showError('خطا در لاگین');
final actives = await service.getHotspotActive();
// نمایش در لیست و دکمه Kick برای هر ردیف:
await service.kickHotspotUserById(actives[i]['.id']);
```

---

# ۸ — راهنمایی دقیق‌تر برای عملیات رایج (دستورات و پارامترها)

* **خواندن لیست Active Hotspot:**
  `/ip/hotspot/active/print` → فیلدهای معمول: `.id`, `user`, `address`, `mac-address`, `uptime`, `bytes-in`, `bytes-out`.

* **قطع اتصال کاربر (Kick):**

  1. ابتدا با `print` شناسه (`.id` یا `numbers`) را بگیر.
  2. سپس `remove`:

  ```
  /ip/hotspot/active/remove numbers=<.id>
  ```

  یا

  ```
  /ip/hotspot/active/remove .id=<.id>
  ```

* **مسدود کردن آی‌پی یا MAC**

  * موقت: اضافه کردن یک قانون فایروال `drop` برای IP/MAC موردنظر:

    ```
    /ip/firewall/filter/add chain=input src-address=<ip> action=drop
    ```
  * برای Hotspot: استفاده از `ip/hotspot/ip-binding/add` با type=blocked (بسته به نسخه و تنظیمات Hotspot).

* **تنظیم / ویرایش Simple Queue (محدودیت سرعت):**

  * اضافه:

    ```
    /queue/simple/add name="limit-192.168.88.100" target=192.168.88.100/32 max-limit=512k/128k
    ```
  * ویرایش:

    ```
    /queue/simple/set numbers=<.id> max-limit=256k/64k
    ```

---

# ۹ — پیام‌ها، فرمت‌ها و نمونه خروجی (نمونه واقعی پاسخ API)

API معمولاً لیستی از Mapها باز می‌گرداند. مثلاً نتیجه `/ip/hotspot/active/print` ممکن است شبیه این باشد (نمونه‌ی ساختگی):

```json
[
  {
    ".id": "*1",
    "user": "reza",
    "address": "192.168.88.101",
    "mac-address": "AA:BB:CC:11:22:33",
    "uptime": "1d12:34:00",
    "bytes-in": "12345678",
    "bytes-out": "8765432"
  },
  ...
]
```

در کد Dart این را به `List<Map<String,String>>` یا `List<Map<String,dynamic>>` تبدیل و در UI نمایش بده.

---

# ۱۰ — نکات امنیتی و عملیاتی (باید رعایت کنی)

1. **هیچ‌وقت اعتبارنامه را در cleartext ذخیره نکن.** از `flutter_secure_storage` استفاده کن.
2. **از api-ssl یا SSH استفاده کن** تا credentials و ترافیک رمزنگاری شود. اگر از api معمولی استفاده می‌کنی، آن را فقط در شبکه داخلی مجاز کن.
3. **محدودیت پرمیشن:** برای اپ یک کاربر با کمترین پرمیشن ممکن بساز و از آن استفاده کن (least privilege).
4. **Logging:** لاگ‌های حاوی credential را در کلاینت و سرور ذخیره نکن.
5. **Timeout و Retry:** برای هر تماس شبکه timeout تنظیم کن و سیاست retry کنترل شده داشته باش.
6. **Rate limiting:** اگر polling انجام می‌دهی، poll interval را معقول نگه دار (مثلاً 5–15 ثانیه برای داشبورد؛ نه کمتر).
7. **Audit trail:** برای عملیات حساس (kick user, change queue) لاگ عملیاتی در سرور نگهدار تا audit داشته باشی.
8. **NAT/Firewall:** اگر اپ از بیرون شبکه به روتر وصل می‌شود، پورت API را به اینترنت باز نکن؛ از VPN یا reverse proxy امن استفاده کن.

---

# ۱۱ — خطاها و روش‌های مدیریت خطا (Practical)

* **خطای لاگین (unauthorized):** پیام واضح به کاربر و پیشنهاد بررسی نام‌کاربری/رمز و reachability روتر.
* **اتصال ریخته (socket closed):** سعی reconnect با backoff نمایی (مثلاً 1s, 2s, 4s).
* **Timeout:** اگر پاسخ نگرفتید، اتصال را بَران و دوباره لاگین کن (در پروتکل‌ها معمولاً session expire می‌شود).
* **پارینگ خروجی:** اگر داده غیرمنتظره باشد، fallback به نمایش خطا و log برای debug.

---

# ۱۲ — سناریوهای عملی + مثال جریان کامل (use-cases)

### مثال ۱ — نمایش لیست دستگاه‌های متصل و امکان Kick

1. کاربر لاگین می‌کند (IP, port, username, password, api-ssl?).
2. اپ `MikroTikService.login()` را اجرا می‌کند و یک اتصال persistent TCP برقرار می‌کند.
3. اپ با `talk(['/ip/hotspot/active/print'])` فهرست را می‌گیرد و در لیست UI نمایش می‌دهد.
4. کاربر روی دکمه Kick کلیک می‌کند → اپ `talk(['/ip/hotspot/active/remove', '=numbers=<id>'])` اجرا می‌کند.
5. اپ نتیجه را بررسی می‌کند و لیست را refresh می‌نماید.

### مثال 2 — اعمال محدودیت سرعت برای یک IP

1. UI دریافت IP هدف (از لیست دستگاه‌ها یا ورودی دستی)
2. `talk(['/queue/simple/add', '=name=limit-<ip>', '=target=<ip>/32', '=max-limit=512k/128k'])`
3. پاسخ را چک کن و در UI نمایش وضعیت موفق/ناموفق.

---

# ۱۳ — نکاتی درباره پیاده‌سازی پروتکل API (اگر بخواهی خودت low-level بنویسی)

* **RouterOS API** یک پروتکل جملاتی (sentence/word) است: هر "کلمه" با طول (length) شروع می‌شود (طول با یک scheme متغیر/varint کدگذاری می‌شود) سپس متن آن کلمه می‌آید. جمله‌ها با یک کلمه خالی `''` خاتمه می‌یابند. (اگر می‌خواهی low-level پیاده‌سازی کنی باید این length-encoding را پیاده کنی — استفاده از کلاینت آماده بسیار توصیه می‌شود).
* بعد از login (که شامل چک کردن challenge و ارسال hashed password می‌تواند باشد بسته به API) می‌توان دستورات را ارسال و نتایج را خواند.
* برای این سطح از جزئیات، بهتر است از کتابخانه‌های آماده استفاده یا از نمونه‌ کدهای رسمی/جامعه بهره بگیری.

---

# ۱۴ — پیشنهاد پیاده‌سازی مرحله‌ای (Roadmap ساده برای توسعه)

1. **پروتوتایپ محلی**: اپ در شبکه محلی با routerIP:8728 وصل و `print`/`remove` تست شود.
2. **امن‌سازی**: api-ssl یا SSH را فعال کن و اپ را برای استفاده از SSL/SSH آماده کن.
3. **UI/UX**: صفحات نمایش active users، details، action button (kick/block) و صفحه تنظیمات.
4. **ذخیره امن credential** و تست reconnect/retry.
5. **عملیاتی**: اضافه کردن features مثل queue management، traffic graphs (با polling یا interval).
6. **نشر**: قبل از انتشار، security review و least-privilege user را اعمال کن.

---

# ۱۵ — منابع و اسناد (برای مطالعه بیشتر)

* **MikroTik RouterOS API documentation / Wiki** — (مستندات رسمی و مثال‌های API برای نسخه 6) — در داک رسمی میکروتیک نمونه‌های API و دستورات CLI را ببین.
* **پکیج‌های Dart/Flutter**: در `pub.dev` به دنبال `router os`, `mikrotik`, `routeros` بگرد و بسته‌ای را که maintenance به‌روز دارد انتخاب کن.
  (من اینجا لینک‌های دقیق نیاوردم چون در این مرحله لازم به جستجوی زنده است؛ اما اگر می‌خواهی من مستقیم برایت پکیج‌های قابل استفاده و لینک مستندات رسمی را جستجو کنم و با citation بفرستم، بگو تا جستجو انجام بدم.)

---

# ۱۶ — پیوست: checklist عملی برای پیاده‌سازی سریع (تو اپ)

* [x] صفحه تنظیمات اتصال: host, port, method, username, password (ذخیره امن)
* [x] سرویس `MikroTikService` با متدهای login, getHotspotActive, kickUser, addQueue, setQueue
* [x] UI لیست active users با refresh و pull-to-refresh
* [x] اتصال امن (api-ssl یا SSH) تست‌شده
* [x] Retry & backoff logic برای قطع ارتباط
* [x] Logging minimal + audit برای عملیات حساس
* [x] تست load (چند کاربر همزمان) و limit polling frequency

---


قبل از اینکه لیست بدهم **یک نکته خیلی مهم** را باید روشن کنم—چون اگر روشن نکنم کل درخواست اشتباه می‌شود:

---

# ❗ حقیقت مهم درباره MikroTik RouterOS v6 و Postman

### **در RouterOS نسخه ۶ هیچ REST API وجود ندارد.**

یعنی:

* **هیچ Endpoint مثل /ip/hotspot/... یا /dhcp/... برای HTTP وجود ندارد**
* **هیچ URL وجود ندارد که Postman بتواند به آن درخواست بزند**
* **API نسخه ۶ فقط Binary API روی پورت 8728 است (TCP Socket)**
  و Postman نمی‌تواند با پروتکل Binary صحبت کند.

👉 بنابراین **با Postman فقط نسخه ۷ را می‌توان تست کرد** چون در نسخه ۷ یک **REST API واقعی** اضافه شده است.

---

# ✅ راه‌حل برای تست با Postman

برای نسخه ۶ فقط دو روش دارید:

### **روش ۱ ـ استفاده از API Gateway روی روتر**

اگر روتر شما «API gateway» یا «Web backend» فعال کرده باشد، مثلاً ISP شما (Hindukush Bridge) یک وب‌سرور میانی دارد که اطلاعات را از روتر می‌گیرد و خروجی JSON می‌دهد.
**این Web API متعلق به خود ISP است، نه میکروتیک.**

🔹 **نتیجه:** این API ها فقط توسط شرکت هندوکش ساخته شده‌اند و از خود MikroTik نیستند.

پس اگر ISP شما چنین API داده:

* باید **URL** بدهند
* باید **Token/Auth** بدهند
  فقط در آن صورت می‌توان با Postman تست کرد.

### **روش ۲ ـ اگر RouterOS شما v7 باشد → REST API دارد**

اما **شما گفتی نسخه ۶**.
پس Postman = ❌

---

# ⭐ حالا: APIهای واقعی RouterOS v6 (Binary API)

در ادامه **همه سرویس‌های اصلی API v6** را می‌گذارم، همراه با نمونه خروجی **تغییر داده شده به فرمت JSON** (برای اینکه بتوانی در Flutter استفاده کنی).

**توجه:** خروجی واقعی JSON نیست؛ API به صورت خطوط باینری نمونه‌ای مثل این برمی‌گرداند:

```
!re
=.id=*1
=name=admin
=address=192.168.88.1
```

من اما برای فهم بهتر JSON نسخه کرده‌ام.

---

# 📌 ۱. Active Hotspot Users

API Command:

```
/ip/hotspot/active/print
```

نمونه خروجی JSON (ساختگی اما مطابق واقعیت):

```json
[
  {
    "id": "*A1",
    "user": "test1",
    "address": "192.168.88.10",
    "mac-address": "AA:BB:CC:DD:EE:FF",
    "uptime": "05:21:10",
    "bytes-in": "10485760",
    "bytes-out": "5242880",
    "login-by": "http-chap"
  }
]
```

---

# 📌 ۲. Hotspot Users

```
/ip/hotspot/user/print
```

```json
[
  {
    "id": "*3",
    "name": "ali",
    "profile": "default",
    "limit-bytes-total": "10000000000",
    "comment": "VIP"
  }
]
```

---

# 📌 ۳. PPP (PPPoE) Active Users

```
/ppp/active/print
```

```json
[
  {
    "id": "*1",
    "name": "ppp-user",
    "service": "pppoe",
    "address": "10.0.0.12",
    "uptime": "01:32:55",
    "caller-id": "AA:BB:CC:DD:EE:11"
  }
]
```

---

# 📌 ۴. DHCP Leases

```
/ip/dhcp-server/lease/print
```

```json
[
  {
    "id": "*7",
    "address": "192.168.88.20",
    "mac-address": "AA:BB:CC:11:22:33",
    "host-name": "Samsung-A52",
    "status": "bound"
  }
]
```

---

# 📌 ۵. Simple Queues

```
/queue/simple/print
```

```json
[
  {
    "id": "*10",
    "name": "UserSpeed",
    "target": "192.168.88.10",
    "max-limit": "5M/5M",
    "bytes": "1073741824"
  }
]
```

---

# 📌 ۶. Interface Status

```
/interface/print
```

```json
[
  {
    "id": "*4",
    "name": "ether1",
    "type": "ether",
    "running": "true",
    "disabled": "false",
    "mac-address": "00:11:22:33:44:55"
  }
]
```

---

# 📌 ۷. System Resources

```
/system/resource/print
```

```json
[
  {
    "uptime": "2d 03:11:55",
    "version": "6.48.6",
    "cpu-load": "17",
    "free-memory": "128MiB",
    "free-hdd-space": "400MiB"
  }
]
```

---

# 📌 ۸. System Identity

```
/system/identity/print
```

```json
[
  {
    "name": "MikroTik-Office"
  }
]
```

---

# 📌 ۹. Wireless Registration Table

```
/interface/wireless/registration-table/print
```

```json
[
  {
    "id": "*2",
    "mac-address": "AA:BB:11:22:33:44",
    "rx-rate": "150Mbps",
    "tx-rate": "144Mbps",
    "signal-strength": "-63"
  }
]
```

---

# 📌 ۱۰. Logs

```
/log/print
```

```json
[
  {
    "time": "feb/01 12:10:23",
    "topics": "system,info",
    "message": "router rebooted"
  }
]
```

--