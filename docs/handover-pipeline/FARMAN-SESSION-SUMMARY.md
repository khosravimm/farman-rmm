# FARMAN — جمع‌بندی نشست تکمیل کارهای Freecode

زمان: 2026-12-25  
مخزن مرجع: khosravimm/farman-rmm / main  
Commit مبنا: 0a4249a58d3506c8a5410040f6aa096f3caf183f  
Release: farman-0.28.0-rc-0a4249a58d35

## کارهای انجام‌شده

1. بسته Release روی Build Host با ۱۲/۱۲ Checksum و SOURCE_COMMIT منطبق تأیید شد.
2. بکاپ قبل از نصب از PostgreSQL، تنظیمات، باینری، State DB و مؤلفه‌ها موجود است. pg_restore --list موفق، SQLite integrity_check=ok و حجم بکاپ 146MB است.
3. Installer رسمی با گزینه‌های --farman-release farman-0.28.0-rc-0a4249a58d35، --allow-unsigned-candidate، --repair، --with-mcp و --no-auto-updates اجرا شد. برای جلوگیری از قطع‌شدن فرآیند با Restart سرویس، اجرای نهایی در واحد مستقل systemd انجام شد. نتیجه واحد success و Exit 0 است.
4. Journal نصب، Server 0.28.0، MCP 0.3.0 و Ghost Integration 1.2.0 را تأیید می‌کند. سرویس‌های rmmzit-server و farman-mcp active و enabled هستند.
5. Hash باینری Server، Controller و Ghost Router روی سرور با Artifactهای Release دقیقاً یکسان است.
6. Patcher با Ghost upstream 0.24.8 کامل شد؛ Marker نسخه و Skill بررسی شدند.
7. کنسول پس از نصب HTTP 200 و عنوان Sign in · Farman دارد.
8. endpoint بدون اعتبارنامه و Bearer نامعتبر 401 می‌دهد؛ فراخوانی‌های احراز‌شده Farman موفق‌اند.
9. هر ۱۲ دستگاه در آخرین فهرست‌گیری Online بودند.
10. هر هشت سناریوی Windows/Linux × Native/Ghost × System/User اجرا شدند؛ جزئیات و Run IDها در FARMAN-ACCEPTANCE-MATRIX.md ثبت شده‌اند.

## نتیجه واقعی

- نصب Candidate و Repair عملیاتی: انجام شد.
- شش سناریوی پذیرش: PASS.
- دو سناریوی Native User: اجرای واقعی با هویت کاربر مقصد PASS در سطح سیستم‌عامل، اما مسیر API از MCP به Controller به علت نبود پارامترهای execution_context و target_user در Schema منتشرشده ابزار، هنوز پذیرش کامل نشده است.
- T14: PARTIAL؛ Gate نهایی بسته نشده است.
- T15: این مستندات ایجاد/به‌روزرسانی شدند؛ خاتمه نهایی پس از بستن موارد باز.

## موارد باز

- اصلاح Schema منتشرشده farman_submit_script و اجرای مجدد Native User از مسیر واقعی MCP.
- آزمون Native UI Upgrade و حفظ برند (REM-04).
- Restore/rollback واقعی بکاپ.
- آزمون کامل Logto/OAuth و انقضا/اعتبار Token.
- Scheduler، Job Recovery، Snapshot مقایسه‌ای داده‌ها و تکمیل ۲۴ معیار T14.

تصمیم‌های مالک: REM-03 در وضعیت تعویق مصوب باقی می‌ماند؛ کلید اختصاصی/زیرساخت امضای پیچیده ایجاد نشده؛ نصب unsigned-candidate با انتخاب صریح انجام شد. هیچ Controller، DB، Listener یا معماری موازی ایجاد نشده است.

هیچ ادعای COMPLETED یا Release نهایی ثبت نشده است.


## ادامه اجرا و اصلاحات تسک دوم — 2026-12-25

- **Current source HEAD:** `161c72f97f3cb5410bdffe8c00e626cdb134adb2` در GitHub `main`؛ نسخه عملیاتی هنوز همان Candidate قبلی است.
- **Source components:** Farman MCP `0.3.1` و Ghost Integration `1.2.1`.

### اصلاحات سورس

