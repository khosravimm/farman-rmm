# راهنمای رسمی نصب، ارتقا، تعمیر، بازیابی و تحویل عملیاتی فرمان (Farman)

**نسخه:** 1.0.2 | **تاریخ:** 2026-12-25 | **مرجع معماری:** FAB-001 (v0.2.1) | **مأموریت:** FRM-PRODUCT-COMPLETION-001

این مستند بازتاب رفتار واقعی کد و Workflowهای موجود در `khosravimm/farman-rmm` (شاخه `main`) است.

---

## ۱. مؤلفه‌های محصول و نسخه‌ها

| مؤلفه | مسیر رسمی در مخزن | نسخه فعلی | هویت / بسته‌بندی |
| --- | --- | --- | --- |
| سرور فرمان (برنددار مبتنی بر RMMZit) | `cmd/rmmzit-server`, `internal/`, `packaging/linux/` | مطابق آخرین release پایدار بالادستی (`0.29.1`) | باینری `/usr/bin/rmmzit-server`، سرویس `rmmzit-server.service`، بسته `rmmzit-server` (DEB/RPM) |
| کنترل‌کننده MCP فرمان | `farman-mcp/` | `0.3.1` | `farman-mcp-0.3.1.tar.gz`، سرویس `farman-mcp.service` |
| مؤلفه و Patcher گوست | `providers/ghost/` | `1.2.1` | `farman-ghost-1.2.1.tar.gz`، مسیر ماندگار `/opt/farman-mcp/ghost-component/` |
| بانک بسته‌های Ghost | شاخه `ghost-package-bank` | `0.24.8` (خودکار) | `https://raw.githubusercontent.com/khosravimm/farman-rmm/ghost-package-bank` |
| اسنپ‌شات تاریخی ممیزی | `audit/runtime-mcp/` | منجمد | فقط مرجع تاریخی؛ در Build/Install استفاده نمی‌شود |

---

## ۲. وضعیت امضای Artifact و تصمیم مالک

- کلیدهای عمومی `internal/update/update.go:TrustedKeys` **دست‌نخورده** باقی مانده‌اند تا هویت امضای بالادستی `Max-Zit/rmmzit` حفظ شود (FAB-R02).
- هیچ کلید خصوصی در مخزن ایجاد یا ذخیره نشده است.
- Workflow `.github/workflows/farman-build.yml` به‌صورت خودکار در صورت تعریف Secret زیر از امضای Ed25519 استفاده می‌کند:
  - **`FARMAN_RELEASE_KEY`**: مقدار seed باینری ۳۲ بایتی Ed25519 در قالب base64 (خروجی `go run ./tools/relsign keygen -out release.key`).
- تا زمانی که این Secret تعریف نشده باشد، Releaseها با وضعیت `signing_status: "unsigned-candidate"` و برچسب `--prerelease` منتشر می‌شوند و `packaging/install.sh` آن‌ها را **تنها** با فلگ صریح `--allow-unsigned-candidate` (و پس از کنترل `SHA256SUMS`) نصب می‌کند.

### تصمیم جاری مالک
تولید کلید اختصاصی و تغییر TrustedKeys از مسیر بحرانی خارج شده‌اند. Agentهای رسمی و اعتبارسنجی upstream حفظ شوند. ابتدا امکان استفاده از ارتقای بومی امضاشده upstream همراه با اعمال مجدد ریبرندینگ پذیرفته‌شده و Patcher موجود بررسی شود. این مسیر هنوز آزمون نشده است؛ تغییر UPDATE_SOURCE به Releaseهای Candidate مجاز به عنوان راهکار تکمیل‌شده نیست. دستورات دارای --allow-unsigned-candidate در ادامه صرفاً برای آزمون Candidate در محیط ایزوله هستند، نه نصب عملیاتی مورد اعتماد.

---

## ۳. نصب تازه (Fresh Install)

