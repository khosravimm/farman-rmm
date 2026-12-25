# ماتریس پذیرش اجرایی Farman — وضعیت نهایی (Release c556a02)

تاریخ به‌روزرسانی: 2026-12-25 (UTC)
مخزن رسمی: khosravimm/farman-rmm / main
Commit نهایی: c556a0284f6446ff94afaab5f0d842cf90ef3a35
Release عملیاتی: farman-0.28.0-rc-c556a0284f64
سرور عملیاتی: Farman Server

> این سند وضعیت جاری و شواهد نهایی را در صدر دارد. بخش‌های تاریخی انتهای سند سوابق مراحل قبلی (Release 0a4249a و اصلاحات بعدی) را حفظ می‌کنند و ملاک وضعیت فعلی نیستند.

## ۱. مشخصات استقرار نهایی

- **Release و Commit:** `farman-0.28.0-rc-c556a0284f64` از Commit `c556a0284f6446ff94afaab5f0d842cf90ef3a35`؛ CI: Farman build `51743265998` (success)، Security `51743266022` (success)، Ghost package bank sync `51743289214` (success).
- **مؤلفه‌های نصب‌شده:** Server `0.28.0` (dpkg `rmmzit-server 0.28.0`)، MCP `0.3.1` (`CONTROLLER_VERSION = "0.3.1"`)، Ghost component `1.2.1` (upstream `0.24.8`؛ `Source commit: c556a0284f6446ff94afaab5f0d842cf90ef3a35` در `COMPONENT.txt`).
- **روش نصب:** `install.sh --farman-release farman-0.28.0-rc-c556a0284f64 --allow-unsigned-candidate --with-mcp --repair` در واحد مستقل systemd `farman-upgrade-c556a02` با `Result=success` و `Exit 0` (لاگ `/var/log/farman-upgrade-c556a02.log`).
- **SHA256 install.sh:** `3e15075ef41230ac9d49371d75b4e1ae114e120769835393ae6d521b1d4b43e5`
- **SHA256 باینری سرور:** `d50e5ba48fa459fd261e971d1e1ece448b9e88074b1defd5b773b0cd6ff9f424`
- **SHA256 کنترل‌کننده MCP:** `9db9bc9cc1b582e72ea4920151285403fec30bf5e4dcc40b599f36a6a23c0ce2`
- **بکاپ‌های پیش از ارتقا:** `pre-upgrade-161c72f-20261225T061451Z`، `pre-upgrade-fd1bc711-20261225T071853Z`، `pre-upgrade-c556a02-20261225T072201Z`؛ هر کدام شامل `pg_dump -Fc`، `state.db`، باینری قبلی، کانفیگ‌ها و SHA256 هستند.
- **شفافیت مسیر استقرار:** در تلاش نخست، تگ قدیمی‌تر `farman-0.28.0-rc-fd1bc711a441` (Commit `fd1bc71`) به‌اشتباه نصب شد و پس از شناسایی، Release صحیح `c556a02` نصب گردید. هر دو نصب با بکاپ کامل و `Result=success` انجام شدند و هیچ داده‌ای از دست نرفت؛ وضعیت نهایی صرفاً مبتنی بر `c556a02` است.
- **برند:** عنوان صفحه ورود `Sign in · Farman` پس از استقرار نهایی نیز تأیید شد.
- **سرویس‌ها:** `rmmzit-server.service`، `farman-mcp.service`، `nginx.service`، `farman-logto.service` و `rmmzit-agent.service` فعال (active).

## ۲. وضعیت ۲۴ معیار T14

سطوح شاهد: `E0` مطالعه سورس/مستند، `E1` آزمون واحد/Mock، `E2` اجرای واقعی محدود، `E3` اجرای تکرارشده مطابق معیار.

