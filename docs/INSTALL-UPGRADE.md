# راهنمای رسمی نصب، ارتقا، تعمیر، بازیابی و تحویل عملیاتی فرمان (Farman)

**نسخه:** 1.0.0 | **تاریخ:** 2026-12-24 | **مرجع معماری:** FAB-001 (v0.2.0) | **مأموریت:** FRM-PRODUCT-COMPLETION-001

این مستند بازتاب رفتار واقعی کد و Workflowهای موجود در `khosravimm/farman-rmm` (شاخه `main`) است.

---

## ۱. مؤلفه‌های محصول و نسخه‌ها

| مؤلفه | مسیر رسمی در مخزن | نسخه فعلی | هویت / بسته‌بندی |
| --- | --- | --- | --- |
| سرور فرمان (برنددار مبتنی بر RMMZit) | `cmd/rmmzit-server`, `internal/`, `packaging/linux/` | مطابق آخرین release پایدار بالادستی (`0.28.0`) | باینری `/usr/bin/rmmzit-server`، سرویس `rmmzit-server.service`، بسته `rmmzit-server` (DEB/RPM) |
| کنترل‌کننده MCP فرمان | `farman-mcp/` | `0.3.0` | `farman-mcp-0.3.0.tar.gz`، سرویس `farman-mcp.service` |
| مؤلفه و Patcher گوست | `providers/ghost/` | `1.2.0` | `farman-ghost-1.2.0.tar.gz`، مسیر ماندگار `/opt/farman-mcp/ghost-component/` |
| بانک بسته‌های Ghost | شاخه `ghost-package-bank` | `0.24.8` (خودکار) | `https://raw.githubusercontent.com/khosravimm/farman-rmm/ghost-package-bank` |
| اسنپ‌شات تاریخی ممیزی | `audit/runtime-mcp/` | منجمد | فقط مرجع تاریخی؛ در Build/Install استفاده نمی‌شود |

---

## ۲. وضعیت امضای Artifact و تصمیم مالک

- کلیدهای عمومی `internal/update/update.go:TrustedKeys` **دست‌نخورده** باقی مانده‌اند تا هویت امضای بالادستی `Max-Zit/rmmzit` حفظ شود (FAB-R02).
- هیچ کلید خصوصی در مخزن ایجاد یا ذخیره نشده است.
- Workflow `.github/workflows/farman-build.yml` به‌صورت خودکار در صورت تعریف Secret زیر از امضای Ed25519 استفاده می‌کند:
  - **`FARMAN_RELEASE_KEY`**: مقدار seed باینری ۳۲ بایتی Ed25519 در قالب base64 (خروجی `go run ./tools/relsign keygen -out release.key`).
- تا زمانی که این Secret تعریف نشده باشد، Releaseها با وضعیت `signing_status: "unsigned-candidate"` و برچسب `--prerelease` منتشر می‌شوند و `packaging/install.sh` آن‌ها را **تنها** با فلگ صریح `--allow-unsigned-candidate` (و پس از کنترل `SHA256SUMS`) نصب می‌کند.

### حداقل Diff مورد نیاز Core در صورت تصویب مالک برای ارتقای مستقیم Native UI از Release امضاشده Farman
در `internal/update/update.go`:
```go
var TrustedKeys = []string{
    "PN4k0FwwUIjaVht58ouaDRmO6TzJPZiISY1TB47KmzI=", // Upstream MaxZit
    "<BASE64_FARMAN_PUBLIC_KEY>",                   // Farman (تنها پس از تصویب مالک)
}
```
پس از آن با تنظیم `RMMZIT_UPDATE_SOURCE=https://github.com/khosravimm/farman-rmm/releases` در `/etc/rmmzit/server.env`، مسیر Native UI (`rmmzit-helper.service`) بسته برنددار امضاشده Farman را دریافت می‌کند و `packaging/linux/server-postinstall.sh` (تحت کاربر `root`) Patcher گوست را به‌صورت خودکار اجرا می‌نماید.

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
- **توجه:** در نصب تازه، تا زمانی که توکن API از کنسول RMMZit ساخته و فایل `/etc/farman-mcp/rmmzit-token` و `/etc/farman-mcp/farman-mcp.env` تکمیل نشده باشد، `install-mcp.sh` فایل‌ها را می‌ریزد ولی سرویس `farman-mcp.service` را start نمی‌کند و خلاصه نصب صریحاً وضعیت واقعی را اعلام می‌کند.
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
- تنظیمات `/etc/rmmzit/server.env`، پایگاه داده PostgreSQL، کاربران، Agentهای ثبت‌شده، `/etc/farman-mcp/farman-mcp.env`، `/var/lib/farman-mcp/state.db` و برند `Farman` حفظ می‌شوند.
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
- مسیر نصب پیش‌فرض: `C:\ProgramData\Farman\Ghost` (قابل تغییر با `FARMAN_GHOST_ROOT` — بدون وابستگی به `D:\AI-LAB`).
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

