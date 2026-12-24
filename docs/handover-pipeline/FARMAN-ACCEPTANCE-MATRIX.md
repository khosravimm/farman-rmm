# ماتریس پذیرش اجرایی Farman — Release 0a4249a

تاریخ اجرا: 2026-12-25  
مخزن: khosravimm/farman-rmm / main  
Commit: 0a4249a58d3506c8a5410040f6aa096f3caf183f  
Release: farman-0.28.0-rc-0a4249a58d35  
سرور عملیاتی: LAB-RMMZit / lab-farman / Device ID 12

## نتیجه نصب و استقرار

- بسته Release: دوازده فایل از دوازده فایل با SHA256SUMS منطبق؛ SOURCE_COMMIT با Commit مبنا برابر.
- SHA256 فایل install.sh: c2a2354ead79a1526eeebf6f37a5614c7a99310317064db5eaffbdc94e4e7a02
- بکاپ قبل از نصب: /var/backups/farman/pre-upgrade-0a4249a-20261224T220240Z؛ حجم 146MB. pg_restore --list موفق و SQLite integrity_check برابر ok.
- اجرای اول Installer به علت Restart شدن سرویس سرور در میانه Job قطع شد. اجرای مجدد در واحد مستقل systemd انجام شد تا Restart عامل اجرا را قطع نکند.
- واحد farman-rc0a4249a-repair-20261225.service با Result=success و ExecMainStatus=0 خاتمه یافت.
- Journal نصب ثبت می‌کند: Server 0.28.0، MCP 0.3.0 و Ghost Integration 1.2.0 نصب شدند.
- Hash باینری Server، Controller و Ghost Router روی سرور عیناً با Artifactهای Release منطبق است.
- سرویس‌های rmmzit-server و farman-mcp فعال و Enabled هستند؛ تنظیمات OAuth و Credential موجودند؛ نسخه MCP برابر 0.3.0 و Ghost upstream برابر 0.24.8 است.
- Patcher در Journal تکمیل موفق داده و Marker نسخه برابر 0.24.8 است.
- کنسول پس از نصب HTTP 200 و عنوان Sign in · Farman دارد.
- درخواست بدون اعتبارنامه و Bearer نامعتبر هر دو HTTP 401 دریافت کردند؛ فراخوانی‌های احراز‌شده Farman پس از نصب موفق بودند.
- در آخرین فهرست‌گیری پس از نصب، هر ۱۲ دستگاه Online بودند.

## ماتریس هشت سناریوی اجرایی

| سیستم‌عامل | مسیر | Context | میزبان / هویت مشاهده‌شده | شاهد | نتیجه |
|---|---|---|---|---|---|
| Windows | Native | System | Safe-Laptop / NT AUTHORITY\SYSTEM / SID S-1-5-18 | Run 1197، Exit 0، بدون Timeout | PASS |
| Windows | Native | User | Safe-Laptop / SAFE-LAPTOP\mahdi / SID S-1-5-21-326663279-1434768053-92111437-1001 | Run 1200، Exit 0، بدون Timeout | PARTIAL؛ هویت User در OS با Scheduled Task تعاملی اثبات شد؛ Schema فعلی ابزار farman_submit_script پارامترهای execution_context و target_user را منتشر نمی‌کند، بنابراین مسیر API-level هنوز اثبات نشده است. |
| Windows | Ghost | System | Safe-Laptop / NT AUTHORITY\SYSTEM؛ Ghost MCP 0.24.8؛ JSON-RPC 2024-11-05؛ ghost_window(op=list) | Run 1204، Exit 0 | PASS |
| Windows | Ghost | User | Safe-Laptop / SAFE-LAPTOP\mahdi؛ Ghost MCP 0.24.8 در نشست تعاملی | Run 1205، Exit 0 | PASS |
| Linux | Native | System | lab-gitlab / root / UID 0 | Run 1198، Exit 0 | PASS |
| Linux | Native | User | lab-gitlab / gitlab-runner / UID 1003 | Run 1199، Exit 0 | PARTIAL؛ اجرای OS User با runuser اثبات شد؛ Schema فعلی ابزار پارامترهای Native User را منتشر نمی‌کند. |
| Linux | Ghost | System | lab-gitlab / root / UID 0؛ Ghost MCP 0.24.8؛ ghost_shell | Run 1211، Exit 0 | PASS |
| Linux | Ghost | User | lab-gitlab / gitlab-runner / UID 1003؛ Ghost MCP 0.24.8؛ ghost_shell | Run 1212، Exit 0 | PASS |

### تفسیر دقیق نتیجه

شش سناریو با فراخوانی واقعی Native/Ghost و هویت ثبت‌شده PASS شدند. دو سناریوی Native User اجرای واقعی دستور در حساب کاربر مقصد را اثبات کردند، اما به دلیل نبود پارامترهای execution_context و target_user در Schema منتشرشده ابزار farman_submit_script، مسیر end-to-end همان پارامترها از MCP به Controller هنوز اثبات نشده است. این دو مورد PASS کامل API محسوب نمی‌شوند.

## وضعیت مرتبط با T14 و REM