| ID | معیار | وضعیت | سطح شاهد | شاهد واقعی |
| --- | --- | --- | --- | --- |
| T14-01 | نصب تازه Artifact رسمی Farman | PASS_E2 | E2 | نصب رسمی Release با `install.sh` و کنترل SHA256/unsigned flag روی سرور عملیاتی (واحد `farman-upgrade-c556a02`، Exit 0)؛ نصب اولیه محصول نیز با همین Installer انجام شده بود. تکرار مستقل روی VM تمیز در این محیط انجام نشد (محدودیت ثبت‌شده). |
| T14-02 | نمایش صحیح برند Farman | PASS_E3 | E3 | عنوان `Sign in · Farman` پس از ارتقاهای 0a4249a → 161c72f → c556a02 و `TestBrandName` در CI. |
| T14-03 | Provisioning خودکار MCP | PASS_E2 | E2 | نصب خودکار `farman-mcp-0.3.1.tar.gz` با `--with-mcp`؛ `farman-mcp.service` active؛ `farman_controller_status` پس از ارتقا نسخه `0.3.1` را برگرداند. |
| T14-04 | اتصال مستقیم MCP Client | PASS_E3 | E3 | `initialize` → HTTP 200 با `serverInfo Farman 1.30.0`؛ `tools/list` → ۱۰۴ ابزار؛ بدون توکن → 401؛ توکن نامعتبر → 401؛ فراخوانی‌های واقعی ابزارها در چند نوبت. |
| T14-05 | عملکرد صحیح OAuth (Logto) | PASS_E2 | E2 | کلاینت موقت M2M با Logto Management API ساخته شد و پس از آزمون حذف شد (حذف 204؛ تعداد رکورد DB صفر). توکن واقعی `client_credentials` با claims `iss`، `aud` (منبع MCP)، `scope=farman:admin` و `exp` (+۳۶۰۰ ثانیه) پذیرفته شد؛ توکن بدون scope و توکن نامعتبر/بدون توکن 401 گرفتند. انقضای واقعی ۳۶۰۰ثانیه‌ای انتظار کشیده نشد؛ `exp` در verifier با `require: exp` اعمال می‌شود (شاهد کتابخانه/واحد). |
| T14-06 | اجرای Native RMMZit Task | PASS_E3 | E3 | Windows Native User از مسیر واقعی MCP/API با `execution_context=user` و `run_as=user` به‌صورت تکراری: Task `1629`/Run `1564` (API)، Job `fc34ec11-5ca8-443e-bbcc-42949b339734`/Task `1630`/Run `1565`، و پس از ارتقا Job `4495a662-484b-4456-865b-37d4ca81f50b`/Task `1633`/Run `1568`؛ همه Exit 0، هویت `INTERACTIVE_WINDOWS_USER`، `session=2`، `admin=False`. آزمون‌های منفی: user نامعتبر `a@b` → 400؛ Linux user → 400؛ `run_as=bogus` → 400. Native System روی Windows/Linux نیز پیش‌تر تأیید شده بود. |
| T14-07 | ثبت و اجرای Native Script Library | PASS_E2 | E2 | ۴ اسکریپت بومی ثبت‌شده: `Farman Ghost Ensure Linux`، `Farman Ghost Ensure Windows`، `Farman OS Tag Sync`، `Farman Ghost Update Check`؛ تعداد `scripts=4` و `script_schedules=76` حفظ شد. |
| T14-08 | عملکرد Native Scheduler | PASS_E2 | E2 | ۷۶ زمان‌بندی فعال؛ اجراهای 06:45 UTC برای Ensure Linux/Windows با Exit 0؛ اجرای پس از ارتقا: `Farman OS Tag Sync` — Job `#124`/Run `1569` در 07:30 UTC با Exit 0 (Audit `3982`/`3983`)؛ اجرای Ensure پس از ارتقا (07:45 UTC): Jobهای `#125`/`#126` و Runs `1570`–`1581` همگی Exit `0` (Audit `3985`–`3998`). |
| T14-09 | اجرای Ghost روی Linux | PASS_E2 | E2 | فراخوانی واقعی Ghost MCP روی میزبان Linux (System/User)؛ Ghost component `1.2.1` و upstream `0.24.8` نصب و فعال. |
| T14-10 | اجرای Ghost روی Windows | PASS_E2 | E2 | فراخوانی‌های واقعی `ghost_window`/`ghost_shell` روی Windows Test Workstation؛ `active-version=0.24.8`؛ transport task و ACLها تأیید شدند. |
| T14-11 | عملکرد Router و Skills | PASS_E2 | E2 | لاگ نصب: `Ghost 0.24.8: Router and Skills updated; Windows=54 Linux=39`؛ ابزارهای `farman_list_skills`/`farman_load_skill` در catalog فعال‌اند و Router/Skill در اجراهای Ghost استفاده شد. |
| T14-12 | اجرای خودکار Patcher | PASS_E2 | E2 | لاگ نصب `c556a02`: `Applying Farman Ghost post-install patcher` → `Ghost 0.24.8: Router and Skills updated` → `Farman Ghost post-install completed (ghost=0.24.8, rmmzit=0.28.0)`؛ Marker `.active-version` موجود است. |
| T14-13 | ارتقای واقعی محصول | PASS_E2 | E2 | ارتقاهای واقعی و متوالی با بکاپ و `Result=success`: 0a4249a → 161c72f → c556a02 (به‌همراه تصحیح نصب تگ قدیمی fd1bc711). |
| T14-14 | حفظ برند پس از ارتقا | PASS_E3 | E3 | بررسی عنوان `Sign in · Farman` پس از هر ارتقا؛ عنوان کنسول پس از استقرار `c556a02` نیز کنترل شد. |
| T14-15 | حفظ MCP پس از ارتقا | PASS_E2 | E2 | MCP `0.3.1` active؛ `state.db` حفظ شد (`sequence_jobs=1037`: cancelled 4، done 925، failed 108)؛ ابزارها پس از ارتقا پاسخ دادند و `farman_submit_script` موفق بود (Task `1633`/Run `1568`). |
| T14-16 | حفظ Ghost پس از ارتقا | PASS_E2 | E2 | Ghost component `1.2.1` نصب و Patcher تکمیل شد؛ upstream `0.24.8` و Marker فعال؛ چرخهٔ زمان‌بندی‌شدهٔ پس از ارتقا (Ensure Linux/Windows، Runs `1570`–`1581`) همگی Exit `0`. |
| T14-17 | حفظ کاربران، Agentها و داده‌ها | PASS_E2 | E2 | مقایسه Snapshot پیش/پس از ارتقا: دستگاه‌ها `12` (۱۲/۱۲ Online)، کاربران `1` (admin با TOTP فعال)، اسکریپت‌ها `4`، زمان‌بندی‌ها `76`، تنظیمات `8`؛ MD5 فهرست `id/name/hostname` دستگاه‌ها پیش و پس یکسان (`ff149cab6e63d2d5ecbb2a279009f9cc`)؛ `security` و `server_updates` حفظ شدند؛ افزایش `script_runs`/`audit_log` فقط ناشی از اجراهای جدید آزمون/زمان‌بندی است. |
| T14-18 | Same-version Repair | PASS_E2 | E2 | اجرای `install.sh` با `--repair` در واحد مستقل systemd؛ `Result=success`، `Exit 0`؛ نصب مجدد مؤلفه‌ها و حفظ داده‌ها. |
| T14-19 | Restart Recovery | PASS_E3 | E3 | آزمون زنده: Job کند `a100b566-0c5f-4526-8ac4-89224e3b4a7f` (Sleep 25s) و Job وابسته `3d3e904e-1404-4b61-ac99-03edf469aae4` (`depends_on=A`) ثبت شد؛ سپس `systemctl restart farman-mcp`؛ سرویس active شد و هر دو Job پس از Restart به `done` رسیدند (Task `1631`/`1632`، Runs `1566`/`1567`، Exit 0). شاهد مستقل قبلی: Run `1436`. |
| T14-20 | Rollback سازگار | PASS_E2 | E2 | بکاپ‌های کامل PostgreSQL/SQLite/باینری/کانفیگ موجود؛ آزمون Restore واقعی: dump بکاپ `pre-upgrade-161c72f` در PostgreSQL موقت `rmmzit_restore_test` بازیابی شد و شمارش‌ها منطبق بود (devices 12، users 1، scripts 4، script_schedules 76، script_runs 1544، audit_log 3926، settings 7)؛ سپس DB موقت حذف شد. تمرین Rollback مخرب روی سرویس عملیاتی انجام نشد (ریسک/محدودیت ثبت‌شده). |
| T14-21 | صحت Artifact و Source Provenance | PASS_E2 | E2 | Release `c556a0284f64` دارای assetهای `farman-mcp-0.3.1.tar.gz` + `.sha256` و `farman-ghost-1.2.1.tar.gz` + `.sha256`؛ `COMPONENT.txt` شامل Source commit `c556a0284f6446ff94afaab5f0d842cf90ef3a35`؛ SHA256 نصب‌شده‌ها ثبت شد؛ نصب unsigned فقط با `--allow-unsigned-candidate` صریح؛ CI موفق. |
| T14-22 | عدم وابستگی Installer/محیط اجرا به AI-LAB | PASS_E2 | E2 | دانلودها از GitHub Release و شاخه عمومی `ghost-package-bank` انجام می‌شود؛ در فایل‌های جاری زمان اجرای Farman هیچ ارجاعی به مسیر/میزبان آزمایشگاهی داخلی یافت نشد (فقط نسخه‌های قدیمی backup/pre حاوی رشته‌های قدیمی‌اند و در زمان اجرا استفاده نمی‌شوند). یک سرویس از پیش موجود میزبان روی loopback:18761 (portal admin، از ۲۳ دسامبر) متعلق به Farman نیست، وابستگی Farman به آن وجود ندارد و در ممیزی مؤلفه‌ها ثبت شد. |
| T14-23 | عدم ایجاد مؤلفه موازی | PASS_E2 | E2 | سرویس‌های فعال: `rmmzit-server`، `farman-mcp`، `nginx`، `farman-logto` (کانتینر رسمی Logto 1.47.0)، `rmmzit-agent`؛ پورت‌های شنونده: 8443/8444 سرور، 127.0.0.1:8765 کنترل‌کننده MCP، 3001/3002 Logto، 80/443/9443 nginx، 5432 PostgreSQL (loopback/محلی)، 22 SSH؛ Controller/DB/Listener جدیدی توسط Farman ساخته نشد. عناصر موقت آزمون (کلاینت/نقش Logto، listener و rule موقت هاست legacy) پاک‌سازی شدند. |
| T14-24 | حفظ قابلیت‌های بومی RMMZit و Ghost | PASS_E2 | E2 | هشت سناریوی Windows/Linux × Native/Ghost × System/User (شش سناریوی معتبر قبلی + Windows/Linux Native User با شواهد جدید)، به‌همراه Scheduler، Script Library، Ghost MCP، Router/Skills و Patcher؛ همه از مسیرهای بومی و بدون دور زدن مجوزهای RMMZit. |