### ۳.۱. نصب کامل (سرور برنددار + MCP + Ghost)
```bash
curl -fsSL https://raw.githubusercontent.com/khosravimm/farman-rmm/main/packaging/install.sh | sudo sh -s -- \
  --allow-unsigned-candidate \
  --with-mcp \
  --mcp-issuer https://auth.example.com/oidc \
  --mcp-resource https://mcp.example.com/mcp \
  --mcp-scope farman:admin \
  --mcp-allowed-hosts "127.0.0.1:*,localhost:*,mcp.example.com,mcp.example.com:443" \
  --mcp-allowed-origins "https://mcp.example.com" \
  --rmmzit-token-file /path/to/rmmzit-api-token
```
- **توجه:** در نصب تازه، تا زمانی که توکن API از کنسول RMMZit ساخته و فایل `MCP_API_TOKEN_FILE` و `MCP_ENV_FILE` تکمیل نشده باشد، `install-mcp.sh` فایل‌ها را می‌ریزد ولی سرویس `farman-mcp.service` را start نمی‌کند و خلاصه نصب صریحاً وضعیت واقعی را اعلام می‌کند.
- برای انتخاب نسخه خاص: `--farman-release <TAG>`.
- برای استفاده از PostgreSQL خارجی: `--db postgres://user:pass@host:5432/dbname?sslmode=require`.
- برای رد کردن Ghost: `--skip-ghost`.

---

## ۴. ارتقا (Upgrade) و تعمیر هم‌نسخه (Repair)

### ۴.۱. ارتقای درجا روی سرور موجود
```bash
curl -fsSL https://raw.githubusercontent.com/khosravimm/farman-rmm/main/packaging/install.sh | sudo sh -s -- \
  --allow-unsigned-candidate \
  --farman-release <TAG>
```
- تنظیمات `SERVER_ENV_FILE`، پایگاه داده PostgreSQL، کاربران، Agentهای ثبت‌شده، `MCP_ENV_FILE`، `MCP_STATE_DATABASE` و برند `Farman` حفظ می‌شوند.
- `server-postinstall.sh` (در ارتقای بسته) یا `install.sh` Patcher گوست را به‌صورت خودکار با `flock` اجرا می‌کند.

### ۴.۲. تعمیر هم‌نسخه (Same-version Repair)
```bash
curl -fsSL https://raw.githubusercontent.com/khosravimm/farman-rmm/main/packaging/install.sh | sudo sh -s -- \
  --allow-unsigned-candidate \
  --farman-release <TAG> \
  --repair
```

---

## ۵. راه‌اندازی Transport ویندوز و لینوکس برای Ghost

### لینوکس (اجرای خودکار توسط Native Script `Farman Ghost Ensure Linux`)
- مسیر نصب: `/opt/farman/ghost/<version>/{ghost,ghost-mcp,ghost-http}` (قابل تغییر با `GHOST_ROOT`).
- قبل از دانلود، نسخه و SHA256 محلی بررسی می‌شود (عدم دانلود تکراری ساعتی).