| مورد | وضعیت | توضیح |
|---|---|---|
| T14-02 برند | PASS | عنوان کنسول Sign in · Farman |
| T14-03 Provisioning MCP | PARTIAL | MCP 0.3.0 نصب و فعال؛ Fresh Install مستقل انجام نشده |
| T14-04 اتصال MCP | PASS | ابزارهای Farman پاسخ‌گو و فهرست دستگاه‌ها دریافت شد |
| T14-05 OAuth | PARTIAL | درخواست نامعتبر 401؛ درخواست‌های احراز‌شده موفق؛ آزمون مستقل Logto token expiry/claims کامل نیست |
| T14-06 Native Task | PASS | اجرای واقعی روی Windows و Linux |
| T14-09 / T14-10 Ghost Linux/Windows | PASS | فراخوانی واقعی Ghost MCP روی هر دو سیستم‌عامل |
| T14-12 Patcher | PASS | Journal تکمیل Patcher و Marker نسخه |
| T14-13 ارتقا | PARTIAL | Repair/نصب مجدد همان نسخه 0.28.0 انجام شد؛ Native UI Upgrade از نسخه متفاوت آزمون نشده |
| T14-14 حفظ برند | PASS | کنسول Farman پس از نصب |
| T14-15 حفظ MCP | PASS | سرویس، نسخه، تنظیمات و Credential موجود |
| T14-16 حفظ Ghost | PASS | Patcher و Router/Skill فعال؛ Ghost MCP روی Windows/Linux اجرا شد |
| T14-17 داده/تجهیزات | PARTIAL | ۱۲ دستگاه Online پس از نصب؛ مقایسه کامل Snapshot قبل/بعد و صحت تمام داده‌ها انجام نشده |
| T14-18 Repair هم‌نسخه | PASS | Installer با --repair اجرا و واحد systemd موفق شد |
| T14-19 Restart/Recovery | PARTIAL | بازیابی سرویس و دسترسی MCP بعد از Restart مشاهده شد؛ Recovery صف/Job مستقل هنوز آزمون نشده |
| T14-20 Rollback | OPEN | بکاپ ساختاری معتبر است؛ Restore واقعی انجام نشده |
| T14-21 Artifact/Provenance | PASS | ۱۲/۱۲ SHA256، SOURCE_COMMIT و Hash سه Artifact نصب‌شده منطبق؛ Candidate طبق مجوز مالک unsigned است |
| T14-22 عدم وابستگی AI-LAB | PARTIAL | دریافت از GitHub Release و Ghost Package Bank انجام شد؛ ممیزی کامل وابستگی‌های زمان اجرا باقی است |
| T14-23 عدم مؤلفه موازی | PARTIAL | Controller/DB/Listener جدید ایجاد نشد؛ ممیزی جامع کل سامانه هنوز لازم است |
| T14-24 قابلیت‌های بومی | PARTIAL | هشت سناریو اجرا شدند؛ پوشش تمام قابلیت‌های بومی هنوز کامل نیست |
| REM-03 | DEFERRED_BY_OWNER | بدون تغییر؛ تصمیم مالک درباره امضای توسعه‌ای حفظ شد |
| REM-04 | OPEN | مسیر Native UI Upgrade و حفظ برند هنوز با آزمون واقعی تعیین تکلیف نشده |
| REM-05 | PARTIAL | Installer Repair و بکاپ تأیید شد؛ Restore/Rollback آزمون نشده |
| REM-06 | PARTIAL | MCP 0.3.0 و اتصال عملیاتی تأیید شد؛ API User Context و سازگاری کامل باقی است |
| REM-08 | PARTIAL | Ghost Windows System/User اجرا شد؛ Native User API schema gap باقی است |
| REM-09 | PARTIAL | Patcher اجرا شد؛ Native Scheduler و چهار اسکریپت در چرخه زمان‌بندی هنوز Gate کامل می‌خواهند |
| REM-10 | PASS | Manifest، SHA256SUMS، SOURCE_COMMIT و Hash Artifactها منطبق |
| REM-11 | PARTIAL | رفتار 401 و دسترسی Authenticated مشاهده شد؛ آزمون کامل Logto token validation باقی است |
| REM-12 | PARTIAL | این ماتریس و شواهد به مستندات افزوده شد؛ ممیزی کامل F-12 و Historical separation باقی است |
| REM-13 | PARTIAL | Candidate یکپارچه نصب شده؛ هنوز Release نهایی و Gate T14 نیست |

## موارد باز واقعی

1. انتشار Schema ابزار farman_submit_script باید execution_context و target_user را مطابق Controller در دسترس قرار دهد؛ سپس دو Native User scenario از خود MCP API تکرار شوند.
2. آزمون واقعی Native UI Upgrade برای تعیین تکلیف REM-04 و حفظ برند.
3. Restore آزمایشی بکاپ و اثبات Rollback سازگار با Migration دیتابیس.
4. آزمون مستقل Logto با Token معتبر، منقضی و نامعتبر و ثبت claims/issuer/audience بدون افشای Token.
5. آزمون Native Scheduler، Recovery صف/Job و مقایسه Snapshot کامل دستگاه‌ها/داده‌ها.
6. تکمیل ۲۴ معیار T14؛ تا آن زمان پروژه و Release نهایی COMPLETED اعلام نمی‌شود.

محدوده شواهد: این ماتریس شواهد اجرای واقعی E2 روی دستگاه‌های نام‌برده است. این نتایج به‌تنهایی ادعای E3 یا پذیرش نهایی کل محصول نیستند.