### محدودیت‌های شاهد (ثبت صریح)

1. **T14-01:** آزمون مستقل «نصب روی VM تمیز» انجام نشد؛ نصب رسمی از Release روی سرور عملیاتی با بکاپ کامل و کنترل یکپارچگی انجام شد.
2. **T14-05:** انقضای واقعی توکن (۳۶۰۰ ثانیه) با انتظار زمانی آزمایش نشد؛ پذیرش/رد توکن واقعی، claims و رد توکن بدون scope/نامعتبر آزمایش شد و اعمال `exp` در verifier بررسی شد.
3. **T14-20:** Restore واقعی بکاپ در DB موقت تأیید شد؛ Rollback کامل و مخرب روی سرویس عملیاتی اجرا نشد.
4. **REM-04 — ریسک باز/تصمیم مالک:** ارتقای Native UI امضاشده بالادستی آزمون نشد؛ بسته امضاشده بالادستی برند embedded را بازنویسی می‌کند. به‌همین دلیل به‌روزرسانی خودکار خاموش است (`server_updates={"auto": false, "hour": 5}`) و مسیر ارتقای پذیرفته‌شده، نصب Releaseهای Farman با بکاپ و `--allow-unsigned-candidate` است. طبق تصمیم مالک (REM-03)، امضای ساده Ed25519 با `relsign` تأییدشده اما `FARMAN_RELEASE_KEY` هنوز provision نشده و مدیریت پیچیده کلید/HSM دنبال نمی‌شود.

