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

## 2026-12-24 — اجرای اصلاحات
- C-F03: upstream v0.28.0 merged in f5ce74f; build 51458295173 success; candidate published.
- C-F15: source patcher now rejects older Ghost bundles before mutation and permits equal-version repair. Release/deployment and T14 pending.
