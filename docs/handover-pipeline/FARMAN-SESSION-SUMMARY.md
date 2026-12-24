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