### ویندوز (اجرای خودکار توسط Native Script `Farman Ghost Ensure Windows`)
- مسیر نصب پیش‌فرض: `C:\ProgramData\Farman\Ghost` (قابل تغییر با `FARMAN_GHOST_ROOT` — بدون وابستگی به `INTERNAL_LAB_ARCHIVE`).
- ACL مسیر `bin\` و `invoke.ps1` با `icacls` به `SYSTEM` و `Administrators` محدود می‌شود.
- برای ثبت Task تعاملی (`Farman-Ghost-MCP-Invoke`) روی میزبان ویندوزی که کاربر تعاملی دارد:
```powershell
& "C:\ProgramData\Farman\Ghost\transport\register-transport.ps1" -Root "C:\ProgramData\Farman\Ghost" -InteractiveUser "DOMAIN\Username"
```
- **نکته:** ابزارهای دسکتاپ/UI ویندوز نیازمند نشست تعاملی فعال (Active Interactive Session) برای کاربر فوق هستند.

---

## ۶. بازگشت به عقب (Rollback)

1. **سرور:** قبل از تغییر، از پایگاه داده (`pg_dump -Fc`) و باینری `/usr/bin/rmmzit-server` نسخه پشتیبان تهیه کنید. در مسیر Native UI، `rmmzit-helper.service` به‌صورت خودکار پشتیبان را در `/var/cache/rmmzit/backups/` نگه می‌دارد و در صورت شکست health-check بازیابی می‌کند. در `install.sh` نیز در صورت شکست راه‌اندازی، باینری قبلی بازگردانده می‌شود.
2. **MCP:** `install-mcp.sh` قبل از جایگزینی، از فایل‌های Python و `skills/manifest.json` در `/opt/farman-mcp/.mcp-backup.*` پشتیبان می‌گیرد و در خطا به‌صورت خودکار بازیابی می‌کند.
3. **Ghost:** `install-component.sh` پشتیبان را در `/opt/farman-mcp/.ghost-backup.*` نگه می‌دارد و `post-install.sh` در صورت خطا در ثبت اسکریپت‌ها، bundle قبلی را برمی‌گرداند.

---

## ۷. عیب‌یابی (Troubleshooting)

- لاگ سرویس سرور: `journalctl -u rmmzit-server -n 100`
- لاگ سرویس MCP: `journalctl -u farman-mcp -n 100`
- لاگ اجرای Patcher از `server-postinstall.sh`: `/var/log/farman-ghost-patcher.log`
- بررسی نسخه باینری: `/usr/bin/rmmzit-server -version` (تک‌خط تیره)
- بررسی وضعیت صف MCP: فراخوانی ابزار `farman_controller_status`

---

## ۸. معیارهای پذیرش عملیاتی T14 (وضعیت نهایی بر مبنای Release `c556a02`)

| شناسه | معیار | روش آزمون | نیاز به AI-LAB | وضعیت فعلی |
| --- | --- | --- | :---: | --- |
| T14-01 | نصب تازه Artifact رسمی Farman | اجرای `install.sh` روی VM تمیز | بله | `PASS_E2` |
| T14-02 | نمایش صحیح برند Farman | بررسی HTML/UI و `TestBrandName` | جزئی (`TestBrandName` در CI) | `PASS_E3` |
| T14-03 | Provisioning خودکار MCP | `--with-mcp` و بررسی `farman-mcp.service` | بله | `PASS_E2` |
| T14-04 | اتصال مستقیم MCP Client | `tools/list` روی endpoint | بله | `PASS_E3` |
| T14-05 | عملکرد صحیح OAuth (Logto) | دریافت توکن معتبر و رد توکن نامعتبر | بله | `PASS_E2` |
| T14-06 | اجرای Native RMMZit Task | `farman_submit_script` → `done` | بله | `PASS_E3` |
| T14-07 | ثبت و اجرای Native Script Library | بررسی ۴ اسکریپت در `scripts` | بله | `PASS_E2` |
| T14-08 | عملکرد Native Scheduler | مشاهده اجرای زمان‌بندی‌شده در `script_runs` | بله | `PASS_E2` |
| T14-09 | اجرای Ghost روی Linux | `linux_ghost_ghost_shell` | بله | `PASS_E2` |
| T14-10 | اجرای Ghost روی Windows | `ghost_window` / `ghost_shell` | بله | `PASS_E2` |
| T14-11 | عملکرد Router و Skills | `farman_list_skills` / `farman_load_skill` | بله | `PASS_E2` |
| T14-12 | اجرای خودکار Patcher | بررسی `/var/log/farman-ghost-patcher.log` پس از `dpkg`/`install.sh` | بله | `PASS_E2` |
| T14-13 | Upgrade واقعی محصول | ارتقا از نسخه قبلی به نسخه جدید | بله | `PASS_E2` |
| T14-14 | حفظ برند پس از Upgrade | بررسی صفحه ورود و سایدبار | بله | `PASS_E3` |
| T14-15 | حفظ MCP پس از Upgrade | فعال ماندن `farman-mcp` و `state.db` | بله | `PASS_E2` |
| T14-16 | حفظ Ghost پس از Upgrade | اجرای Ghost روی Linux و Windows پس از ارتقا | بله | `PASS_E2` |
| T14-17 | حفظ کاربران، Agentها و داده‌ها | بررسی شمار دستگاه‌ها و کاربران | بله | `PASS_E2` |
| T14-18 | Same-version Repair | اجرای مجدد با `--repair` | بله | `PASS_E2` |
| T14-19 | Restart Recovery | ری‌استارت `farman-mcp` حین وجود job | بله (unit test PASS) | `PASS_E3` |
| T14-20 | Rollback | شبیه‌سازی شکست و بازیابی پشتیبان | بله | `PASS_E2` |
| T14-21 | صحت Artifact و Source Provenance | بررسی `SHA256SUMS` و `COMPONENTS.json` | خیر (در CI بررسی می‌شود) | `PASS_E2` |
| T14-22 | عدم وابستگی Installer به محیط آزمایشگاهی | بررسی کد + نصب روی میزبان غیرآزمایشگاهی | جزئی | `PASS_E2` |
| T14-23 | عدم ایجاد مؤلفه‌های موازی | بررسی معماری و درخت مخزن | خیر | `PASS_E2` |
| T14-24 | حفظ قابلیت‌های بومی RMMZit و Ghost | اجرای ابزارهای بومی بدون محدودیت اختیاری | بله | `PASS_E2` |

> **یادداشت وضعیت نهایی (2026-12-25):** ستون «نیاز به AI-LAB» ارزیابی اولیه پیش از استقرار است و ملاک وضعیت جاری نیست. شواهد تفصیلی هر ۲۴ معیار، Run/Task/Jobها و محدودیت‌های ثبت‌شده (T14-01 تکرار روی VM تمیز، T14-05 انتظار انقضای واقعی توکن، T14-20 عدم اجرای Rollback مخرب روی production) در `docs/handover-pipeline/FARMAN-ACCEPTANCE-MATRIX.md` و بخش ۲۱ سند جامع ثبت شده‌اند. Release عملیاتی جاری: `farman-0.29.1-rc-38ceb70a2f6a` از Commit `38ceb70a2f6ac156f7d40d1b37ddf231cf55da85` (سرور `0.29.1`، MCP `0.3.1`، Ghost `1.2.1` / upstream `0.24.8`)؛ Release پیشین: `farman-0.28.0-rc-c556a0284f64` از Commit `c556a0284f6446ff94afaab5f0d842cf90ef3a35`. جزئیات ارتقا در `FARMAN.md` بخش «Upgrade to RMMZit v0.29.1» ثبت شده است.

---

## ۹. Runbook تحویل به تیم استقرار

1. دریافت Release جدید از `https://github.com/khosravimm/farman-rmm/releases`.
2. اعتبارسنجی یکپارچگی: `sha256sum -c SHA256SUMS` (و `relsign verify` در صورت فعال بودن امضا).
3. تهیه پشتیبان: `pg_dump -Fc` از دیتابیس RMMZit + کپی `/usr/bin/rmmzit-server`, `SERVER_ENV_FILE`, `/etc/farman-mcp/`, `MCP_STATE_DATABASE`.
4. اجرای نصب تازه یا ارتقا با `packaging/install.sh` مطابق بخش ۳ یا ۴.
5. تکمیل/تأیید `MCP_ENV_FILE` (شامل تنظیمات Logto و در صورت نیاز `FARMAN_GHOST_LINUX_PREFIX=lab_gitlab_` برای سازگاری با کلاینت‌های قدیمی) و `MCP_API_TOKEN_FILE`.
6. تأیید `Farman Ghost Ensure Linux/Windows` و اجرای `register-transport.ps1` روی میزبان‌های ویندوز تعاملی.
7. اجرای آزمون‌های T14-01 تا T14-24 و ثبت خروجی/شناسه Runها (انجام‌شده؛ شواهد در `docs/handover-pipeline/FARMAN-ACCEPTANCE-MATRIX.md`).
8. در صورت بروز خطا: اجرای Rollback مطابق بخش ۶.
9. ثبت شواهد نهایی T15 در `FARMAN.md`، بخش ۲۱ سند جامع و ماتریس پذیرش (انجام‌شده برای Release `c556a02`).

