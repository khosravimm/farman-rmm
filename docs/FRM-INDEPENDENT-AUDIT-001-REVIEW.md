# FRM-INDEPENDENT-AUDIT-001 — ارزیابی تلفیقی

مرجع ممیزی: 8ac12f2575f5ba4e21d57a0e636b8064a86eb51a؛ 2026-12-24. گزارش DeepSeek (D، E0، پوشش محدود) و گزارش ناقص Claude (C، E0/E1 گزارش‌شده) ورودی اصلاح هستند؛ شواهد مستقل هنوز بازتولید نشده‌اند.

| موضوع | یافته | اولویت پیشنهادی |
|---|---|---|
| Artifact و Installer | D-F01/C-F04 | P0 |
| حفظ برند در Upgrade | D-F02/C-F05 | P0 |
| بسته‌بندی MCP موجود | C-F09 | P0 |
| اختلاف Patcher و Source | C-F06 | P0 |
| اجرای خودکار Patcher | D-F06/C-F07 | P0 |
| مسدودی FIFO سراسری | D-F04/C-F01 | P0 |
| Windows transport و portability | D-F05/C-F08 | P0 |
| اعتماد زنجیره تامین Ghost | C-F02 | P0 |
| همگام‌سازی upstream | C-F03 | P0 |
| SQL مستقیم و credential argv | D-F07/C-F13 | P1 |
| ACL Windows | C-F10 | P1 |
| retry و cancellation | C-F14 | P1 |
| repair هم‌نسخه | C-F15 | P1 |
| دانلود تکراری | C-F11 | P1 |
| افشای جزئیات آزمایشگاه | C-F12 | P1 |
| OAuth compatibility | D-F10 | بررسی |
| کد تاریخی | D-F08/C-F16 | P2 |

## تصمیم‌های اجرایی
معماری و برند پذیرفته‌شده حفظ شوند. Hook و Router موجود حذف نشوند؛ Scheduler جایگزین routing نیست. FIFO مصوب مالک بدون بررسی قرارداد مأموریت حذف نشود؛ رفع head-of-line blocking با حفظ ترتیب لازم بررسی شود. کلید عمومی upstream و شناسه داخلی binary حفظ شوند. سیاست اعتماد انتشار Ghost با حفظ خودکارسازی و کنترل امنیتی مستند بررسی شود. ابزارهای upstream به عنوان upstream مشخص شوند، نه حذف خودسرانه. هیچ controller/adapter/queue/database/scheduler جدید ایجاد نشود. T14 تنها gate نهایی و T15 مستندات است.

## ترتیب اصلاح در مأموریت جاری
Build/Release و sync، Installer/Upgrade، بسته‌بندی MCP موجود، اصلاح Sequence/Router، Patcher و Windows transport، T14 و T15. یافته‌ها تا راستی‌آزمایی و اصلاح باز هستند. گزارش Claude از حذف برند در upgrade حمایت می‌کند ولی حذف قطعی MCP/Ghost را تایید نمی‌کند. ادعای DeepSeek درباره نبود برند در binary پذیرفته نیست. گزارش کامل ممیزان در این سند بازنشر نشده است.

## 2026-12-24 — اجرای اصلاحات (FRM-PRODUCT-COMPLETION-001)