## ۸. معیارهای پذیرش عملیاتی T14 (وضعیت فعلی: `PENDING_OPERATIONAL_ACCEPTANCE`)

| شناسه | معیار | روش آزمون | نیاز به AI-LAB | وضعیت فعلی |
| --- | --- | --- | :---: | --- |
| T14-01 | نصب تازه Artifact رسمی Farman | اجرای `install.sh` روی VM تمیز | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-02 | نمایش صحیح برند Farman | بررسی HTML/UI و `TestBrandName` | جزئی (`TestBrandName` در CI) | `VERIFIED_IN_CI` / عملیاتی باز |
| T14-03 | Provisioning خودکار MCP | `--with-mcp` و بررسی `farman-mcp.service` | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-04 | اتصال مستقیم MCP Client | `tools/list` روی endpoint | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-05 | عملکرد صحیح OAuth (Logto) | دریافت توکن معتبر و رد توکن نامعتبر | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-06 | اجرای Native RMMZit Task | `farman_submit_script` → `done` | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-07 | ثبت و اجرای Native Script Library | بررسی ۴ اسکریپت در `scripts` | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-08 | عملکرد Native Scheduler | مشاهده اجرای زمان‌بندی‌شده در `script_runs` | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-09 | اجرای Ghost روی Linux | `linux_ghost_ghost_shell` | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-10 | اجرای Ghost روی Windows | `ghost_window` / `ghost_shell` | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-11 | عملکرد Router و Skills | `farman_list_skills` / `farman_load_skill` | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-12 | اجرای خودکار Patcher | بررسی `/var/log/farman-ghost-patcher.log` پس از `dpkg`/`install.sh` | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-13 | Upgrade واقعی محصول | ارتقا از نسخه قبلی به نسخه جدید | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-14 | حفظ برند پس از Upgrade | بررسی صفحه ورود و سایدبار | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-15 | حفظ MCP پس از Upgrade | فعال ماندن `farman-mcp` و `state.db` | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-16 | حفظ Ghost پس از Upgrade | اجرای Ghost روی Linux و Windows پس از ارتقا | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-17 | حفظ کاربران، Agentها و داده‌ها | بررسی شمار دستگاه‌ها و کاربران | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-18 | Same-version Repair | اجرای مجدد با `--repair` | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-19 | Restart Recovery | ری‌استارت `farman-mcp` حین وجود job | بله (unit test PASS) | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-20 | Rollback | شبیه‌سازی شکست و بازیابی پشتیبان | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |
| T14-21 | صحت Artifact و Source Provenance | بررسی `SHA256SUMS` و `COMPONENTS.json` | خیر (در CI بررسی می‌شود) | `VERIFIED_IN_CI` (پس از run) |
| T14-22 | عدم وابستگی Installer به محیط آزمایشگاهی | بررسی کد + نصب روی میزبان غیرآزمایشگاهی | جزئی | `FIXED_IN_SOURCE` |
| T14-23 | عدم ایجاد مؤلفه‌های موازی | بررسی معماری و درخت مخزن | خیر | `VERIFIED_IN_CI` |
| T14-24 | حفظ قابلیت‌های بومی RMMZit و Ghost | اجرای ابزارهای بومی بدون محدودیت اختیاری | بله | `PENDING_OPERATIONAL_ACCEPTANCE` |

---

## ۹. Runbook تحویل به تیم استقرار

1. دریافت Release جدید از `https://github.com/khosravimm/farman-rmm/releases`.
2. اعتبارسنجی یکپارچگی: `sha256sum -c SHA256SUMS` (و `relsign verify` در صورت فعال بودن امضا).
3. تهیه پشتیبان: `pg_dump -Fc` از دیتابیس RMMZit + کپی `/usr/bin/rmmzit-server`, `/etc/rmmzit/server.env`, `/etc/farman-mcp/`, `/var/lib/farman-mcp/state.db`.
4. اجرای نصب تازه یا ارتقا با `packaging/install.sh` مطابق بخش ۳ یا ۴.
5. تکمیل/تأیید `/etc/farman-mcp/farman-mcp.env` (شامل تنظیمات Logto و در صورت نیاز `FARMAN_GHOST_LINUX_PREFIX=lab_gitlab_` برای سازگاری با کلاینت‌های قدیمی) و `/etc/farman-mcp/rmmzit-token`.
6. تأیید `Farman Ghost Ensure Linux/Windows` و اجرای `register-transport.ps1` روی میزبان‌های ویندوز تعاملی.
7. اجرای آزمون‌های T14-01 تا T14-24 و ثبت خروجی/شناسه Runها.
8. در صورت بروز خطا: اجرای Rollback مطابق بخش ۶.
9. ثبت شواهد نهایی T15 در `FARMAN.md` و `docs/FARMAN-ARCHITECTURE-BASELINE.md`.