## ۵. مقصد آپدیت داخلی پنل (Panel Native Update Source) — ۲۰۲۶-۱۲-۲۵

دکمه Install نسخه جدید در پنل، مقصدش از `RMMZIT_UPDATE_SOURCE` در `/etc/rmmzit/server.env` خوانده می‌شود (پنل: `internal/web/system.go:updateSource`، نصب‌کننده روت: `internal/helper/update.go`).

**رفتار در بیلدهای برنددار Farman:**
- `packaging/linux/server-postinstall.sh` هنگام نصب/ارتقای DEB/RPM این خط را پایدار می‌کند:
  `RMMZIT_UPDATE_SOURCE=https://github.com/khosravimm/farman-rmm/releases/download/farman-latest`
- مقدار خالی‌نباشد تنظیم‌شده توسط مدیر (Mirror داخلی یا file://) دست نمی‌خورد.
- لغو هوک: `FARMAN_SKIP_UPDATE_SOURCE_HOOK=1`؛ تغییر پیش‌فرض: `FARMAN_UPDATE_SOURCE=...`

**امضا الزامی است:** پنل و Helper فقط مانیفست امضاشده با `internal/update.TrustedKeys` را می‌پذیرند. کلید Upstream دست‌نخورده و کلید دوم Farman اضافه شد (عمومی در update.go و install.sh). کلید خصوصی هرگز در ریپو نیست؛ فقط Secret به نام `FARMAN_RELEASE_KEY` در GitHub Actions یا آفلاین نزد مالک.

**چیدمان Flat مقصد:** manifest.json ، manifest.json.sig ، فایل‌های deb/rpm کنار هم. انتشار:
`bash tools/release/publish-latest.sh <version> dist` (بدون امضای معتبر خطا می‌دهد)

**Mirror داخلی:** پوشه روی سرور داخلی با همان فایل‌های امضاشده و `RMMZIT_UPDATE_SOURCE=https://updates.example.com/farman` یا `file:///srv/farman-releases`.

**وضعیت:** فعال است. Release امضاشده روی `farman-latest` منتشر شده و روی `LAB-RMMZit` (id=12) نصب شده؛ `RMMZIT_UPDATE_SOURCE` در `server.env` برقرار است و هر سه سرویس فعال‌اند.

## ۶. اسکریپت نصب نسخه‌دار — ۲۰۲۶-۱۲-۲۵

- نسخه اسکریپت در سر اسکریپت پین شده: `FARMAN_INSTALLER_VERSION="1.0.0"` در `packaging/install.sh`؛ هنگام اجرا در ابتدای خروجی و در خلاصهٔ پایان چاپ می‌شود و فلگ `--installer-version` فقط همان را چاپ می‌کند.
- بیلد/انتشار بدون نسخه پین‌شده متوقف می‌شود و `INSTALLER_VERSION` کنار `install.sh` منتشر می‌شود؛ در `COMPONENTS.json` هم فیلد `installer_version` ثبت می‌شود.
- اسکریپت از stdin پایپ هرگز چیزی نمی‌خواند و `server.env` مدیر را با `CHANGE_ME` بازنویسی نمی‌کند (اصلاح کامیت `0e6756f`).