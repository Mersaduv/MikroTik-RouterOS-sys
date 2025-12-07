این لیست را برایت کاملاً هدفمند ساختم تا فقط چیزهایی را بخوانی که اپ شما استفاده می‌کند.

 ۱. RouterOS API (بخش مهم‌ترین موضوع پروژه تو)

باید دقیقاً بفهمی:

API چی هست

چطور command می‌فرستیم

key=value چیست

جواب روتر چطور برمی‌گردد (frame / encoding)

login چطور انجام می‌شود

چطور در Flutter از mikrotik_api استفاده می‌کنیم

این مهم‌ترین بخش پروژه‌ات هست.

 ۲. Hotspot و User Manager (برای مدیریت مشترک)

شرکت‌های ISP افغانی معمولاً اینترنت را با یکی از این دو می‌دهند:

✔ Hotspot User
✔ PPPoE User
یا هر دو

باید فقط:

add user

print user

disable/enable user

دیدن مصرف (uptime, bytes)

تغییر rate-limit

را یاد بگیری.

 ۳. Queue ساده (برای مدیریت سرعت کاربران)

APIهایی که باید بشناسی:

/queue/simple/print

/queue/simple/add

/queue/simple/set

با این‌ها می‌توانی سرعت کاربر را از اپ تغییر دهی.

 ۴. DHCP Leases

برای اینکه بفهمی:

کاربر چه IP گرفته

کی وصل است

MAC چیست

API:

/ip/dhcp-server/lease/print

 ۵. Interface Traffic

برای نشان دادن مصرف لحظه‌ای:

API:

/interface/monitor-traffic


این برای نمودار real-time استفاده می‌شود.

 ۶. Firewall Basics (خیلی مهم برای پروژه تو)

فقط همین‌ها لازم داری:

drop کردن یک IP

block کردن کاربر

رفع بلاک

APIها:

/ip/firewall/filter/add
/ip/firewall/filter/remove

 ۷. IP Binding در Hotspot

اگر اپ ISP اجازه می‌دهد:

یک دستگاه همیشه وصل بماند

بدون login کار کند

API:

/ip/hotspot/ip-binding/print
/add
/set

 ۸. RouterOS Identity و System Info

برای نمایش اطلاعات روی اپ:

/system/identity/print

/system/resource/print

/system/clock/print

 ۹. Profile و Rate-Limit در Hotspot

برای تنظیم سرعت از طریق پروفایل:

/ip/hotspot/user/profile/print

/ip/hotspot/user/set

 ۱۰. Address List

برای بلاک و اجازه دادن گروهی:

API:

/ip/firewall/address-list/add
/ip/firewall/address-list/print