- MCP به 0.3.1 ارتقا یافت. Windows User Context دیگر با wrapper تحت SYSTEM اجرا نمی‌شود و به API بومی RMMZit با `run_as=user` و `target_user` سپرده شده است؛ بنابراین سیاست امنیتی و Audit خود RMMZit اعمال می‌شود. Linux همچنان با `runuser` اجرا می‌شود.
- سازگاری Jobهای صف قدیمی حفظ شد و rollback نصب MCP اکنون Skill بومی Farman را نیز بازمی‌گرداند.
- برای Native UI Upgrade، آرشیو MCP در بسته DEB/RPM و Hook نصب موجود در چرخه package در نظر گرفته شد؛ آزمون کامل Native UI Update امضاشده هنوز به کلید Ed25519 نیاز دارد.
- دانلود Ghost روی Linux و Windows به IPv4 محدود شد، چون IPv4 موفق و IPv6 غیرقابل‌دسترسی بود. بررسی `tools/list` از اسکریپت‌های زمان‌بندی‌شده SYSTEM حذف شد؛ این بررسی برای ensure کردن نصب ضروری نبود.

### شواهد اجرایی جدید

- چهار اسکریپت Ghost Native و ۷۶ زمان‌بندی در پایگاه موجود ثبت شدند (Run `1346`).
- OS Tag Sync: ۲۴/۲۴ موفق؛ Ghost Update Check: ۵/۵ موفق.
- Ensure Linux: ۲۹۱ اجرا، ۲۷۲ موفق، ۱۹ ناموفق؛ علت IPv6 در Run `1375` بررسی و در Runs `1378` تا `1380` با IPv4 تأیید شد؛ اصلاح در سورس انجام شد.
- Ensure Windows: ۶۲ اجرا، ۴۵ موفق، ۱۷ ناموفق؛ علت schema probe غیرضروری در SYSTEM context شناسایی و از سورس حذف شد؛ آزمون شبکه IPv4/IPv6 در Runs `1381` و `1382` انجام شد.
- آزمون Windows transport: active-version، Scheduled Task و ACLها بررسی شدند.
- اسکن F-12 روی سطح عمومی مستندات و workflowها صفر یافته؛ F-16 هیچ وابستگی build/runtime به `audit/runtime-mcp` نشان نداد.
- آزمون‌های F-12: چهار مورد موفق؛ Ghost integration: چهار مورد موفق و یک مورد به علت نبود وابستگی اختیاری MCP در محیط محلی Skip شد. Race detector در CI یک race در cleanup تست `TestSlowDatabaseKeepsChannel` پیدا کرد؛ اصلاح test-only انجام شد و CI جدید در حال اجراست.
- Ensure جدید Ghost مستقیماً روی سه Linux و دو Windows موفق اجرا شد (Runs `1416`، `1417`، `1418`، `1427`، `1430`).
- آزمون زنده restart سرویس MCP در حین اجرای Job موفق بود؛ پس از Restart سرویس فعال و Job با state=`done` و Exit `0` بازیابی شد (Run `1436`).

### وضعیت باز

- CI و انتشار Candidate جدید شامل MCP 0.3.1 و اصلاحات Ghost.
- نصب Candidate جدید و آزمون مجدد چهار زمان‌بندی Ghost.
- آزمون restart/recovery صف در محیط زنده.
- Windows Native User پس از استقرار 0.3.1 و فعال‌سازی مجاز Scripts-as-User با Step-up Administrator.
- کلید ساده Ed25519 در GitHub Actions Secret `FARMAN_RELEASE_KEY` موجود نیست؛ بنابراین Native UI Update امضاشده هنوز قابل پذیرش نیست. تصمیم مالک برای استفاده از امضای ساده Ed25519 حفظ شده است.
- Restore واقعی بکاپ و تکمیل ۲۴ معیار T14.

این وضعیت هنوز به معنی اتمام پروژه نیست.

---

## وضعیت نهایی Release c556a02 و خاتمه پروژه — 2026-12-25