## ۳. جزئیات شواهد کلیدی

### Scripts-as-User و Native User
- فعال‌سازی از UI با Step-up Administrator (کد TOTP سرور) → Audit `3967` (`settings.scriptsasuser`)؛ `settings.security` شامل `"scripts_as_user": true`.
- آزمون منفی API: کاربر نامعتبر → 400؛ `run_as=user` روی دستگاه Linux → 400؛ `run_as=bogus` → 400.
- Run `1564`/Task `1629`: `run_as=user`، Exit 0، خروجی `INTERACTIVE_WINDOWS_USER`، `interactive=True`، `session=2`، `admin=False` (Audit `3968`–`3970`).
- Job `fc34ec11-5ca8-443e-bbcc-42949b339734`/Task `1630`/Run `1565` از مسیر MCP: Exit 0؛ هویت `INTERACTIVE_WINDOWS_USER`، `session=2`، `admin=False` (Audit `3972`/`3973`).
- پس از استقرار `c556a02`: Job `4495a662-484b-4456-865b-37d4ca81f50b`/Task `1633`/Run `1568` از مسیر MCP → Exit 0، `session=2`، `admin=False` (Audit `3979`–`3981`).

### OAuth / Logto
- کلاینت موقت M2M (`Farman OAuth Verify Temp`) و نقش موقت با Management API ساخته شدند، سپس با موفقیت حذف شدند (حذف 204 و بررسی DB: `app=0`، `role=0`) و فایل state حذف شد.
- توکن واقعی: `expires_in=3600`؛ claims شامل `iss`، `aud=https://.../mcp`، `scope=farman:admin`، `client_id` و `exp`.
- `initialize` → 200 با `serverInfo.name=Farman`، `version=1.30.0`؛ `tools/list` → ۱۰۴ ابزار؛ `farman_submit_script` دارای `execution_context` و `target_user` در schema.
- منفی: بدون توکن 401؛ توکن نامعتبر 401؛ توکن بدون scope موردنیاز 401.
- پس از ارتقا: `farman_controller_status` → `version=0.3.1`، صف: `queue.done=1`، `sequence={cancelled:4, done:925, failed:108}`.

