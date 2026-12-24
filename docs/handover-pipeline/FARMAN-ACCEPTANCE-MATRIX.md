# ماتریس پذیرش اجرایی Farman — Release 0a4249a

تاریخ اجرا: 2026-12-25  
مخزن: khosravimm/farman-rmm / main  
Commit: 0a4249a58d3506c8a5410040f6aa096f3caf183f  
Release: farman-0.28.0-rc-0a4249a58d35  
سرور عملیاتی: Farman Server / farman-server / INTERNAL_DEVICE_ID

## نتیجه نصب و استقرار

- بسته Release: دوازده فایل از دوازده فایل با SHA256SUMS منطبق؛ SOURCE_COMMIT با Commit مبنا برابر.
- SHA256 فایل install.sh: c2a2354ead79a1526eeebf6f37a5614c7a99310317064db5eaffbdc94e4e7a02
- بکاپ قبل از نصب: INTERNAL_BACKUP_LOCATION/pre-upgrade-0a4249a-20261224T220240Z؛ حجم 146MB. pg_restore --list موفق و SQLite integrity_check برابر ok.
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
| Windows | Native | System | Windows Test Workstation / NT AUTHORITY\SYSTEM / SID S-1-5-18 | Run 1197، Exit 0، بدون Timeout | PASS |
| Windows | Native | User | Windows Test Workstation / INTERACTIVE_WINDOWS_USER | Run 1200، Exit 0؛ اجرا با wrapper تحت SYSTEM و Scheduled Task تعاملی | INVALIDATED؛ این Run برای Gate پذیرفته نیست، چون wrapper قبلی کنترل native RMMZit run_as=user را دور می‌زد. در MCP 0.3.1 مسیر به API بومی اصلاح شده و آزمون مجدد پس از استقرار و فعال‌سازی مجاز Scripts-as-User لازم است. |
| Windows | Ghost | System | Windows Test Workstation / NT AUTHORITY\SYSTEM؛ Ghost MCP 0.24.8؛ JSON-RPC 2024-11-05؛ ghost_window(op=list) | Run 1204، Exit 0 | PASS |
| Windows | Ghost | User | Windows Test Workstation / INTERACTIVE_WINDOWS_USER؛ Ghost MCP 0.24.8 در نشست تعاملی | Run 1205، Exit 0 | PASS |
| Linux | Native | System | build-host / root / UID 0 | Run 1198، Exit 0 | PASS |
| Linux | Native | User | build-host / build-service-account | Run 1199، Exit 0 | PASS؛ اجرای واقعی در هویت کاربر مقصد با runuser انجام شد؛ Linux user mode در Farman wrapper اجرا می‌شود و ادعای native RMMZit run_as=user ندارد. |
| Linux | Ghost | System | build-host / root / UID 0؛ Ghost MCP 0.24.8؛ ghost_shell | Run 1211، Exit 0 | PASS |
| Linux | Ghost | User | build-host / build-service-account / UID 1003؛ Ghost MCP 0.24.8؛ ghost_shell | Run 1212، Exit 0 | PASS |

### تفسیر دقیق نتیجه

شش سناریو PASS معتبر باقی می‌مانند. Run 1200 در Windows Native User به‌دلیل استفاده از wrapper تحت SYSTEM از Gate حذف شد؛ هویت فرزند کاربر درست بود، اما RMMZit کنترل native run_as=user را اعمال نکرده بود. در نسخه MCP 0.3.1، Windows User مستقیماً با run_as=user و target_user به API بومی RMMZit ارسال می‌شود؛ Linux User همچنان با runuser اجرا می‌شود. Token عملیاتی قابلیت run_as_user دارد، اما تنظیم امنیتی Scripts-as-User در سمت سرور نیازمند فعال‌سازی با Step-up Administrator است. آزمون نهایی Windows Native User پس از استقرار 0.3.1 و فعال‌شدن این تنظیم انجام خواهد شد.

## وضعیت مرتبط با T14 و REM