- **Release عملیاتی نهایی:** `farman-0.28.0-rc-c556a0284f64` از Commit `c556a0284f6446ff94afaab5f0d842cf90ef3a35` (شاخه `main` مخزن `khosravimm/farman-rmm`).
- **CI احرازشده:** Farman build `51743265998`، Security `51743266022`، Ghost package bank sync `51743289214` — همگی موفق.
- **استقرار عملیاتی:** اجرای `install.sh --farman-release farman-0.28.0-rc-c556a0284f64 --allow-unsigned-candidate --with-mcp --repair` در واحد مستقل systemd روی سرور عملیاتی (Farman Server) با `Result=success` و `Exit 0`. تلاش اول با تگ قدیمی‌تر به‌اشتباه انجام و سپس با Release صحیح جایگزین شد؛ هر دو با بکاپ کامل بودند و داده‌ای از دست نرفت (ثبت شفاف در ماتریس).
- **نسخه‌های مستقر:** سرور `0.28.0`، MCP `0.3.1`، مؤلفه Ghost `1.2.1` (upstream `0.24.8`). `Source commit` در مشخصات مؤلفه برابر Commit نهایی است. SHA256 بسته نصب، باینری سرور و کنترل‌کننده MCP ثبت و در ماتریس پذیرش درج شد.
- **بکاپ و بازیابی:** بکاپ‌های کامل PostgreSQL/SQLite/باینری/کانفیگ پیش از هر ارتقا موجودند. Restore واقعی از یک بکاپ در PostgreSQL موقت با شمارش منطبق تأیید و سپس حذف شد.
- **داده‌ها پس از ارتقا:** ۱۲ دستگاه (۱۲/۱۲ Online)، ۱ کاربر با TOTP فعال، ۴ اسکریپت Native، ۷۶ زمان‌بندی، ۸ تنظیم؛ هش فهرست دستگاه‌ها پیش و پس از ارتقا یکسان؛ `security` و `server_updates` حفظ شدند.

### شواهد کلیدی T14

- **Scripts-as-User / Native User:** از مسیر واقعی MCP با `execution_context=user` و `target_user`: Job `4495a662-484b-4456-865b-37d4ca81f50b` / Task `1633` / Run `1568`، Exit 0، هویت `INTERACTIVE_WINDOWS_USER`، `session=2`، `admin=False`.
- **Restart Recovery:** دو Job وابسته روی control plane؛ پس از `systemctl restart farman-mcp` هر دو `done` شدند (Task `1631`/`1632`، Run `1566`/`1567`، Exit 0).
- **OAuth / Logto:** کلاینت/نقش موقت M2M ساخته و پس از آزمون حذف شد. توکن واقعی `client_credentials` با claims معتبر (iss/aud/scope/exp) پذیرفته شد؛ `initialize` 200 با `Farman 1.30.0` و `tools/list` با ۱۰۴ ابزار؛ بدون توکن/نامعتبر/بدون scope → 401.
- **Scheduler و Ghost پس از ارتقا:** `Farman OS Tag Sync` — Job `#124` / Run `1569` در 07:30 UTC با Exit 0 (Audit `3982`/`3983`)؛ Patcher اجرا و Router/Skills به‌روزرسانی شد؛ Ensure Linux/Windows پس از ارتقا (07:45 UTC): Jobهای `#125`/`#126` و Runs `1570`–`1581` همگی Exit `0` (Audit `3985`–`3998`).
- **پاک‌سازی:** کلاینت/نقش موقت Logto، فایل state آزمون، listener موقت و rule فایروال موقت روی هاست legacy حذف شدند.

### محدودیت‌های ثبت‌شده (شفافیت شواهد)

1. T14-01: نصب رسمی از Release روی سرور عملیاتی با بکاپ/کنترل یکپارچگی انجام شد؛ تکرار مستقل روی VM تمیز انجام نشد.
2. T14-05: انقضای واقعی ۳۶۰۰ثانیه‌ای با انتظار زمانی آزمون نشد؛ اعمال `exp` در verifier بررسی شد.
3. T14-20: Restore واقعی تأیید شد؛ Rollback کامل و مخرب روی سرویس عملیاتی اجرا نشد.
4. REM-04: آزمون Native UI Upgrade امضاشده انجام نشد؛ بسته امضاشده بالادستی برند embedded را بازنویسی می‌کند. به‌روزرسانی خودکار خاموش است و مسیر پذیرفته‌شده نصب Releaseهای Farman با بکاپ است.
5. REM-03: امضای ساده Ed25519 با `relsign` مورد تأیید مالک است، اما secret `FARMAN_RELEASE_KEY` هنوز provision نشده؛ نصب unsigned فقط با انتخاب صریح انجام شد. مدیریت پیچیده کلید/HSM دنبال نمی‌شود.