### Restart / Recovery
- Job A: `a100b566-0c5f-4526-8ac4-89224e3b4a7f` (اسکریپت Sleep 25s) و Job B: `3d3e904e-1404-4b61-ac99-03edf469aae4` با `depends_on=A`.
- پس از `systemctl restart farman-mcp`: سرویس `active` و هر دو Job `done` (Task `1631`/`1632`، Run `1566`/`1567`، Exit 0)؛ شاهد در `/root/restart_recovery.json` و Audit `3975`–`3978`.
- شاهد مستقل قبلی: Run `1436` (state=done، Exit 0).

### Restore / بکاپ
- بکاپ `pre-upgrade-161c72f-20261225T061451Z/rmmzit-db.dump` (حالت 0600) برای کاربر PostgreSQL کپی و `chmod 644` شد؛ `createdb rmmzit_restore_test` + `pg_restore` موفق؛ شمارش‌ها: devices 12، users 1، scripts 4، script_schedules 76، script_runs 1544، audit_log 3926، settings 7؛ سپس DB موقت `dropdb` شد.

### Scheduler و Ghost (پس از ارتقا)
- در 06:45 UTC: اجرای زمان‌بندی‌شده `Farman Ghost Ensure Linux` (۸ دستگاه) و `Farman Ghost Ensure Windows` (۲ دستگاه) با Exit 0؛ `Farman OS Tag Sync` (Run `1545` در 06:30 UTC) و `Farman Ghost Update Check` (Run `1493`) نیز موفق.
- پس از استقرار `c556a02`: `Farman OS Tag Sync` — Job `#124`/Run `1569` در 07:30 UTC، Exit 0 (Audit `3982`/`3983`).
- **پس از ارتقا (چرخه 07:45 UTC):** اجرای زمان‌بندی‌شده `Farman Ghost Ensure Linux` (۱۰ دستگاه) و `Farman Ghost Ensure Windows` (۲ دستگاه) — Jobهای `#125`/`#126`، Runs `1570`–`1581`، همگی Exit `0` در 07:45:37 UTC (Audit `3985`–`3998`)؛ `last_fired` هر دو زمان‌بندی به 07:45 UTC به‌روزرسانی شد.
- لاگ Patcher/نصب: `Ghost 0.24.8: Router and Skills updated; Windows=54 Linux=39` و `Farman Ghost post-install completed (ghost=0.24.8, rmmzit=0.28.0)`.