| شناسه | موضوع | وضعیت | شواهد / توضیح |
| --- | --- | --- | --- |
| C-F01 / D-F04 | Head-of-Line Blocking در Sequence | `FIXED_IN_SOURCE` | `farman-mcp/farman_sequence.py`: صف‌بندی FIFO به ازای هر `lane` مستقل (پیش‌فرض `device:<id>`) با پشتیبانی `depends_on` و state پایانی `refused`؛ آزمون واحد PASS |
| C-F02 | امنیت زنجیره تأمین Ghost | `FIXED_IN_SOURCE` | `providers/ghost/lifecycle/discover-release.py` و `.github/workflows/ghost-package-bank.yml`: تطبیق digest API گیتهاب با `SHA256SUMS` بالادستی و ثبت `provenance`؛ انتشار خودکار بدون توکن روی سرور |
| C-F03 | عقب‌ماندگی از Upstream | `VERIFIED_IN_CI` | RMMZit `v0.28.0` (`2c09c0cd5e6d`) در `f5ce74f` ادغام و در CI ساخته شد |
| C-F04 / D-F01 | Installer و Artifact ریبرندشده | `FIXED_IN_SOURCE` | `farman-build.yml` بسته‌های DEB/RPM برنددار همراه MCP و Ghost می‌سازد؛ `packaging/install.sh` با حذف `SKIP_PKG` بسته رسمی فرمان را نصب می‌کند و بدون امضا فقط با `--allow-unsigned-candidate` پیش می‌رود |
| C-F05 / D-F02 | Native Upgrade و حفظ برند | `PENDING_OPERATIONAL_ACCEPTANCE` | `server-postinstall.sh` اجرای ریشهٔ Patcher را در نصب/ارتقای DEB/RPM پوشش می‌دهد؛ حفظ برند در Native UI Upgrade هنوز اثبات نشده؛ کلید اختصاصی پیش‌نیاز نیست. ابتدا مسیر upstream امضاشده و اعمال مجدد برند و Patcher موجود بررسی شود |
| C-F06 | اختلاف Source Patcher و Release | `FIXED_IN_SOURCE` | نسخه `providers/ghost/VERSION` به `1.2.0` افزایش یافت و از `farman-build.yml` بسته‌بندی و منتشر می‌شود |
| C-F07 / D-F06 | اجرای خودکار Patcher | `FIXED_IN_SOURCE` | `ExecStartPost` غیرمجاز از `rmmzit-server.service` حذف و به hook استاندارد root در `packaging/linux/server-postinstall.sh` با `flock` و `-version` اصلاح‌شده منتقل شد |
| C-F08 / D-F05 | Windows Transport و Portability | `FIXED_IN_SOURCE` | مسیر `INTERNAL_LAB_ARCHIVE` از پیش‌فرض عمومی حذف شد (`C:\ProgramData\Farman\Ghost` قابل پیکربندی)؛ `invoke.ps1` و `ghost_route.py` از correlation ID به ازای هر درخواست و مسیر version-independent پشتیبانی می‌کنند |
| C-F09 | بسته‌بندی MCP موجود | `FIXED_IN_SOURCE` | مسیر رسمی `farman-mcp/` (نسخه `0.3.0`) شامل `install-mcp.sh`، `build-component.sh`، `requirements.txt`، `farman-mcp.service` و `farman-mcp.env.example` ایجاد شد؛ `audit/runtime-mcp/` به عنوان snapshot تاریخی منجمد حفظ شد |
| C-F10 | Windows ACL | `FIXED_IN_SOURCE` | `ensure-windows.ps1` و `register-transport.ps1` با `icacls` دسترسی نوشتن به باینری‌ها و `invoke.ps1` را به `SYSTEM` و `Administrators` محدود می‌کنند |
| C-F11 | دانلودهای تکراری Ghost | `FIXED_IN_SOURCE` | `ensure-linux.sh` و `ensure-windows.ps1` قبل از دانلود، نسخه و SHA256 نصب‌شده را بررسی می‌کنند و در حالت سالم فوراً خارج می‌شوند |
| C-F12 | افشای جزئیات محیط عملیاتی | `FIXED_IN_SOURCE` | دامنه‌ها، device IDها و مسیرهای آزمایشگاهی از پیش‌فرض `farman-mcp/`، `ghost_route.py`، `register-native.py` و `skills/ghost-native/SKILL.md` حذف و به متغیرهای محیطی منتقل شدند |
| C-F13 / D-F07 | SQL مستقیم و Credential Handling | `FIXED_IN_SOURCE` | `discover-release.py`، `sync-os-tags.py` و `register-native.py` رمز پایگاه داده را از طریق متغیرهای محیطی `libpq` (`PGPASSWORD` و غیره) ارسال می‌کنند و هیچ URL رمزدار در `argv` قرار نمی‌گیرد |
| C-F14 | Retry، Idempotency و Cancellation | `FIXED_IN_SOURCE` | `rmmzit_adapter.py` و `farman_sequence.py` خطاهای `409/429/5xx` و شبکه را retryable/ambiguous با backoff نمایی تفکیک می‌کنند؛ `farman_cancel_job` و حالت `refused` اضافه شد؛ تماس‌های Ghost کلید idempotency یکتا به ازای هر فراخوانی دارند |
| C-F15 | Same-version Repair | `FIXED_IN_SOURCE` | اصلاح `3be2ac0` حفظ شد؛ `--repair` در `install.sh` و تعمیر فایل خراب در `ensure-linux.sh`/`ensure-windows.ps1` اضافه شد |
| C-F16 | کدهای تاریخی و کیفیت نگهداری | `FIXED_IN_SOURCE` | تفکیک `audit/runtime-mcp/` (منجمد) از `farman-mcp/` (فعال) و افزودن آزمون‌های واحد |
| D-F08 | تفکیک Releaseهای Upstream و Farman | `FIXED_IN_SOURCE` | `COMPONENTS.json` و عنوان Releaseها صریحاً وضعیت امضا و مبدا Farman را از Upstream تفکیک می‌کنند؛ اسکریپت‌های Upstream دست‌نخورده حفظ شدند |
| D-F09 | محدودیت زمانی Idempotency و Recovery | `FIXED_IN_SOURCE` | با `internal/store/idempotency.go` (`IdempotencyTTL = 24h`) تطبیق داده شد؛ پس از ۲۴ ساعت، وضعیت به `expired` تغییر می‌کند تا lane مسدود نماند |
| D-F10 | سازگاری OAuth و MCP SDK | `PENDING_OPERATIONAL_ACCEPTANCE` | `farman_token_verifier.py` با `mcp==1.30.0`، `AuthSettings` و `PyJWT==2.15.1` (بررسی `exp/iss/aud/sub/scope/client_id`) هم‌راستا و پیکربندی‌پذیر شد؛ آزمون زنده با Logto نیازمند محیط عملیاتی است |

