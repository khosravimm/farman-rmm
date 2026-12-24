# FARMAN — جمع‌بندی نشست تکمیل کارهای Freecode

زمان: 2026-12-25  
مخزن مرجع: khosravimm/farman-rmm / main  
Commit مبنا: 0a4249a58d3506c8a5410040f6aa096f3caf183f  
Release: farman-0.28.0-rc-0a4249a58d35

## کارهای انجام‌شده

1. بسته Release روی LAB-GitLab با ۱۲/۱۲ Checksum و SOURCE_COMMIT منطبق تأیید شد.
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