### جمع‌بندی

- **T14:** هر ۲۴ معیار در ماتریس پذیرش با شاهد E2/E3 ثبت شد (با محدودیت‌های بالا).
- **T15:** مستندات نهایی (ماتریس، این خلاصه، سند جامع، `FARMAN.md`، راهنمای نصب و مانیفست) به‌روزرسانی و ممیزی ساختاری با `Doc audit pass=True` و `F-12=0` بازتولید شد.
- **REM-04** به‌عنوان ریسک ثبت‌شده/تصمیم مالک با auto-update خاموش نگه داشته شد؛ **REM-03** در وضعیت `OWNER_APPROVED_SIMPLE_ED25519_PENDING_SECRET` باقی است.
- معماری موازی، Controller/DB/Listener جدید یا قابلیت جدیدی اضافه نشد؛ قابلیت‌های پذیرفته‌شده RMMZit/Ghost/MCP/Logto حفظ شدند.

## ارتقای RMMZit به v0.29.1 — 2026-12-25 (Release 38ceb70)

- **مبنا و ادغام:** RMMZit `v0.29.1` (`b503e377e7d750cfee6ef1700b330565afb143f6`، برابر با `main` بالادستی) در `19fa45a49d4fa0a30fbf037f195afee7f5596f1c` بدون conflict ادغام شد؛ Hookهای Farman در `server-postinstall.sh` در کنار سخت‌سازی `as_console` بالادستی حفظ شدند. pin بیلد در Commit `38ceb70a2f6ac156f7d40d1b37ddf231cf55da85` به `v0.29.1` تغییر کرد.
- **کنترل و انتشار:** تست برند، `go build ./...`، تست‌های MCP/Ghost/پایپ‌لاین و `bash -n` موفق؛ Farman build `51753616606` (build/publish success)، Security `51753616588` و OpenSSF Scorecard `51753616537` موفق؛ Release `farman-0.29.1-rc-38ceb70a2f6a` (prerelease، unsigned candidate) با `install.sh` SHA256 `3e15075ef41230ac9d49371d75b4e1ae114e120769835393ae6d521b1d4b43e5`.
- **استقرار عملیاتی:** بکاپ کامل در `/var/backups/farman/pre-upgrade-38ceb70-20261225T082431Z` (dump تأییدشده PostgreSQL، integrity ok برای state DB، باینری قبلی، کانفیگ‌ها و شمارش‌های مبنا)؛ نصب با `install.sh --farman-release farman-0.29.1-rc-38ceb70a2f6a --allow-unsigned-candidate --with-mcp --repair` در واحد مستقل systemd با `Result=success` و `UPGRADE_SCRIPT_EXIT=0`. نسخه‌های مستقر: Server `0.29.1`، MCP `0.3.1`، Ghost component `1.2.1` (upstream `0.24.8`).
- **تأیید پس از ارتقا:** سرویس‌های `rmmzit-server`, `farman-mcp`, `nginx`, `farman-logto`, `rmmzit-agent` فعال؛ برند `Sign in · Farman` حفظ شد؛ auto-update خاموش (`auto=false`)؛ برابری کامل داده‌ها با مبنا (12 دستگاه، 1 کاربر، 4 اسکریپت، 76 زمان‌بندی، 8 تنظیم؛ MD5 فهرست دستگاه‌ها `ff149cab6e63d2d5ecbb2a279009f9cc`)؛ `security.scripts_as_user=true` حفظ شد؛ MCP state DB `integrity_check=ok`؛ آزمون دود از مسیر API: Task `1647`، Run `1582`، Exit 0، Audit `4001`؛ هر دو زمان‌بندی Ensure در 08:45 UTC پس از ارتقا روی هر ۱۲ دستگاه اجرا شدند (Runs `1585`–`1596` همگی Exit 0، Audit `4009`–`4020`).
- **تصمیم/ریسک‌ها بدون تغییر:** Install از UI بومی (بسته امضاشده بالادستی) استفاده نشد چون برند را بازنویسی می‌کند (REM-04)؛ auto-update خاموش ماند؛ REM-03 همچنان در انتظار provision شدن `FARMAN_RELEASE_KEY` است. معماری جدیدی اضافه نشد.