### ممیزی مؤلفه‌ها
- سرویس‌های active: `rmmzit-server`، `farman-mcp`، `nginx`، `farman-logto`، `rmmzit-agent`؛ کانتینر `farman-logto` (`ghcr.io/logto-io/logto:1.47.0`).
- پورت‌های شنونده: 22 ssh، 80/443/9443 nginx، 8443/8444 `rmmzit-server`، 127.0.0.1:8765 `farman-mcp`، 3001/3002 Logto، 5432 PostgreSQL (loopback/محلی)، 127.0.0.1:18761 سرویس از پیش موجود میزبان (غیرمرتبط با Farman).
- عناصر موقت حذف‌شده: کلاینت/نقش موقت Logto؛ listener موقت `/tmp/lis.py` و rule موقت فایروال با کامنت `farman-rdp-transfer-temp` روی هاست legacy.

---

## سوابق تاریخی (غیرفعال — فقط برای ممیزی)

### مرحله Release 0a4249a (2026-12-25)

- بسته Release: ۱۲/۱۲ SHA256 منطبق؛ SOURCE_COMMIT برابر Commit مبنا (`0a4249a58d3506c8a5410040f6aa096f3caf183f`).
- بکاپ قبل از نصب: `pre-upgrade-0a4249a-20261224T220240Z` (حدود 146MB)؛ `pg_restore --list` موفق و SQLite `integrity_check=ok`.
- واحد `farman-rc0a4249a-repair-20261225.service` با `Result=success` و `ExecMainStatus=0`.
- Journal نصب: Server 0.28.0، MCP 0.3.0، Ghost Integration 1.2.0؛ `rmmzit-server` و `farman-mcp` فعال و Enabled؛ Patcher با Ghost upstream 0.24.8 کامل؛ کنسول HTTP 200 با عنوان `Sign in · Farman`.
- بدون اعتبارنامه/با Bearer نامعتبر: 401؛ در آخرین فهرست‌گیری ۱۲ دستگاه Online.
- هشت سناریوی Windows/Linux × Native/Ghost × System/User اجرا شد؛ Run `1200` (Windows Native User با wrapper تحت SYSTEM) از Gate حذف شد. شش سناریوی معتبر باقی ماند و Native User مسیر بومی بعداً با MCP 0.3.1 پوشش داده شد (بخش‌های بالا).

### شواهد تکمیلی Ghost Scheduler و شبکه

- ثبت چهار اسکریپت Native و ۷۶ زمان‌بندی در پایگاه موجود تأیید شد (Run `1346`).
- OS Tag Sync: ۲۴/۲۴ موفق؛ Ghost Update Check: ۵/۵ موفق.
- Ensure Linux: ۲۹۱ اجرا، ۲۷۲ موفق و ۱۹ ناموفق؛ جزئیات خطاها Run `1375`. آزمون مستقیم روی سه میزبان Linux (Runs `1378` تا `1380`) نشان داد IPv4 با HTTP 200 کار می‌کند اما IPv6 مسیر قابل‌استفاده ندارد؛ `curl -4` به تمام دانلودهای GitHub raw افزوده شد. Ensure جدید روی سه میزبان Linux در Runs `1416` تا `1418` موفق شد.
- Ensure Windows: ۶۲ اجرا، ۴۵ موفق و ۱۷ ناموفق؛ علت، schema probe غیرضروری Ghost MCP در SYSTEM context بود و از اسکریپت زمان‌بندی حذف شد.
- Windows: `active-version=0.24.8`، transport task موجود و ACLهای SYSTEM/Administrators/Interactive User بررسی شدند (Run `1324`).
- آزمون زنده restart/recovery قبلی: Run `1436`، state=`done`، Exit `0`.

### یادداشت تاریخی

- شواهد این بخش مربوط به مراحل قبل هستند و برای وضعیت جاری، جدول بخش ۲ و شواهد بخش ۳ ملاک است.