| مورد | وضعیت | توضیح |
|---|---|---|
| T14-02 برند | PASS | عنوان کنسول Sign in · Farman |
| T14-03 Provisioning MCP | PARTIAL | MCP 0.3.0 نصب و فعال؛ Fresh Install مستقل انجام نشده |
| T14-04 اتصال MCP | PASS | ابزارهای Farman پاسخ‌گو و فهرست دستگاه‌ها دریافت شد |
| T14-05 OAuth | PARTIAL | درخواست نامعتبر 401؛ درخواست‌های احراز‌شده موفق؛ آزمون مستقل Logto token expiry/claims کامل نیست |
| T14-06 Native Task | PARTIAL | Native System روی Windows/Linux موفق؛ Linux User موفق؛ Windows Native User قبلی invalidated و آزمون API بومی در انتظار MCP 0.3.1 و مجوز Scripts-as-User است |
| T14-08 Scheduler | PARTIAL | ۷۶ زمان‌بندی Native ثبت شده؛ خطاهای Ensure Linux از تلاش IPv6 غیرقابل‌دسترسی و خطاهای Ensure Windows از tools/list غیرضروری در SYSTEM context بود؛ اصلاحات در سورس انجام شده و revalidation باقی است |
| T14-09 / T14-10 Ghost Linux/Windows | PASS | فراخوانی واقعی Ghost MCP روی هر دو سیستم‌عامل؛ active-version و ACL/transport نیز روی Windows تأیید شد |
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
| REM-03 | OWNER_APPROVED_SIMPLE_ED25519_PENDING_SECRET | مالک امضای ساده Ed25519 با relsign را برای RC تأیید کرده؛ secret انتشار FARMAN_RELEASE_KEY هنوز موجود نیست |
| REM-04 | IMPLEMENTED_HOOK_PENDING_SIGNED_NATIVE_UPDATE | Hook حفظ/به‌روزرسانی MCP و Ghost در مسیر package post-install پیاده‌سازی شده؛ Native UI Upgrade امضاشده هنوز به‌دلیل نبود کلید و Candidate signed آزمون نشده |
| REM-05 | PARTIAL | Installer Repair و بکاپ تأیید شد؛ Restore/Rollback آزمون نشده |
| REM-06 | FIXED_IN_SOURCE_PENDING_CI_DEPLOYMENT | Windows User Context به RMMZit run_as=user native منتقل شد؛ Linux از runuser استفاده می‌کند؛ MCP 0.3.1 در انتظار CI و استقرار است |
| REM-08 | PASS_E2 | Ghost Windows/Linux، active-version، transport task و ACLها روی میزبان واقعی بررسی شدند؛ Ghost MCP System/User روی Windows و Linux اجرا شد |
| REM-09 | FIXED_IN_SOURCE_PENDING_SCHEDULE_REVALIDATION | چهار اسکریپت Native و ۷۶ زمان‌بندی ثبت شده‌اند؛ curl IPv4 اجباری و schema probe غیرضروری SYSTEM حذف شده؛ اجرای مجدد زمان‌بندی‌ها پس از انتشار باقی است |
| REM-10 | PARTIAL_E2_PENDING_NEW_RELEASE | Manifest و Hash نسخه قبلی منطبق؛ gitleaks پس از baseline دو false-positive آزمایشی بدون یافته واقعی PASS؛ Candidate جدید هنوز Build نشده |
| REM-11 | PARTIAL | رفتار 401 و دسترسی Authenticated مشاهده شد؛ آزمون کامل Logto token validation باقی است |
| REM-12 | PASS_E2 | F-12 روی README، FARMAN.md، docs، audit و workflowها صفر یافته؛ F-16 هیچ وابستگی build/runtime به audit/runtime-mcp ندارد |
| REM-13 | PARTIAL | Candidate یکپارچه نصب شده؛ هنوز Release نهایی و Gate T14 نیست |

## موارد باز واقعی

1. استقرار MCP 0.3.1 و فعال‌سازی مجاز Scripts-as-User در تنظیمات امنیتی RMMZit با Step-up Administrator؛ سپس آزمون Windows Native User از مسیر واقعی MCP/RMMZit API.
2. آزمون واقعی Native UI Upgrade برای تعیین تکلیف REM-04 و حفظ برند.
3. Restore آزمایشی بکاپ و اثبات Rollback سازگار با Migration دیتابیس.
4. آزمون مستقل Logto با Token معتبر، منقضی و نامعتبر و ثبت claims/issuer/audience بدون افشای Token.
5. اجرای مجدد چهار Native Scheduler پس از اصلاح IPv4 و حذف schema probe؛ آزمون restart/recovery صف/Job و مقایسه Snapshot کامل دستگاه‌ها/داده‌ها.
6. تکمیل ۲۴ معیار T14؛ تا آن زمان پروژه و Release نهایی COMPLETED اعلام نمی‌شود.

## شواهد تکمیلی Ghost Scheduler و شبکه (2026-12-25)

- ثبت چهار اسکریپت Native و ۷۶ زمان‌بندی در پایگاه موجود تأیید شد (Run `1346`).
- OS Tag Sync: ۲۴/۲۴ اجرا موفق؛ Ghost Update Check: ۵/۵ اجرا موفق.
- Ensure Linux: ۲۹۱ اجرا، ۲۷۲ موفق و ۱۹ ناموفق؛ جزئیات خطاها Run `1375`. آزمون مستقیم روی سه میزبان Linux (Runs `1378` تا `1380`) نشان داد HTTPS روی IPv4 با HTTP 200 کار می‌کند، اما IPv6 مسیر قابل‌استفاده ندارد؛ `curl -4` به تمام دانلودهای GitHub raw افزوده شد. اجرای مستقیم Ensure جدید روی هر سه میزبان در Runs `1416` تا `1418` موفق شد.
- Ensure Windows: ۶۲ اجرا، ۴۵ موفق و ۱۷ ناموفق. علت، schema probe غیرضروری Ghost MCP در SYSTEM context بود؛ این probe از اسکریپت زمان‌بندی حذف شد. Tool catalog از مسیر واقعی Ghost MCP جداگانه آزمون می‌شود.
- Windows: active-version برابر 0.24.8، transport task موجود و ACLهای SYSTEM/Administrators/Interactive User بررسی شدند (Run 1324).
- Run 1200 برای Windows Native User از Gate حذف شد؛ این اجرا با wrapper تحت SYSTEM بود، نه native RMMZit run_as=user.
- آزمون زنده restart/recovery سرویس MCP در حین اجرای Job موفق شد؛ Run `1436`، state=`done`، Exit `0`.

محدوده شواهد: این ماتریس شواهد اجرای واقعی E2 روی دستگاه‌های آزمون است. این نتایج به‌تنهایی ادعای E3 یا پذیرش نهایی کل محصول نیستند.