### پیشنهادهای ردشده (طبق تصمیم مالک)
- تغییر نام باینری به `farman-server` یا تغییر نام سرویس/بسته: `REJECTED_WITH_EVIDENCE`
- بازنویسی معماری MCP، ایجاد Controller/Adapter/Queue/DB/Scheduler موازی: `REJECTED_WITH_EVIDENCE`
- حذف اسکریپت‌های Upstream (`tools/release/*.sh`): `REJECTED_WITH_EVIDENCE`
- امضای بسته Farman با فرض دسترسی به کلید خصوصی Upstream: `REJECTED_WITH_EVIDENCE`
- اعلام تکمیل عملیاتی T14 بدون اجرای واقعی روی سرورها: `REJECTED_WITH_EVIDENCE`

### اصلاح مسیر مالک (2026-12-24)
REM-03: DEFERRED — کلید اختصاصی از مسیر بحرانی خارج شد. REM-04: OPEN — حفظ برند در ارتقای بومی با زنجیره اعتماد upstream بررسی شود. REM-05 تا REM-12 بدون وابستگی به Signing ادامه یابند. هیچ تغییر TrustedKeys یا Agent و هیچ حذف کنترل امضا انجام نشود.

تصریح مالک: چرخه Agent خارج از Scope است؛ هیچ تسک مستقل مربوط به ساخت، امضا، انتشار، ارتقا یا آزمون Agent در پایپلاین فرمان تعریف نشود.
