# سند جامع شناخت، مدیریت و راهبری پروژه فرمان | Farman

> **طبقه‌بندی محرمانگی (مرتبط با `F-12`):** این سند یک **نسخه پاک‌سازی‌شده (Redacted) برای انتشار در مخزن عمومی** است؛ نام ماشین‌های آزمایشگاهی و مسیرهای حساس داخلی با برچسب‌های جایگزین شده‌اند. پیش از انتشار هر نسخه از آن در مخزن عمومی `GitHub`، اطلاعات زیرساختی و محیط‌های اختصاصی آزمایشگاه باید بازبینی و حذف یا جایگزین شوند.

این گزارش فراتر از یک گزارش پیشرفت یا راهنمای نصب است. هدف، ایجاد یک مرجع انتقال دانش پروژه (**Project Knowledge & Engineering Handover**) است؛ به‌گونه‌ای که یک ایجنت جدید بتواند بدون وابستگی به تاریخچه گفتگوهای قبلی، پروژه را بشناسد، منطق تصمیمات را درک کند، کدها را تحلیل کند، نواقص را اصلاح کند و محصول را به مرحله بهره‌برداری برساند.

مبنای گزارش، پروژه رسمی `khosravimm/farman-rmm` است. میان چهار موضوع تفکیک صریح وجود دارد:

* قابلیت‌های اصلی محصول بالادستی `RMMZit` که فرمان از آن‌ها استفاده می‌کند.

* تغییرات اختصاصی فرمان و علت ایجاد هر تغییر.

* قابلیت‌های پیاده‌سازی‌شده و دارای شواهد عملیاتی.

* قابلیت‌های ناقص، اصلاحات تحویل‌نشده و مواردی که هنوز پذیرش عملیاتی نشده‌اند.

سند انتقال دانش نباید جایگزین سند معماری مصوب `FAB-001` شود؛ بلکه باید آن را همراه با کد، تاریخچه تصمیمات، مستندات فنی و شواهد اجرایی قابل فهم کند.

## ۱. شناسنامه پروژه

| مشخصه | مقدار | 
| ----- | ----- | 
| نام فارسی | فرمان | 
| نام انگلیسی | Farman | 
| ماهیت محصول | AI-enabled Remote Monitoring and Management | 
| مالک پروژه | محمدمهدی خسروی | 
| محصول پایه | RMMZit | 
| مخزن رسمی | `khosravimm/farman-rmm` | 
| شاخه مرجع | `main` | 
| نسخه محصول پایه | `0.28.0` | 
| سند معماری مرجع | `FAB-001` | 
| نسخه سند معماری | `0.2.2` | 
| مؤلفه MCP در سورس محصول | `0.3.0` | 
| مؤلفه یکپارچه‌سازی Ghost | `1.2.0` | 
| نسخه موتور Ghost | `0.24.8` | 
| تاریخ گزارش | ۲۴ دسامبر ۲۰۲۶ | 
| وضعیت پذیرش نهایی | تکمیل نشده (`PENDING_OPERATIONAL_ACCEPTANCE`) | 

آخرین Commit مخزن رسمی که در این نوبت مستقیماً از `<INTERNAL-BUILD-HOST>` احراز شده است:

```
b79466713783d792f6504f79918682fdd1ab5801

```

نسخه `0.2.3` سند معماری و بسته `FRM-PRODUCT-DELIVERY-001` هنوز در این Commit ادغام نشده‌اند.

## ۲. هدف و فلسفه ایجاد پروژه

### ۲.۱. مسئله اصلی

سامانه‌های متداول RMM امکانات مناسبی برای مدیریت متمرکز تجهیزات، اجرای دستورات، مانیتورینگ، مدیریت اسکریپت‌ها و زمان‌بندی عملیات دارند؛ اما معمولاً برای تعامل مستقیم و پیوسته با ایجنت‌های هوش مصنوعی طراحی نشده‌اند.

در مقابل، بسیاری از MCP Serverهای مدیریت سیستم، تنها امکان اتصال به یک دستگاه یا اجرای مجموعه محدودی از ابزارها را فراهم می‌کنند و فاقد زیرساخت کامل مدیریت تجهیزات هستند. پروژه فرمان با هدف ترکیب این دو دسته قابلیت ایجاد شده است.

### ۲.۲. مأموریت محصول

تبدیل `RMMZit` به یک زیرساخت مدیریت متمرکز تجهیزات، قابل استفاده توسط انسان و ایجنت‌های هوش مصنوعی، با حفظ قابلیت‌های بومی محصول و افزودن امکان تعامل مستقیم با سیستم‌عامل و محیط گرافیکی تجهیزات از طریق `Ghost`.

فرمان باید به ایجنت هوش مصنوعی اجازه دهد از طریق **یک اتصال MCP**، عملیات مدیریتی را روی مجموعه‌ای از تجهیزات انجام دهد.

### ۲.۳. کاربردهای محصول

| حوزه | کاربرد | 
| ----- | ----- | 
| مدیریت زیرساخت | شناسایی، مدیریت و پایش سرورها و ایستگاه‌های کاری | 
| مدیریت سیستم‌عامل | اجرای `Bash` و `PowerShell` | 
| مدیریت نرم‌افزار | نصب، پیکربندی، ارتقا و عیب‌یابی نرم‌افزار | 
| مدیریت محیط گرافیکی | تعامل با پنجره‌ها، دسکتاپ و برنامه‌های گرافیکی | 
| مدیریت پروژه‌های فنی | اجرای پایپلاین‌های عملیاتی توسط ایجنت | 
| DevOps | مدیریت Repository، Build، CI/CD و Release | 
| مدیریت دانش | دسترسی به مستندات و بانک دانش تجهیزات | 
| امنیت اطلاعات | بررسی پیکربندی، جمع‌آوری شواهد و ممیزی فنی | 
| اتوماسیون | اجرای وظایف زمان‌بندی‌شده با امکانات بومی `RMMZit` | 
| مدیریت چندسیستمی | اجرای عملیات وابسته به یکدیگر روی تجهیزات مختلف | 

فرمان قرار نیست یک سیستم‌عامل، یک RMM جدید، یک Agent Framework مستقل یا یک مدل زبانی باشد؛ بلکه زیرساخت اجرایی و ارتباطی مورد نیاز ایجنت‌های هوش مصنوعی برای مدیریت محیط‌های واقعی است.

## ۳. معماری کلان محصول

> **توجه:** نمای زیر معماری هدف (Target Architecture) است و به‌تنهایی گواه پذیرش تمام مؤلفه‌ها در نسخه جاری نیست.

```
[AI Agent / MCP Client]
          │  (MCP Streamable HTTP + OAuth/OIDC)
          ▼
     [Logto (Auth)] ──► اعتبارسنجی توکن در farman_token_verifier.py
          │
          ▼
[Farman MCP / FastMCP] ──► [State DB (Per-Lane Sequence & Recovery)]
          │
          ├──► [Ghost Provider / Router] ──► (Ghost MCP stdio روی دستگاه)
          │
          ▼  (Native RMMZit API)
  [RMMZit Core Server] ◄──► [PostgreSQL]
          │
          ├──► [رابط وب برنددار Farman] (مدیریت انسانی)
          └──► [RMMZit Agent موجود] ──► اجرای Native Task روی Linux / Windows

```

### ۳.۱. اصول معماری

اصل بنیادین پروژه، استفاده حداکثری از قابلیت‌های موجود `RMMZit` و `Ghost` است.

| لایه | فناوری یا مؤلفه | مسئولیت | 
| ----- | ----- | ----- | 
| RMM Core | RMMZit | مدیریت تجهیزات و اجرای عملیات | 
| Presentation | رابط وب RMMZit | نمایش برند فرمان و مدیریت انسانی | 
| Authentication | Logto | احراز هویت و صدور توکن OAuth | 
| AI Interface | Farman MCP / FastMCP | ارائه ابزارها به ایجنت‌های هوش مصنوعی | 
| Integration | Ghost Provider / Router | اتصال ابزارهای Ghost به MCP موجود | 
| Orchestration | Native Jobs و Sequence موجود | مدیریت اجرای وظایف | 
| Persistence | PostgreSQL و State DB موجود | نگهداری داده‌ها و وضعیت اجرا | 
| Endpoint Runtime | RMMZit Agent موجود و Ghost | اجرای عملیات روی تجهیزات | 
| Distribution | GitHub Releases و Ghost Bank | توزیع مؤلفه‌های نسخه‌بندی‌شده | 
| Release Engineering | GitHub Actions و <INTERNAL-BUILD-HOST> | ساخت، کنترل کیفیت و انتشار | 

### ۳.۲. محدوده قطعی پروژه

* **داخل محدوده:** ریبرندینگ، یکپارچه‌سازی MCP، اتصال Ghost، Patcher خودکار، بسته‌بندی محصول، مدیریت نسخه‌ها، نصب، ارتقا، تعمیر و پذیرش عملیاتی.

* **خارج از محدوده:** توسعه یا تغییر چرخه عمر RMMZit Agentها، ایجاد RMM جدید، ایجاد Authorization Server اختصاصی، ایجاد کنترل‌کننده یا پایگاه داده موازی، تغییر خودسرانه IAM/RBAC و بازطراحی قابلیت‌های پذیرفته‌شده.

Agentهای `RMMZit` صرفاً وابستگی بومی محصول هستند و فرمان از امکانات موجود آن‌ها استفاده می‌کند.

## ۴. منابع اصلی و وابستگی‌های پروژه

| شناسه | منبع | نقش | مرجع دقیق URL/پیکربندی | 
| ----- | ----- | ----- | ----- | 
| `SRC-01` | Farman Repository | تنها مخزن رسمی پروژه | `https://github.com/khosravimm/farman-rmm` | 
| `SRC-02` | RMMZit | محصول بالادستی RMM | در `.github/workflows/farman-upstream-sync.yml` احراز شود | 
| `SRC-03` | Ghost | موتور مستقل تعامل با سیستم | در `.github/workflows/ghost-package-bank.yml` احراز شود | 
| `SRC-04` | Logto | زیرساخت OAuth و OIDC | طبق تنظیمات محیطی `farman-mcp.env` | 
| `SRC-05` | MCP Specification | قرارداد ارتباط با کلاینت‌های AI | مستندات رسمی MCP | 
| `SRC-06` | MCP Python SDK | پیاده‌سازی MCP Server | مطابق `farman-mcp/requirements.txt` | 
| `SRC-07` | PostgreSQL | پایگاه داده RMMZit | سرویس محلی/تنظیمات `<SERVER-ENV-PATH>` | 
| `SRC-08` | Farman Releases | انتشار Artifactهای فرمان | Releases مخزن `khosravimm/farman-rmm` | 
| `SRC-09` | Ghost Package Bank | بانک توزیع نسخه‌های Ghost | شاخه `ghost-package-bank` در مخزن رسمی | 
| `SRC-10` | Farman Actions | شواهد Build و کنترل کیفیت | Actions مخزن `khosravimm/farman-rmm` | 

مخازن قدیمی فرمان صرفاً ارزش تاریخی دارند و نباید به عنوان مرجع توسعه یا انتشار محصول استفاده شوند.

## ۵. تغییرات نسبت به محصول اصلی RMMZit

### ۵.۱. ماتریس تغییرات محصول

| شناسه | قابلیت | محصول اصلی | تغییر فرمان | علت | 
| ----- | ----- | ----- | ----- | ----- | 
| `CHG-01` | هویت محصول | RMMZit | نمایش Farman | هویت مستقل محصول | 
| `CHG-02` | دریافت به‌روزرسانی | Upstream | همگام‌سازی خودکار سورس | حفظ سازگاری با نسخه اصلی | 
| `CHG-03` | Build | ساخت محصول اصلی | Build نسخه برنددار | حفظ برند در نسخه‌های بعدی | 
| `CHG-04` | ارتباط با AI | امکانات بومی محصول | Farman MCP | اتصال مستقیم ایجنت‌های AI | 
| `CHG-05` | احراز هویت MCP | مستقل از نیاز فرمان | یکپارچه‌سازی Logto | استفاده از OAuth استاندارد | 
| `CHG-06` | اجرای پیوسته | Native Task | Sequence موجود MCP | حفظ ترتیب مأموریت‌ها | 
| `CHG-07` | بازیابی اجرا | Native Task State | Recovery/Reconcile | بازیابی وضعیت MCP پس از Restart | 
| `CHG-08` | دانش ابزارها | مستندات محصول | Skills | آموزش نحوه استفاده به ایجنت | 
| `CHG-09` | تعامل گرافیکی | امکانات بومی RMM | Ghost Integration | افزایش قابلیت مدیریت محیط کاربر | 
| `CHG-10` | مدیریت ابزار Ghost | مستقل | Ghost Provider و Router | استفاده از یک اتصال MCP | 
| `CHG-11` | مدیریت نسخه Ghost | انتشار مستقل | Ghost Package Bank | توزیع متمرکز و قابل ردیابی | 
| `CHG-12` | نصب Ghost | مستقل | Linux/Windows Manager | نصب و ارتقای خودکار | 
| `CHG-13` | ثبت ابزارهای مدیریتی | Native Script Library | چهار اسکریپت اختصاصی | استفاده از زیرساخت بومی | 
| `CHG-14` | زمان‌بندی | Native Scheduler | برنامه‌های زمان‌بندی Ghost | خودکارسازی چرخه Ghost | 
| `CHG-15` | نصب محصول | Installer بالادستی | Installer یکپارچه | تحویل محصول کامل | 
| `CHG-16` | عملیات پس از نصب | Postinstall بومی | Ghost Patcher | حفظ Integration در ارتقا | 
| `CHG-17` | انتشار | Release بالادستی | Farman Release | انتشار نسخه مستقل فرمان | 
| `CHG-18` | کنترل کیفیت | آزمون‌های بالادستی | آزمون‌های Integration | کنترل تغییرات اختصاصی | 

### ۵.۲. مؤلفه‌هایی که نباید تغییر کنند

یکی از مهم‌ترین تصمیمات پروژه، حفظ هویت داخلی و قراردادهای فنی `RMMZit` بوده است.

| مؤلفه | سیاست | 
| ----- | ----- | 
| نام باینری `rmmzit-server` | حفظ | 
| نام سرویس `rmmzit-server.service` | حفظ | 
| نام بسته `rmmzit-server` | حفظ | 
| پروتکل ارتباط با Agentها | حفظ | 
| Agentهای رسمی | خارج از محدوده تغییر | 
| Database Schema بالادستی | حفظ | 
| Native API | حفظ | 
| Native Script Library | استفاده مجدد | 
| Native Scheduler | استفاده مجدد | 
| Native Update Helper | حفظ | 
| کلیدهای اعتماد بالادستی | حفظ | 
| مجوزهای نرم‌افزار | حفظ | 
| Ghost Engine | مستقل و بدون Fork اختصاصی | 

هدف این سیاست، کاهش هزینه نگهداری، جلوگیری از ایجاد انشعاب غیرضروری و امکان استفاده مستمر از توسعه‌ها و اصلاحات امنیتی محصولات اصلی است.

## ۶. ریبرندینگ فرمان

### ۶.۱. هدف ریبرندینگ

ایجاد هویت مستقل `Farman` در لایه نمایش، بدون تغییر هویت داخلی محصول. ریبرندینگ پذیرفته‌شده شامل نام نمایشی، عنوان مرورگر، معرفی محصول و پیوندهای مرتبط با پروژه است. تغییر گسترده نام‌های داخلی، نام سرویس‌ها، ساختار دیتابیس و پروتکل‌ها جزو این مأموریت نیست.

### ۶.۲. فایل‌های اصلی

| فایل | مسئولیت | 
| ----- | ----- | 
| `internal/web/templates/_layout.html` | نمایش هویت محصول در رابط وب | 
| `internal/web/brand_internal_test.go` | کنترل صحت ریبرندینگ | 
| `README.md` | معرفی محصول | 
| `FARMAN.md` | ثبت محدوده و شواهد پذیرش ریبرندینگ | 
| `brand/` | دارایی‌های گرافیکی موجود | 
| `.github/workflows/farman-build.yml` | ساخت و انتشار نسخه برنددار | 
| `.github/workflows/farman-upstream-sync.yml` | همگام‌سازی با محصول اصلی | 

### ۶.۳. جریان ریبرندینگ و ساخت

```
RMMZit Upstream (دریافت تغییرات محصول اصلی)
        │
        ▼
Upstream Sync (ادغام تغییرات در مخزن فرمان)
        │
        ▼
Accepted Branding (حفظ تغییرات پذیرفته‌شده برند)
        │
        ▼
Brand Test + Build (آزمون برند و ساخت باینری)
        │
        ▼
Farman Release (بسته برنددار با شناسنامه نسخه و سورس)

```

### ۶.۴. شواهد تاریخی پذیرش

* Commit ریبرندینگ پذیرفته‌شده: `a6c69834b48a10a7be21fa2b708d459f21aef3f4`

* Build: `51198840122`

* Security: `51198840115`

* Scorecard: `51198840151`

این موارد از سوابق پروژه استخراج شده‌اند و با پذیرش یکپارچه نسخه جدید محصول متفاوت‌اند.

### ۶.۵. دستور مدیریتی

ایجنت جدید نباید ریبرندینگ را از ابتدا طراحی یا پیاده‌سازی کند. باید ابتدا فایل‌ها، Workflowها و آزمون‌های موجود را مطالعه کرده و همان سازوکار پذیرفته‌شده را در چرخه نصب و ارتقا حفظ کند.

## ۷. زیرساخت Farman MCP

### ۷.۱. علت ایجاد

MCP لایه‌ای است که قابلیت‌های اجرایی فرمان را در قالب ابزارهای قابل استفاده توسط مدل‌های هوش مصنوعی ارائه می‌دهد. به جای ایجاد یک اتصال مستقل برای هر دستگاه، `Farman MCP` از Device Registry موجود در `RMMZit` استفاده می‌کند و عملیات را از طریق API بومی به دستگاه موردنظر ارسال می‌کند.

### ۷.۲. مسیرهای ارتباطی

| رابط | مسئولیت | 
| ----- | ----- | 
| MCP Streamable HTTP | ارتباط کلاینت AI با فرمان | 
| OAuth/OIDC | احراز هویت کلاینت | 
| Native RMMZit API | ارتباط Controller با سرور | 
| Native Task | ارسال عملیات به دستگاه | 
| Task/Run Result | دریافت وضعیت و خروجی عملیات | 
| Ghost MCP stdio | ارتباط با موتور Ghost روی دستگاه | 

### ۷.۳. ساختار سورس رسمی

```
farman-mcp/
├── VERSION
├── build-component.sh
├── install-mcp.sh
├── farman-mcp.service
├── farman-mcp.env.example
├── requirements.txt
├── farman-controller.py
├── rmmzit_adapter.py
├── farman_token_verifier.py
├── farman_sequence.py
├── farman_task_reconcile.py
├── farman_recovery_migration.py
├── skills/
│   └── farman-native/
│       └── SKILL.md
└── tests/
    └── test_mcp_core.py

```

### ۷.۴. مسئولیت فایل‌ها

| فایل | مسئولیت و علت ایجاد | 
| ----- | ----- | 
| `farman-controller.py` | ثبت ابزارهای MCP، دریافت درخواست و مدیریت جریان اجرا | 
| `rmmzit_adapter.py` | تبدیل درخواست MCP به Native API | 
| `farman_token_verifier.py` | اعتبارسنجی توکن‌های صادرشده توسط Logto | 
| `farman_sequence.py` | نگهداری ترتیب اجرای عملیات و وضعیت درخواست | 
| `farman_task_reconcile.py` | تطبیق وضعیت محلی با وضعیت Native Task | 
| `farman_recovery_migration.py` | بازیابی و سازگاری وضعیت‌های قبلی | 
| `install-mcp.sh` | نصب نسخه رسمی مؤلفه MCP | 
| `build-component.sh` | ساخت Artifact مستقل و نسخه‌دار MCP | 
| `farman-mcp.service` | تعریف سرویس systemd (پورت و مسیر اجرا باید از همین فایل احراز شود) | 
| `farman-mcp.env.example` | الگوی کامل متغیرهای محیطی الزامی سرویس MCP | 
| `requirements.txt` | وابستگی‌های Python | 
| `test_mcp_core.py` | آزمون‌های هسته MCP | 
| `SKILL.md` | دستورالعمل استفاده صحیح توسط ایجنت | 

### ۷.۵. ابزارهای شناخته‌شده MCP

| ابزار | کاربرد | 
| ----- | ----- | 
| `farman_list_devices` | دریافت فهرست تجهیزات | 
| `farman_submit_script` | ثبت درخواست اجرای اسکریپت | 
| `farman_job_status` | مشاهده وضعیت اجرای Job | 
| `farman_run_result` | دریافت نتیجه نهایی | 
| `farman_controller_status` | بررسی وضعیت Controller | 
| `farman_list_skills` | دریافت فهرست مهارت‌ها | 
| `farman_load_skill` | مطالعه راهنمای یک مهارت | 

نام و Schema ابزارهای دیگر باید از اتصال واقعی MCP استخراج شوند؛ نباید از روی نام فایل‌ها حدس زده شوند.

### ۷.۶. نمونه چرخه اجرای عملیات

نمونه زیر قرارداد مفهومی ثبت درخواست اجرای یک فرمان ساده روی Linux را نشان می‌دهد:

```
{
  "device_id": 4,
  "shell": "bash",
  "timeout": 60,
  "idempotency_key": "example-linux-health-001",
  "script": "hostname; uptime; df -h"
}

```

پس از ثبت درخواست، چرخه پیگیری به‌صورت زیر است:

1. Controller درخواست را با `idempotency_key` در `state.db` ثبت می‌کند و آن را از طریق `rmmzit_adapter.py` به Native Task در `RMMZit` می‌فرستد.

2. کلاینت AI با فراخوانی دوره‌ای `farman_job_status` وضعیت اجرا (در صف، در حال اجرا، پایان‌یافته یا ناموفق) را بررسی می‌کند.

3. پس از رسیدن به وضعیت نهایی، کلاینت با فراخوانی `farman_run_result` خروجی استاندارد، خطا و کد خروج را دریافت می‌کند.

4. در صورت Restart سرویس MCP پیش از اتمام کار، `farman_task_reconcile.py` وضعیت محلی را با وضعیت واقعی Native Task در `RMMZit` تطبیق می‌دهد.

> نمونه فوق برای توضیح رابط است؛ شناسه دستگاه و کلید `idempotency_key` باید در اجرای واقعی متناسب با محیط انتخاب شوند.

### ۷.۷. وضعیت صف و بازیابی

نسخه عملیاتی تاریخی MCP از FIFO پایدار برای اجرای متوالی استفاده می‌کرد. ممیزی مستقل نشان داد صف سراسری می‌تواند باعث **Head-of-Line Blocking** شود؛ یعنی یک عملیات طولانی یا مبهم مانع اجرای سایر عملیات شود.

در Commit `ae1a593` نسخه Canonical MCP با سازوکار **Per-Lane Sequence** ایجاد شده است تا انسداد غیرضروری عملیات مستقل برطرف شود و هم‌زمان ترتیب عملیات وابسته به یک مأموریت حفظ گردد. سازگاری این پیاده‌سازی با قرارداد اجرای پیوسته موردنظر مالک، بازیابی پس از Restart و Idempotency بومی `RMMZit` هنوز باید در پذیرش نهایی (`T14`) احراز شود.

## ۸. یکپارچه‌سازی Ghost

### ۸.۱. علت انتخاب Ghost

`RMMZit` برای مدیریت تجهیزات و اجرای اسکریپت‌ها زیرساخت مناسبی فراهم می‌کند؛ `Ghost` قابلیت‌های مکمل برای تعامل با سیستم‌عامل، محیط گرافیکی و برنامه‌های کاربردی ارائه می‌دهد. انتخاب Ghost پس از بررسی و پذیرش قابلیت‌های آن توسط مالک انجام شده است. Ghost باید محصولی مستقل باقی بماند؛ فرمان مسئول توسعه موتور Ghost نیست بلکه مسئول نصب، مدیریت نسخه، اتصال و ارائه ابزارهای آن در MCP موجود است.

### ۸.۲. ساختار سورس

```
providers/ghost/
├── VERSION
├── build-component.sh
├── install-component.sh
├── post-install.sh
├── register-native.py
├── update-router-skills.py
├── ghost_provider.py
├── lifecycle/
│   ├── release.json
│   ├── discover-release.py
│   ├── ensure-linux.sh
│   ├── ensure-windows.ps1
│   └── sync-os-tags.py
├── runtime/
│   ├── ghost_route.py
│   └── windows/
│       ├── register-transport.ps1
│       └── transport/
│           └── invoke.ps1
└── tests/
    └── test_ghost_integration.py

```

### ۸.۳. شناسنامه اسکریپت‌های Ghost

| اسکریپت | ورودی | خروجی و مسئولیت | 
| ----- | ----- | ----- | 
| `build-component.sh` | سورس Integration و بسته Ghost | Artifact نسخه‌دار | 
| `install-component.sh` | بسته Integration | نصب Provider، Router و Skills | 
| `post-install.sh` | تنظیمات و Bundle | اجرای خودکار Patcher | 
| `register-native.py` | DB، OS Tags و Bundle | ثبت چهار اسکریپت بومی و Scheduleها | 
| `update-router-skills.py` | نسخه و Schema ابزارها | به‌روزرسانی Router و Skills | 
| `ghost_provider.py` | کلاینت تزریق‌شده | ارائه ابزارهای Ghost | 
| `ghost_route.py` | درخواست ابزار و دستگاه | مسیریابی عملیات به دستگاه | 
| `discover-release.py` | انتشارهای Ghost | کشف نسخه و به‌روزرسانی بانک | 
| `ensure-linux.sh` | Manifest و Bank URL | نصب یا ارتقای Ghost در Linux | 
| `ensure-windows.ps1` | Manifest و Bank URL | نصب یا ارتقای Ghost در Windows | 
| `sync-os-tags.py` | فهرست دستگاه‌ها | همگام‌سازی برچسب سیستم‌عامل | 
| `register-transport.ps1` | مسیر Ghost و کاربر تعاملی | ثبت Task تعاملی Windows | 
| `invoke.ps1` | درخواست MCP | اجرای Ghost و ثبت پاسخ | 

### ۸.۴. چرخه خودکار Ghost

```
Ghost Upstream Release (نسخه رسمی موتور Ghost)
        │
        ▼
discover-release.py (کشف نسخه و دریافت اطلاعات Artifact)
        │
        ▼
Ghost Package Bank (release.json + packages + SHA256)
        │
        ├──► Linux Manager   → ensure-linux.sh
        └──► Windows Manager → ensure-windows.ps1
        │
        ▼
Ghost Runtime + Tool Schemas (موتور اجرایی و Schema ابزارها)
        │
        ▼
Router + Skills Update (ارائه قابلیت‌ها از طریق MCP موجود)

```

### ۸.۵. چهار اسکریپت بومی فرمان

در مطالعه مستقیم `register-native.py` مشخص شد که چرخه Ghost از چهار اسکریپت مدیریتی موجود استفاده می‌کند:

| نام اسکریپت | محل اجرا | زمان‌بندی فعلی در سورس | 
| ----- | ----- | ----- | 
| `Farman OS Tag Sync` | سرور فرمان | هر ساعت | 
| `Farman Ghost Update Check` | سرور فرمان | هر ۶ ساعت | 
| `Farman Ghost Ensure Linux` | دستگاه‌های دارای `OS-Linux` | هر ساعت | 
| `Farman Ghost Ensure Windows` | دستگاه‌های دارای `OS-Windows` | هر ساعت | 

* اسکریپت‌های Ensure به‌صورت پیش‌فرض با Offset پانزده دقیقه ثبت می‌شوند.

* پارامترهای مهم شامل `GHOST_SCHEDULE_OFFSET`، `GHOST_JOB_TIMEOUT`، `GHOST_ROOT` و `GHOST_PACKAGE_BASE_URL` هستند.

* **نکته و ریسک فنی:** ثبت این اسکریپت‌ها در سورس جاری با **تراکنش مستقیم PostgreSQL** انجام می‌شود، نه از طریق Native API. این واقعیت نباید با ادعای استفاده کامل از Native API اشتباه شود؛ همچنین در صورت تغییر Schema دیتابیس در نسخه‌های آینده `RMMZit`، این اسکریپت ممکن است نیازمند به‌روزرسانی باشد.

### ۸.۶. مسیرهای نصب

| محیط | مسیر | 
| ----- | ----- | 
| Linux | `/opt/farman/ghost/<version>/` | 
| Windows | `C:\ProgramData\Farman\Ghost` | 
| Server Integration | `/opt/farman-mcp/ghost-component/` | 
| Local Package Bank | `/var/lib/rmmzit/ghost-packages/` | 
| Remote Package Bank | شاخه `ghost-package-bank` | 

مسیر تاریخی `<INTERNAL-LAB-ARCHIVE>\Releases\Ghost` مربوط به محیط آزمایشگاهی بوده است و نباید به‌عنوان الزام نصب محصول روی تمام دستگاه‌ها در نظر گرفته شود.

### ۸.۷. نقص فعلی Windows Transport

مطالعه سورس جاری نشان می‌دهد:

* `register-native.py` محتوای `invoke.ps1` را در Windows Manager قرار می‌دهد، اما `register-transport.ps1` را به همان چرخه متصل نکرده است.

* مدیریت ACL مسیر Transport نیازمند اصلاح است.

* نوشتن `active-version.txt` در تمام مسیرهای نصب و تعمیر تضمین نشده است.

* جداسازی کامل مسیر اجرایی از مسیر IPC هنوز در مخزن رسمی ادغام نشده است.

بسته `FRM-PRODUCT-DELIVERY-001` برای رفع این موارد ارائه شده، ولی ادغام و پذیرش آن هنوز اثبات نشده است.

## ۹. Patcher خودکار فرمان

### ۹.۱. هدف

Patcher مؤلفه‌ای برای حفظ یکپارچگی فرمان پس از نصب، ارتقا یا تعمیر محصول است. وظیفه آن ایجاد محصول جدید یا تغییر موتور `RMMZit` نیست؛ باید تغییرات اختصاصی و پذیرفته‌شده فرمان را در چرخه نصب و ارتقا حفظ کند.

### ۹.۲. مسئولیت‌ها

| عملیات | مسئولیت Patcher | 
| ----- | ----- | 
| دریافت تنظیمات | استفاده از تنظیمات موجود سرور | 
| بررسی نسخه | جلوگیری از اعمال Bundle قدیمی | 
| تعمیر هم‌نسخه | امکان اجرای مجدد Idempotent | 
| ثبت اسکریپت‌ها | استفاده از Script Library موجود | 
| ثبت زمان‌بندی | استفاده از Native Scheduler | 
| نصب Integration | حفظ Provider و Router | 
| به‌روزرسانی Skills | هماهنگی با Schema ابزارها | 
| نگهداری Bundle | حفظ نسخه رسمی مؤلفه | 
| بازیابی | بازگردانی تغییرات Integration در صورت خطا | 

### ۹.۳. فایل‌های مرتبط

* `packaging/install.sh`

* `packaging/linux/server-postinstall.sh`

* `providers/ghost/post-install.sh`

* `providers/ghost/install-component.sh`

* `providers/ghost/register-native.py`

* `providers/ghost/update-router-skills.py`

### ۹.۴. الزام حیاتی

پذیرش Patcher تنها با اجرای موفق مستقل آن محقق نمی‌شود. باید یک نصب یا ارتقای واقعی محصول انجام شود و اثبات شود که پس از آن برند فرمان حفظ شده، MCP فعال است، Ghost روی Windows و Linux کار می‌کند، تنظیمات/کاربران/داده‌های قبلی دست‌نخورده مانده‌اند و اجرای Patcher خودکار بوده است. این بخش هنوز در `T14` پذیرش نشده است.

## ۱۰. ساخت، انتشار و ارتقای محصول

### ۱۰.۱. Workflowهای موجود

| Workflow | مسئولیت | 
| ----- | ----- | 
| `farman-upstream-sync.yml` | دریافت و ادغام تغییرات RMMZit | 
| `farman-build.yml` | ساخت و انتشار Artifact فرمان | 
| `ghost-package-bank.yml` | به‌روزرسانی بانک Ghost | 
| `security.yml` | کنترل‌های امنیتی سورس | 
| `scorecard.yml` | ارزیابی امنیت زنجیره تأمین | 
| `docker.yml` | ساخت تصویر Docker | 
| `cla.yml` | مدیریت الزامات مشارکت در پروژه | 

### ۱۰.۲. Artifactهای محصول

| Artifact | محتوا | 
| ----- | ----- | 
| `rmmzit-server` | باینری برنددار سرور | 
| `DEB/RPM` | بسته نصب سرور | 
| `farman-mcp-0.3.0.tar.gz` | مؤلفه MCP | 
| `farman-ghost-1.2.0.tar.gz` | مؤلفه Ghost Integration | 
| `VERSION` | نسخه محصول | 
| `SOURCE_COMMIT` | شناسه سورس مورد استفاده | 
| `COMPONENTS.json` | شناسنامه مؤلفه‌ها | 
| `SHA256SUMS` | کنترل یکپارچگی Artifactها | 
| `License` | مستندات مجوز نرم‌افزار | 

### ۱۰.۳. الگوی نسخه انتشار

```
farman-<upstream-version>-rc-<commit12>

```

برای نمونه: `Farman 0.28.0 RC – b72dbcc5a4e3`. نسخه `RC` به معنی Release Candidate است و نباید با نسخه پذیرفته‌شده عملیاتی اشتباه شود.

### ۱۰.۴. مسئله امضای محصول و تنش با ریبرندینگ (`REM-03` و `REM-04`)

`RMMZit` برای اعتبارسنجی انتشارهای بومی از امضای `Ed25519` استفاده می‌کند. از آنجا که باینری برنددار فرمان با باینری اصلی تفاوت دارد، امضای بسته اصلی اعتبار بسته تغییریافته را اثبات نمی‌کند.

| گزینه | وضعیت | 
| ----- | ----- | 
| حفظ اعتبارسنجی Upstream | الزام قطعی | 
| تغییر `TrustedKeys` | تأیید نشده | 
| ایجاد کلید اختصاصی فرمان | تعویق‌شده (`REM-03`) | 
| استفاده از Candidate بدون امضا | صرفاً آزمون ایزوله | 
| ارتقای بومی همراه با حفظ برند | نیازمند تصمیم معماری و اثبات (`REM-04`) | 

> **نکته معماری مهم:** اگر ریبرندینگ درون خود باینری `rmmzit-server` کامپایل شود، ارتقای بومی با بسته امضاشده بالادستی ذاتاً آن را بازنویسی می‌کند. برای حل پایدار `REM-04` تنها یکی از سه مسیر زیر عملی است:
>
> 1. **جداسازی لایه نمایش:** انتقال تغییرات ظاهری برند به قالب/پراکسی یا لایه خارج از باینری امضاشده (در صورت پشتیبانی معماری).
>
> 2. **Hook پس از ارتقا:** اجرای خودکار Patcher/جایگزینی پس از پایان ارتقای بومی (همراه با ریسک نگهداری).
>
> 3. **بازنگری در `REM-03`:** پذیرش ایجاد کلید امضای اختصاصی فرمان برای انتشار مستقل و امضاشده.

کنترل `SHA256` یکپارچگی فایل را نسبت به Manifest بررسی می‌کند، اما به‌تنهایی جایگزین اعتبارسنجی اصالت انتشار نیست.

### ۱۰.۵. تفاوت دو مسیر ارتقا

```
مسیر ۱ — ارتقا از Installer فرمان:
Farman Release → install.sh → DEB/RPM + MCP → Ghost Patcher

مسیر ۲ — ارتقا از Native UI:
RMMZit Console → Root Helper → Signed Upstream Package → [شكاف حفظ برند: REM-04]

```

مسیر Native UI مستقیماً از `install.sh` عبور نمی‌کند؛ بنابراین اصلاح Installer به‌تنهایی برای تضمین حفظ برند در ارتقای بومی کافی نیست.

## ۱۱. تاریخچه توسعه و مستندات تغییرات کد

| Commit | تغییر | علت | 
| ----- | ----- | ----- | 
| `945f5e2` | ثبت Snapshot سورس MCP عملیاتی | امکان ممیزی مستقل | 
| `94c9136` | ثبت Skills و وابستگی‌های Python | تکمیل شواهد ممیزی | 
| `8ac12f2` | تکمیل فهرست Snapshot و بررسی مخزن | تثبیت Baseline ممیزی | 
| `fd14f92` | ثبت نتایج ممیزی مستقل | تعیین اصلاحات ضروری | 
| `f5ce74f` | ادغام RMMZit 0.28.0 | همگام‌سازی محصول پایه | 
| `3be2ac0` | اصلاح Guard نسخه Ghost | جلوگیری از Downgrade و امکان Repair | 
| `ae1a593` | MCP 0.3.0 و Per-Lane Queue | بسته‌بندی و اصلاح انسداد صف | 
| `67a352a` | Ghost Integration 1.2.0 | اصلاح چرخه نصب، ACL و Correlation | 
| `564fc37` | Installer و بسته یکپارچه | رفع پراکندگی نصب مؤلفه‌ها | 
| `b72dbcc` | FAB-001 v0.2.0 و Runbook | ثبت قراردادهای جدید | 
| `94f6cd9` | اصلاح احراز هویت GitHub در Ghost Bank | رفع خطای HTTP 403 | 
| `e7d0140` | گزارش Redacted یافته‌های Gitleaks | تشخیص امن یافته | 
| `4004bf5` | استثنای دقیق کلید عمومی Upstream | رفع False Positive | 
| `b3a4ddd` | اصلاح دریافت License و ترتیب Metadata | رفع شکست Build | 
| `adbfd7c` | ثبت تصمیم حفظ Trust بالادستی | جلوگیری از توسعه غیرضروری Signing | 
| `ce11078` | حفظ Artifactهای رسمی وابستگی | حذف Local Build Fallback | 
| `026a5d0` | اصلاح Installer | رفع مشکلات Quoting، APT و Archive | 
| `7dffe31` | اصلاح Env و Permission در Patcher | رفع نقص `REM-09` | 
| `b794667` | FAB-001 v0.2.2 | خروج کامل چرخه Agentها از Scope | 

### ۱۱.۱. تفکیک سورس رسمی و Snapshot تاریخی

```
farman-mcp/         # Canonical source
providers/ghost/    # Canonical integration source
audit/runtime-mcp/  # Historical operational snapshot (فقط شاهد ممیزی؛ در Build استفاده نشود)

```

### ۱۱.۲. روش استخراج تغییرات دقیق برای ایجنت

```
git clone https://github.com/khosravimm/farman-rmm.git
cd farman-rmm

git fetch origin main
git checkout main
git pull --ff-only

git log --oneline --decorate -50
git show ae1a593 --stat
git show 67a352a --stat
git show 564fc37 --stat

git log --follow -- packaging/install.sh
git log --follow -- providers/ghost/post-install.sh
git log --follow -- farman-mcp/farman-controller.py

```

مقایسه با نسخه پایه `RMMZit 0.28.0`:

```
BASE=2c09c0cd5e6d4c442566b0bc225031e0917bd413

git merge-base --is-ancestor "$BASE" HEAD
git diff --stat "$BASE" HEAD
git diff --name-status "$BASE" HEAD
git diff "$BASE" HEAD -- packaging/
git diff "$BASE" HEAD -- farman-mcp/
git diff "$BASE" HEAD -- providers/ghost/
git diff "$BASE" HEAD -- .github/workflows/

```

## ۱۲. مستندات رسمی و ترتیب مطالعه

| اولویت | مستند | کاربرد | 
| ----- | ----- | ----- | 
| ۱ | `FARMAN.md` | معرفی، تاریخچه و ریبرندینگ پذیرفته‌شده | 
| ۲ | `FARMAN-ARCHITECTURE-BASELINE.md` | قرارداد معماری `FAB-001` | 
| ۳ | `FRM-GHOST-AUTO-001.md` | مأموریت و چرخه خودکار Ghost | 
| ۴ | `ghost-integration.md` | جزئیات Integration | 
| ۵ | `FRM-INDEPENDENT-AUDIT-001-REVIEW.md` | یافته‌ها و تصمیمات ممیزی | 
| ۶ | `INSTALL-UPGRADE.md` | نصب، ارتقا، Repair و پذیرش | 
| ۷ | Farman Native Skill | قرارداد استفاده از ابزارها | 
| ۸ | Runtime Audit Snapshot | شواهد تاریخی نسخه عملیاتی | 

### ۱۲.۱. سلسله‌مراتب اعتبار اطلاعات

| نوع اطلاعات | مرجع معتبر | 
| ----- | ----- | 
| محدوده و سیاست پروژه | آخرین دستور صریح مالک | 
| معماری مصوب | `FAB-001` | 
| رفتار فعلی نرم‌افزار | سورس واقعی Commit مورد بررسی | 
| وضعیت محیط عملیاتی | خروجی اجرای واقعی و لاگ | 
| وضعیت انتشار | GitHub Release و Artifact | 
| وضعیت آزمون | خروجی آزمون و شناسه Run | 
| وضعیت تکمیل | معیار پذیرش و شواهد تحقق آن | 

### ۱۲.۲. نقص مستندسازی موجود

در مطالعه مستقیم `FAB-001 v0.2.2` مشخص شد که بعضی بخش‌های تاریخی هنوز رفتار نسخه‌های قدیمی را توصیف می‌کنند (مسیر تاریخی `<INTERNAL-LAB-ARCHIVE>`، توصیف Installer و Build قدیمی، و وضعیت‌های Gap پیش از نسخه `0.2.0`). این موارد باید در نسخه بعدی با تفکیک **Historical State**، **Current State** و **Target State** اصلاح شوند.

## ۱۳. محیط توسعه و آزمایشگاه

### ۱۳.۱. زیرساخت اصلی

| دستگاه | نقش | 
| ----- | ----- | 
| `<INTERNAL-FARMAN-SERVER>` / `<INTERNAL-RMMZIT-SERVER>` | سرور عملیاتی فرمان | 
| `<INTERNAL-BUILD-HOST>` | محیط توسعه، Build و Release Engineering | 
| `<INTERNAL-WIN-TEST-HOST>` | محیط آزمایش Windows و مدیریت دانش | 
| `<INTERNAL-WORKSTATION>` | محیط کار مالک و آزمون Windows | 
| `<INTERNAL-LINUX-AI-HOST>` | محیط Linux و کاربردهای هوش مصنوعی | 
| سایر تجهیزات AI-LAB | اهداف عملیاتی Native Task | 

در نام‌گذاری سرور فرمان باید میان نام ماشین مجازی، Hostname سیستم‌عامل و نام ثبت‌شده در Device Registry تمایز قائل شد.

### ۱۳.۲. مسیرهای مهم عملیاتی

| دارایی | مسیر | 
| ----- | ----- | 
| باینری سرور | `/usr/bin/rmmzit-server` | 
| تنظیمات سرور | `<SERVER-ENV-PATH>` | 
| داده‌های سرور | `/var/lib/rmmzit/` | 
| پشتیبان‌های Native Helper | `/var/cache/rmmzit/backups/` | 
| MCP Runtime | `/opt/farman-mcp/` | 
| MCP Configuration | `<MCP-ENV-PATH>` | 
| MCP State | `MCP_STATE_DATABASE` |
| Ghost Integration | `/opt/farman-mcp/ghost-component/` | 
| Skills Manifest | `/opt/farman-mcp/skills/manifest.json` | 
| Patcher Log | `/var/log/farman-ghost-patcher.log` | 
| Workspace توسعه | `<RUNNER-WORKSPACE>` | 
| بانک دانش آزمایشگاه | `<INTERNAL-LAB-ARCHIVE>` | 

### ۱۳.۳. بررسی اولیه محیط

```
systemctl is-active rmmzit-server
systemctl is-active farman-mcp

/usr/bin/rmmzit-server -version

journalctl -u rmmzit-server -n 50 --no-pager
journalctl -u farman-mcp -n 50 --no-pager

sha256sum /usr/bin/rmmzit-server

```

برای بررسی نسخه و وضعیت واقعی MCP از `farman_controller_status` و برای شناسایی تجهیزات از `farman_list_devices` استفاده شود.

## ۱۴. نصب، ارتقا و بازیابی

### ۱۴.۱. نصب تازه

نمونه زیر صرفاً برای نصب Candidate در محیط آزمایشی است:

```
sudo sh packaging/install.sh \
  --allow-unsigned-candidate \
  --farman-release <TAG> \
  --with-mcp \
  --mcp-issuer https://auth.example.com/oidc \
  --mcp-resource https://mcp.example.com/mcp \
  --mcp-scope farman:admin \
  --mcp-allowed-hosts "127.0.0.1:*,localhost:*,mcp.example.com,mcp.example.com:443" \
  --mcp-allowed-origins "https://mcp.example.com" \
  --rmmzit-token-file /path/to/rmmzit-api-token

```

مقادیر دامنه، Token و Tag نمونه هستند. در نصب تازه، اگر Token و تنظیمات MCP تکمیل نشده باشند، Installer ممکن است فایل‌ها را نصب کند ولی سرویس MCP را فعال نکند.

### ۱۴.۲. ارتقا و تعمیر

Installer موجود از انتخاب Release مشخص و گزینه `--repair` برای تعمیر هم‌نسخه پشتیبانی می‌کند. قبل از استفاده عملیاتی، نقص‌های `REM-04` و `REM-05` باید تعیین تکلیف شوند.

### ۱۴.۳. Rollback

| دارایی | نیاز بازیابی | 
| ----- | ----- | 
| Server Binary | نسخه سازگار با دیتابیس | 
| PostgreSQL | وضعیت سازگار با نسخه قبلی | 
| Server Configuration | تنظیمات قبل از تراکنش | 
| MCP Runtime | فایل‌ها و وابستگی‌های قبلی | 
| MCP State | حفظ وضعیت Jobها | 
| Ghost Bundle | نسخه قبلی Integration | 
| Router/Skills | Schema سازگار با Runtime | 

**نقص شناخته‌شده:** بازگردانی باینری قبلی پس از احتمال اجرای Migration دیتابیس می‌تواند به ناسازگاری نسخه منجر شود؛ بنابراین Runbook تاریخی Rollback نباید بدون رفع `REM-05` به‌عنوان دستور بازیابی کامل استفاده شود.

## ۱۵. ممیزی مستقل پروژه

دو گزارش ممیزی مستقل (توسط DeepSeek و Claude) بر مبنای مشترک Commit زیر تهیه شده‌اند:

```
8ac12f2575f5ba4e21d57a0e636b8064a86eb51a

```

### ۱۵.۱. مهم‌ترین یافته‌ها و نگاشت به بسته‌های اصلاحی

| یافته | مسئله | وضعیت | نگاشت REM | 
| ----- | ----- | ----- | ----- | 
| `F-01` | احتمال انسداد صف سراسری MCP | اصلاح سورس؛ پذیرش باز | `REM-07` | 
| `F-02` | اعتماد به بسته‌های Ghost | بخشی اصلاح شده | `REM-10` | 
| `F-03` | عقب‌ماندگی از Upstream 0.28.0 | ادغام انجام شده | — | 
| `F-04` | Installer غیر یکپارچه | اصلاح سورس؛ پذیرش باز | `REM-05` | 
| `F-05` | از دست رفتن برند در Native Upgrade | باز | `REM-04` | 
| `F-06` | نسخه قدیمی Patcher | اصلاح شده در سورس | `REM-09` | 
| `F-07` | اجرای ناقص Postinstall | اصلاح سورس؛ پذیرش باز | `REM-09` | 
| `F-08` | Windows Transport ناقص | باز | `REM-08` | 
| `F-09` | MCP فاقد بسته رسمی | بسته‌بندی انجام شده | `REM-13` | 
| `F-10` | ACL ناامن در مسیرهای Windows | اصلاح کامل ادغام نشده | `REM-08` | 
| `F-11` | دانلود تکراری Ghost | اصلاح سورس | `REM-01` | 
| `F-12` | اطلاعات عملیاتی در مستندات عمومی | نیازمند بازبینی | `REM-12` | 
| `F-13` | انتقال رمز DB از طریق `argv` | تغییر به `libpq env` | — | 
| `F-14` | Idempotency و Recovery | بخشی اصلاح شده | `REM-07` | 
| `F-15` | Guard نامناسب Repair | اصلاح سورس | `REM-05` | 
| `F-16` | ابهام در بعضی اجزای تاریخی | نیازمند نگهداری مستندات | `REM-12` | 

برای نگاشت دقیق شناسه‌های `C-Fxx` و `D-Fxx` باید سند رسمی `FRM-INDEPENDENT-AUDIT-001-REVIEW.md` مطالعه شود.

### ۱۵.۲. سیاست برخورد با یافته‌ها

یافته ممیز باید بررسی شود، اما پیشنهاد ممیز لزوماً تصمیم معماری نیست. ایجاد Scheduler جدید، حذف Router موجود، ایجاد زیرساخت موازی یا تغییر خودسرانه سیاست اعتماد بدون تصمیم مالک نباید پیاده‌سازی شوند.

## ۱۶. آزمون‌ها و شواهد واقعی

### ۱۶.۱. سطوح شواهد

| سطح | تعریف در پروژه | 
| ----- | ----- | 
| `E0` | مطالعه سورس و مستندات | 
| `E1` | آزمون واحد، Mock یا محیط مصنوعی | 
| `E2` | اجرای واقعی محدود | 
| `E3` | اجرای تکرارشده مطابق معیار پذیرش | 

### ۱۶.۲. آخرین نتایج CI احرازشده

| Workflow | Commit | وضعیت | Run ID | 
| ----- | ----- | ----- | ----- | 
| Security | `b794667` | `PASS` | `51490052620` | 
| OpenSSF Scorecard | `b794667` | `PASS` | `51490052789` | 
| Farman Build | `7dffe31` | `PASS` | `51489130823` | 
| T14 Operational Acceptance | Release یکپارچه | `PENDING` | — | 

> **توضیح تفاوت Commit:** `b794667` صرفاً تغییر مستندات (`FAB-001 v0.2.2`) است؛ با این حال ایجنت جدید باید تأیید کند که آیا `Farman Build` به‌دلیل فیلتر مسیرها (`paths`) در `farman-build.yml` روی آن اجرا نشده است یا خیر.

### ۱۶.۳. سایر شواهد تاریخی

| فعالیت | شناسه یا شاهد | 
| ----- | ----- | 
| Ghost Package Bank | `51478926667` | 
| Upstream Sync | `51471896271` | 
| استخراج سورس MCP عملیاتی | `Native Run 721` | 
| استخراج Skills و Dependencies | `Native Run 723` | 
| بررسی سورس Controller | `Native Run 711` | 
| بررسی سرویس MCP | `Native Run 714` | 
| ثبت Snapshot رسمی | Commit `945f5e2` | 

### ۱۶.۴. دستورات بررسی و آزمون‌های سورس

```
go test ./internal/web -run TestBrandName
python3 -m unittest discover -s farman-mcp/tests -v
python3 -m unittest discover -s providers/ghost/tests -v
bash -n packaging/install.sh
bash -n providers/ghost/post-install.sh
git diff --check

```

*(دستورات فوق در زمان تدوین این سند اجرا نشده‌اند و پیش‌نیازهای Python/Go باید مطابق Workflowهای رسمی فراهم شوند.)*

## ۱۷. معیارهای پذیرش نهایی T14

> **به‌روزرسانی نهایی (2026-12-25):** وضعیت نهایی و شواهد هر ۲۴ معیار در بخش ۲۱ ثبت شده است؛ جدول زیر وضعیت تاریخی پیش از خاتمه (مرحله Release 0a4249a) را نشان می‌دهد.

`T14` تنها Gate نهایی محصول است. وضعیت‌ها استانداردسازی شده‌اند: `OPEN` (باز)، `PARTIAL` (شواهد جزئی)، `PENDING_AUDIT` (نیازمند ممیزی/آزمون پایانی).

| ID | معیار پذیرش | وضعیت | وابستگی REM | 
| ----- | ----- | ----- | ----- | 
| `T14-01` | نصب تازه محصول رسمی | `OPEN` | `REM-05`, `REM-13` | 
| `T14-02` | نمایش صحیح برند فرمان | `OPEN` | `REM-04` | 
| `T14-03` | Provisioning خودکار MCP | `OPEN` | `REM-05`, `REM-06` | 
| `T14-04` | اتصال مستقیم MCP Client | `OPEN` | `REM-06` | 
| `T14-05` | OAuth معتبر و رد توکن نامعتبر | `OPEN` | `REM-11` | 
| `T14-06` | اجرای Native Task | `OPEN` | `REM-06` | 
| `T14-07` | ثبت چهار اسکریپت بومی | `OPEN` | `REM-09` | 
| `T14-08` | عملکرد Native Scheduler | `OPEN` | `REM-09` | 
| `T14-09` | اجرای Ghost در Linux | `OPEN` | `REM-01`, `REM-09` | 
| `T14-10` | اجرای Ghost در Windows | `OPEN` | `REM-08` | 
| `T14-11` | عملکرد Router و Skills | `OPEN` | `REM-06`, `REM-09` | 
| `T14-12` | اجرای خودکار Patcher | `OPEN` | `REM-09` | 
| `T14-13` | ارتقای واقعی محصول | `OPEN` | `REM-04`, `REM-05` | 
| `T14-14` | حفظ برند پس از ارتقا | `OPEN` | `REM-04` | 
| `T14-15` | حفظ MCP پس از ارتقا | `OPEN` | `REM-05`, `REM-06` | 
| `T14-16` | حفظ Ghost پس از ارتقا | `OPEN` | `REM-08`, `REM-09` | 
| `T14-17` | حفظ کاربران، تجهیزات و داده‌ها | `OPEN` | `REM-05` | 
| `T14-18` | تعمیر هم‌نسخه | `OPEN` | `REM-05`, `REM-09` | 
| `T14-19` | بازیابی پس از Restart | `OPEN` | `REM-07` | 
| `T14-20` | Rollback سازگار | `OPEN` | `REM-05` | 
| `T14-21` | صحت Artifact و Provenance | `PARTIAL` | `REM-10`, `REM-13` | 
| `T14-22` | عدم وابستگی به AI-LAB | `OPEN` | `REM-12`, `REM-13` | 
| `T14-23` | عدم ایجاد مؤلفه موازی | `PENDING_AUDIT` | `REM-12` | 
| `T14-24` | حفظ قابلیت‌های بومی محصول | `OPEN` | `REM-04`, `REM-05` | 

## ۱۸. وضعیت کارهای باقی‌مانده

> **به‌روزرسانی نهایی (2026-12-25):** جدول زیر وضعیت تاریخی پیش از خاتمه است؛ وضعیت نهایی بسته‌های کاری در بخش ۲۱ ثبت شده است.

**خلاصه وضعیت ۱۳ بسته کاری `REM`:** ۲ رفع‌شده در CI | ۱ تعویق مصوب | ۱۰ باز یا ناقص *(این شمارش تعداد بسته‌های کاری است، نه درصد پیشرفت وزنی پروژه.)*

| شناسه | فعالیت | وضعیت | 
| ----- | ----- | ----- | 
| `REM-01` | Ghost Bank | رفع‌شده در CI | 
| `REM-02` | Gitleaks False Positive | رفع‌شده در CI | 
| `REM-03` | Dedicated Signing | تعویق طبق تصمیم مالک | 
| `REM-04` | Native Upgrade / Brand | باز | 
| `REM-05` | Installer / Rollback | اصلاح ناقص | 
| `REM-06` | MCP Compatibility | باز | 
| `REM-07` | Sequence / Recovery | اصلاح ناقص | 
| `REM-08` | Windows Transport | بسته اصلاحی ادغام نشده | 
| `REM-09` | Automatic Patcher | اصلاح سورس؛ پذیرش باز | 
| `REM-10` | Supply Chain | اصلاح ناقص | 
| `REM-11` | OAuth Compatibility | باز | 
| `REM-12` | Repository / Documentation | اصلاح ناقص | 
| `REM-13` | Integrated Release | Candidate موجود؛ نهایی نشده | 
| `T14` | Operational Acceptance | باز | 
| `T15` | Final Documentation | باز | 

### ۱۸.۱. بسته تحویلی برنامه‌نویس (`FRM-PRODUCT-DELIVERY-001`)

* **مبنای تولید:** `b79466713783d792f6504f79918682fdd1ab5801`

* **SHA256 اعلام‌شده:** `b52085e1d3d1824530a289a0817814bef2da8445660aad361f0d831bd7a0da6a`

* **ساختار اعلام‌شده:**

```
farman-delivery-001/
├── patches/
│   ├── 0001-REM-08-windows-transport-separation-and-acl.patch
│   └── 0002-REM-05-installer-rollback-and-deferred-env.patch
├── scripts/
│   └── register_transport_auto_wire.py
├── tests/
│   └── test_register_transport_auto_wire.py
├── docs/
│   ├── FAB-001-v0.2.3-AMENDMENT.md
│   └── FARMAN-T14-ACCEPTANCE-AND-DELIVERY-RUNBOOK.md
├── apply-all.sh
├── DELIVERY-MANIFEST.json
└── SHA256SUMS

```

این فهرست و Hash بر اساس گزارش تحویلی برنامه‌نویس است. محتوای کامل آرشیو و صحت Hash هنوز مستقلاً احراز نشده و نباید به‌عنوان تغییرات اعمال‌شده در مخزن یا محصول نصب‌شده معرفی شود.

## ۱۹. ساختار مدیریت پروژه و تقسیم مسئولیت‌ها

مالک پروژه تصمیم گرفته است نقش‌های **تحلیل، برنامه‌نویسی، ممیزی فنی و اجرای عملیاتی** را به‌صورت صریح تفکیک کند تا از تعارض منافع، ایجاد تغییرات بدون تأیید معماری و ادعای زودهنگام تکمیل جلوگیری شود.

| نقش | مسئولیت اصلی | محدودیت و مرز اختیار | 
| ----- | ----- | ----- | 
| **مالک پروژه (محمدمهدی خسروی)** | تعیین محدوده، تصویب معماری (`FAB-001`)، تصمیم‌گیری درباره امضا/امنیت، پذیرش نهایی `T14` | مرجع نهایی حل هر تعارض میان گزارش‌ها، ممیزی‌ها و مستندات | 
| **ایجنت تحلیل / معمار و ممیز فنی** | بررسی هم‌راستایی کد و اسناد با `FAB-001`، ممیزی بسته‌های تحویلی، ثبت ریسک و نگارش مستندات | مجاز به تغییر محدوده مصوب یا اعمال تغییر مستقیم در محیط عملیاتی بدون مجوز نیست | 
| **ایجنت برنامه‌نویس / توسعه‌دهنده** | پیاده‌سازی اصلاحات در قالب Patch/Branch، نوشتن آزمون واحد، آماده‌سازی بسته‌های تحویلی (`FRM-PRODUCT-DELIVERY-xxx`) | مجاز به اعلام `PASS` نهایی روی `T14` یا ادغام بدون شواهد آزمون نیست | 
| **ایجنت عملیات / اجرا و راستی‌آزمایی** | اجرای نصب/ارتقا/تعمیر در محیط ایزوله و عملیاتی، جمع‌آوری لاگ و شواهد `E2`/`E3`، اجرای چک‌لیست `T14` | مجاز به دستکاری دستی دیتابیس یا دور زدن `Installer`/`Patcher` برای پاس کردن تست نیست | 

### ۱۹.۱. مواردی که نیازمند توقف و تأیید صریح مالک هستند

هیچ ایجنتی نباید بدون دستور صریح مالک این اقدامات را انجام دهد:

* تغییر `TrustedKeys` یا ایجاد کلید امضای اختصاصی جدید (مرتبط با `REM-03`).

* تغییر ساختار دیتابیس (`Schema`) بالادستی `RMMZit` یا تغییر در IAM/RBAC.

* تغییر یا بازطراحی چرخه عمر `RMMZit Agent`ها.

* اجرای ارتقا یا Rollback مخرب روی سرور عملیاتی پیش از داشتن Backup سازگار از دیتابیس و تنظیمات.

* بستن هر یک از معیارهای `T14` بدون شاهد واقعی (خروجی دستور، لاگ سرویس یا Run ID).

## ۲۰. برنامه اقدام فوری برای ایجنت جدید (Immediate Handover Playbook)

برای ادامه کار از همین نقطه بدون اتلاف وقت، این ۵ گام را به‌ترتیب اجرا کنید:

1. **راستی‌آزمایی وضعیت مخزن و مطالعه اسناد پایه:** روی Commit `b79466713783d792f6504f79918682fdd1ab5801` مستقر شوید، اختلاف آن با پایه `RMMZit 0.28.0` را بررسی کنید و اسناد ردیف ۱ تا ۶ بخش ۱۲ را بخوانید.

2. **ممیزی مستقل بسته `FRM-PRODUCT-DELIVERY-001`:** ابتدا `SHA256` آرشیو را با مقدار اعلام‌شده تطبیق دهید، سپس هر دو Patch (`REM-08` و `REM-05`) و اسکریپت `register_transport_auto_wire.py` را روی یک شاخه آزمایشی بررسی و آزمون‌های واحد آن را اجرا کنید.

3. **تعیین تکلیف موانع اصلی باقی‌مانده:**

   * ادغام اصلاحات `REM-08` (Windows Transport + ACL + `active-version.txt`) و `REM-05` (Rollback امن نسبت به Migration دیتابیس).

   * تصمیم‌گیری با مالک درباره مسیر حل `REM-04` (یکی از سه گزینه بخش ۱۰.۴).

   * تکمیل بررسی سازگاری `REM-06`، `REM-07` و `REM-11` روی MCP و OAuth واقعی.

4. **ساخت Release Candidate جدید و کنترل Artifactها:** پس از ادغام اصلاحات، یک Candidate یکپارچه با الگوی `farman-0.28.0-rc-<commit12>` بسازید و `SHA256SUMS`، `COMPONENTS.json` و `SOURCE_COMMIT` آن را احراز کنید.

5. **اجرای `T14` و به‌روزرسانی نهایی مستندات (`T15`):** کل ۲۴ معیار بخش ۱۷ را در یک محیط ایزوله و سپس مطابق سیاست مالک روی محیط هدف اجرا کنید؛ پس از ثبت شواهد `E2`/`E3`، مستند `FAB-001` را به نسخه نهایی به‌روز کرده و بخش‌های تاریخی/قدیمی را از وضعیت فعلی جدا کنید.

## ۱۹. شواهد اجرای عملیاتی Release 0a4249a (2026-12-25)

برای وضعیت نصب Candidate، هشت سناریوی Native/Ghost، Run IDها، وضعیت T14/REM و موارد باز، مرجع اجرایی جدید FARMAN-ACCEPTANCE-MATRIX.md و FARMAN-SESSION-SUMMARY.md است. این اجرا نصب/Repair نسخه farman-0.28.0-rc-0a4249a58d35 را روی farman-server با موفقیت انجام داد؛ اما T14 همچنان PARTIAL است و Release نهایی اعلام نشده است. دو Native User سناریو در سطح OS اجرا شدند، ولی Schema منتشرشده ابزار MCP هنوز execution_context و target_user را نشان نمی‌دهد؛ بنابراین پذیرش API-level آن‌ها باز است. Restore واقعی، Native UI Upgrade، Logto end-to-end و سایر معیارهای باز T14 هنوز انجام نشده‌اند.


## ۲۰. ادامه مأموریت تکمیل عملیاتی (2026-12-25)

- **Current source HEAD (در زمان نگارش این بخش):** `161c72f97f3cb5410bdffe8c00e626cdb134adb2` — این وضعیت با استقرار Release `c556a02` در بخش ۲۱ به‌روزرسانی شد.
- **Component versions in source:** Farman MCP `0.3.1`، Ghost Integration `1.2.1`.

- اصلاح Windows Native User Context به API بومی `run_as=user` در MCP 0.3.1؛ اجرای قبلی با wrapper تحت SYSTEM برای Gate معتبر نیست.
- اصلاح Ghost ensure scripts برای IPv4 و حذف schema probe از SYSTEM scheduled scripts.
- ثبت شواهد F-12/F-16: صفر یافته در سطح عمومی مستندات؛ عدم وابستگی build/runtime به `audit/runtime-mcp`.
- Native UI Upgrade: بسته DEB/RPM شامل MCP archive و Hook حفظ مؤلفه‌ها است؛ آزمون UI update امضاشده تا زمان provision کلید ساده Ed25519 ممکن نیست.
- وضعیت دقیق، Run IDها و موارد باز در `FARMAN-ACCEPTANCE-MATRIX.md` و `FARMAN-SESSION-SUMMARY.md` نگهداری می‌شوند.

---

## ۲۱. خاتمه پروژه و شواهد نهایی Release c556a02 (2026-12-25)

### ۲۱.۱. هویت Release و استقرار

- **Commit مبنا (کامل):** `c556a0284f6446ff94afaab5f0d842cf90ef3a35` (شاخه `main` مخزن `khosravimm/farman-rmm`).
- **Release عملیاتی:** `farman-0.28.0-rc-c556a0284f64`؛ assetها شامل `farman-mcp-0.3.1.tar.gz` (+ `.sha256`) و `farman-ghost-1.2.1.tar.gz` (+ `.sha256`) هستند.
- **CI احرازشده:** Farman build `51743265998`، Security `51743266022`، Ghost package bank sync `51743289214` — همگی موفق.
- **استقرار:** اجرای `install.sh --farman-release farman-0.28.0-rc-c556a0284f64 --allow-unsigned-candidate --with-mcp --repair` در واحد مستقل systemd روی سرور عملیاتی (Farman Server): `Result=success`، `Exit 0`. تلاش اول با تگ قدیمی‌تر `fd1bc711` به‌اشتباه انجام شد و پس از شناسایی، Release صحیح `c556a02` مستقر گردید؛ هر دو نصب با بکاپ کامل بودند و داده‌ای از دست نرفت.
- **نسخه‌های مستقر:** سرور `0.28.0`؛ MCP `0.3.1`؛ مؤلفه Ghost `1.2.1` (upstream `0.24.8`)؛ `Source commit` ثبت‌شده در مشخصات مؤلفه برابر Commit نهایی است.
- **SHA256 مؤلفه‌های کلیدی:** `install.sh` = `3e15075ef41230ac9d49371d75b4e1ae114e120769835393ae6d521b1d4b43e5`؛ باینری سرور = `d50e5ba48fa459fd261e971d1e1ece448b9e88074b1defd5b773b0cd6ff9f424`؛ کنترل‌کننده MCP = `9db9bc9cc1b582e72ea4920151285403fec30bf5e4dcc40b599f36a6a23c0ce2`.
- **بکاپ‌ها:** پیش از هر ارتقا بکاپ کامل PostgreSQL، State DB، باینری قبلی، کانفیگ‌ها و فهرست SHA256 تهیه شد (سه بکاپ پیش از ارتقا مربوط به مراحل `161c72f`، `fd1bc711` و `c556a02`).
- **برند و سرویس‌ها:** عنوان صفحه ورود `Sign in · Farman` پس از استقرار نهایی تأیید شد؛ سرویس‌های سرور، MCP، nginx، Logto و Agent فعال‌اند.
- **Ungersigned flag:** نصب unsigned فقط با فلگ صریح `--allow-unsigned-candidate` انجام شد (سیاست REM-03: امضای ساده Ed25519 با `relsign` مورد تأیید مالک است، اما secret `FARMAN_RELEASE_KEY` هنوز provision نشده و مدیریت پیچیده کلید/HSM دنبال نمی‌شود).

### ۲۱.۲. وضعیت نهایی ۲۴ معیار T14

سطوح شاهد: `E2` اجرای واقعی محدود، `E3` اجرای تکرارشده مطابق معیار.

| ID | معیار | وضعیت نهایی | سطح شاهد | خلاصه شاهد |
| --- | --- | --- | --- | --- |
| `T14-01` | نصب تازه محصول رسمی | `PASS_E2` | E2 | نصب رسمی Release با `install.sh` روی سرور عملیاتی و کنترل SHA256؛ تکرار مستقل روی VM تمیز انجام نشد |
| `T14-02` | نمایش صحیح برند فرمان | `PASS_E3` | E3 | عنوان `Sign in · Farman` پس از هر ارتقا و `TestBrandName` در CI |
| `T14-03` | Provisioning خودکار MCP | `PASS_E2` | E2 | نصب خودکار بسته MCP 0.3.1 با `--with-mcp`؛ سرویس active؛ `farman_controller_status` نسخه 0.3.1 |
| `T14-04` | اتصال مستقیم MCP Client | `PASS_E3` | E3 | `initialize` 200 با `Farman 1.30.0`؛ `tools/list` ۱۰۴ ابزار؛ بدون توکن/نامعتبر → 401؛ فراخوانی‌های واقعی |
| `T14-05` | OAuth معتبر و رد توکن نامعتبر | `PASS_E2` | E2 | توکن واقعی `client_credentials` با claims iss/aud/scope=farman:admin/exp(+3600s)؛ بدون scope/نامعتبر → 401؛ انتظار انقضای واقعی انجام نشد |
| `T14-06` | اجرای Native Task | `PASS_E3` | E3 | Task/Runهای تکراری از مسیر API و MCP؛ پس از ارتقا Job `4495a662-484b-4456-865b-37d4ca81f50b` / Task `1633` / Run `1568` Exit 0، session=2، admin=False؛ آزمون‌های منفی 400 |
| `T14-07` | ثبت چهار اسکریپت بومی | `PASS_E2` | E2 | ۴ اسکریپت Native و ۷۶ زمان‌بندی در پایگاه حفظ شد |
| `T14-08` | عملکرد Native Scheduler | `PASS_E2` | E2 | Ensure Linux/Windows در 06:45 UTC Exit 0؛ OS Tag Sync پس از ارتقا: Job `#124` / Run `1569` Exit 0 (Audit `3982`/`3983`)؛ Ensure پس از ارتقا در 07:45 UTC: Jobهای `#125`/`#126` و Runs `1570`–`1581` همگی Exit 0 |
| `T14-09` | اجرای Ghost در Linux | `PASS_E2` | E2 | فراخوانی واقعی Ghost MCP روی Linux (System/User)؛ مؤلفه 1.2.1 و upstream 0.24.8 |
| `T14-10` | اجرای Ghost در Windows | `PASS_E2` | E2 | `ghost_window`/`ghost_shell` واقعی روی Windows Test Workstation؛ active-version 0.24.8؛ transport و ACL |
| `T14-11` | عملکرد Router و Skills | `PASS_E2` | E2 | به‌روزرسانی Router/Skills در نصب (Windows=54، Linux=39)؛ ابزارهای Skills فعال و استفاده‌شده |
| `T14-12` | اجرای خودکار Patcher | `PASS_E2` | E2 | Patcher پس از نصب اجرا و تکمیل شد؛ Marker نسخه فعال |
| `T14-13` | ارتقای واقعی محصول | `PASS_E2` | E2 | ارتقاهای واقعی متوالی با بکاپ و `Result=success` تا `c556a02` |
| `T14-14` | حفظ برند پس از ارتقا | `PASS_E3` | E3 | عنوان `Sign in · Farman` پس از هر ارتقا |
| `T14-15` | حفظ MCP پس از ارتقا | `PASS_E2` | E2 | MCP 0.3.1 فعال؛ State DB و صف حفظ شد؛ ابزارها و `farman_submit_script` پس از ارتقا موفق |
| `T14-16` | حفظ Ghost پس از ارتقا | `PASS_E2` | E2 | مؤلفه 1.2.1 و Patcher کامل؛ Marker فعال؛ چرخه زمان‌بندی پس از ارتقا (Ensure Runs `1570`–`1581`) همگی Exit 0 |
| `T14-17` | حفظ کاربران، تجهیزات و داده‌ها | `PASS_E2` | E2 | Snapshot پیش/پس: ۱۲ دستگاه (۱۲/۱۲ Online)، ۱ کاربر، ۴ اسکریپت، ۷۶ زمان‌بندی، ۸ تنظیم؛ هش فهرست دستگاه‌ها یکسان؛ `security` و `server_updates` حفظ شد |
| `T14-18` | تعمیر هم‌نسخه | `PASS_E2` | E2 | اجرای `--repair` در واحد مستقل: Result=success، Exit 0 |
| `T14-19` | بازیابی پس از Restart | `PASS_E3` | E3 | آزمون زنده با دو Job وابسته و `systemctl restart farman-mcp`؛ هر دو done شدند (Task `1631`/`1632`، Run `1566`/`1567`، Exit 0) |
| `T14-20` | Rollback سازگار | `PASS_E2` | E2 | Restore واقعی بکاپ در PostgreSQL موقت با شمارش منطبق (devices 12، users 1، scripts 4، schedules 76، runs 1544، audit 3926، settings 7)؛ سپس حذف DB موقت؛ Rollback مخرب روی production اجرا نشد |
| `T14-21` | صحت Artifact و Provenance | `PASS_E2` | E2 | assetهای نسخه‌دار با `.sha256`؛ `Source commit` منطبق؛ SHA256 مؤلفه‌های نصب‌شده؛ CI موفق |
| `T14-22` | عدم وابستگی به AI-LAB | `PASS_E2` | E2 | دانلود از GitHub Release و شاخه عمومی بانک بسته؛ فایل‌های جاری زمان اجرا بدون ارجاع داخلی؛ سرویس از پیش موجود میزبان غیرمرتبط با Farman |
| `T14-23` | عدم ایجاد مؤلفه موازی | `PASS_E2` | E2 | فقط مؤلفه‌های رسمی (سرور، MCP، nginx، Logto، Agent)؛ Controller/DB/Listener جدید ساخته نشد؛ عناصر موقت آزمون پاک‌سازی شد |
| `T14-24` | حفظ قابلیت‌های بومی محصول | `PASS_E2` | E2 | هشت سناریوی Windows/Linux × Native/Ghost × System/User به‌همراه Scheduler، Script Library، Ghost MCP، Router/Skills و Patcher |

**محدودیت‌های ثبت‌شده (صداقت شواهد):**

1. `T14-01`: تکرار مستقل نصب روی VM تمیز انجام نشد؛ نصب رسمی از Release روی سرور عملیاتی با بکاپ کامل و کنترل یکپارچگی انجام شد.
2. `T14-05`: انتظار زمانی برای انقضای واقعی ۳۶۰۰ثانیه انجام نشد؛ اعمال `exp` در verifier بررسی شد.
3. `T14-20`: Rollback کامل و مخرب روی سرویس عملیاتی اجرا نشد؛ Restore واقعی در DB موقت موفق بود.
4. `REM-04`: آزمون Native UI Upgrade امضاشده انجام نشد؛ بسته امضاشده بالادستی برند embedded را بازنویسی می‌کند. تصمیم/وضعیت مالک: ریسک ثبت‌شده و به‌روزرسانی خودکار خاموش (`server_updates={"auto": false, "hour": 5}`)؛ مسیر ارتقای پذیرفته‌شده نصب Releaseهای Farman با بکاپ است.
5. `REM-03`: امضای ساده Ed25519 با `relsign` مورد تأیید مالک است؛ secret انتشار هنوز provision نشده و نصب unsigned فقط با انتخاب صریح انجام می‌شود.

### ۲۱.۳. وضعیت نهایی بسته‌های کاری REM

| شناسه | وضعیت نهایی | خلاصه |
| --- | --- | --- |
| `REM-01` | `CI_PASS_BASELINE` | مبتنی بر شواهد CI تاریخی |
| `REM-02` | `CI_PASS_BASELINE` | مبتنی بر شواهد CI تاریخی |
| `REM-03` | `OWNER_APPROVED_SIMPLE_ED25519_PENDING_SECRET` | تصمیم مالک؛ secret هنوز provision نشده |
| `REM-04` | `DEFERRED_BY_OWNER` | ریسک ثبت‌شده Native Upgrade/Brand؛ auto-update خاموش |
| `REM-05` | `PASS_E2` | Installer/Repair/Restore واقعی؛ Rollback مخرب production انجام نشد |
| `REM-06` | `PASS_E2` | MCP 0.3.1 و Native User واقعی از مسیر MCP (Task 1633/Run 1568) |
| `REM-07` | `PASS_E2` | Restart Recovery با دو Job وابسته (Runs 1566/1567) |
| `REM-08` | `PASS_E2` | Windows Transport/Ghost 1.2.1 و ACLها |
| `REM-09` | `PASS_E2` | Patcher، اسکریپت‌های Native و Scheduler پس از ارتقا |
| `REM-10` | `PASS_E2` | Release c556a02، SHA256 و Provenance |
| `REM-11` | `PASS_E2` | OAuth واقعی Logto؛ کلاینت موقت حذف شد؛ محدودیت انتظار انقضا |
| `REM-12` | `PASS_E2` | F-12 صفر یافته؛ F-16 بدون وابستگی |
| `REM-13` | `PASS_E2` | Release یکپارچه c556a02 منتشر و مستقر شد |
| `T14` | `PASS_E2` | ماتریس ۲۴ معیاره با محدودیت‌های ثبت‌شده |
| `T15` | `PASS` | مستندات نهایی و ممیزی پایپ‌لاین بازتولید شد |

### ۲۱.۴. جمع‌بندی خاتمه

- مأموریت «FARMAN — FINAL DELIVERY & PROJECT CLOSURE» بر مبنای شواهد واقعی و با ثبت شفاف محدودیت‌ها خاتمه می‌یابد.
- سند مرجع شواهد تفصیلی: `docs/handover-pipeline/FARMAN-ACCEPTANCE-MATRIX.md`؛ خلاصه نشست: `docs/handover-pipeline/FARMAN-SESSION-SUMMARY.md`؛ گزارش ممیزی پایپ‌لاین: `docs/handover-pipeline/FARMAN-PIPELINE-AUDIT.md`.
- قابلیت‌های پذیرفته‌شده (MCP/Logto/OAuth، Ghost مستقل، هسته RMMZit، اسکریپت‌ها و Hookها) دست‌نخورده و حفظ شده‌اند؛ هیچ قابلیت جدید یا معماری موازی افزوده نشد.

## ۲۲. ارتقای RMMZit v0.29.1 و استقرار Release 38ceb70 (2026-12-25)

### ۲۲.۱. مبنا، ادغام و انتشار
- **Upstream:** RMMZit `v0.29.1` (`b503e377e7d750cfee6ef1700b330565afb143f6`، برابر با `main` بالادستی) در Commit `19fa45a49d4fa0a30fbf037f195afee7f5596f1c` بدون conflict ادغام شد؛ Hookهای Farman در `packaging/linux/server-postinstall.sh` (MCP و Ghost) در کنار سخت‌سازی `as_console` بالادستی حفظ شدند.
- **Build pin:** `.github/workflows/farman-build.yml` به `tag="v0.29.1"` و `expected_commit="b503e377e7d750cfee6ef1700b330565afb143f6"` به‌روزرسانی و در Commit `38ceb70a2f6ac156f7d40d1b37ddf231cf55da85` push شد؛ `docs/INSTALL-UPGRADE.md` نیز هم‌زمان به‌روزرسانی شد.
- **کنترل محلی:** `go test ./internal/web -run '^TestBrandName$'`، `go build ./...`، تست‌های MCP (۱۴ تست، ۱ skip)، Ghost (۵ تست، ۱ skip)، پایپ‌لاین (۴ تست) و `bash -n` اسکریپت‌های `install.sh`، `server-postinstall.sh` و `providers/ghost/post-install.sh` همگی موفق.
- **CI و Release:** Farman build `51753616606` (build و publish هر دو success)، Security `51753616588` success، OpenSSF Scorecard `51753616537` success. Release `farman-0.29.1-rc-38ceb70a2f6a` (prerelease، unsigned candidate) با دارایی‌های کامل منتشر شد؛ `install.sh` SHA256 `3e15075ef41230ac9d49371d75b4e1ae114e120769835393ae6d521b1d4b43e5`.
- **عدم استفاده از Install در Native UI:** بسته امضاشده بالادستی برند embedded را بازنویسی می‌کند (REM-04)؛ auto-update سرور همچنان خاموش است.

### ۲۲.۲. بکاپ و استقرار عملیاتی
- **بکاپ پیش از ارتقا:** `/var/backups/farman/pre-upgrade-38ceb70-20261225T082431Z` شامل dump استاندارد PostgreSQL (لیست با root تأیید شد)، `state.db` با `integrity_check=ok`، باینری قبلی، کانفیگ‌ها، آرشیو مؤلفه‌ها، شمارش‌های مبنا و MD5 فهرست دستگاه‌ها.
- **نصب:** `install.sh --farman-release farman-0.29.1-rc-38ceb70a2f6a --allow-unsigned-candidate --with-mcp --repair` در واحد مستقل systemd با `Result=success`، `ExecMainStatus=0` و `UPGRADE_SCRIPT_EXIT=0`؛ لاگ شامل نصب MCP (`Farman MCP 0.3.1 installed and active`)، اجرای Patcher، به‌روزرسانی Ghost (`Farman Ghost post-install completed (ghost=0.24.8, rmmzit=0.29.1)`) و خلاصه نصب.
- **مؤلفه‌های مستقر:** Server `0.29.1` (`/usr/bin/rmmzit-server -version` = `rmmzit-server 0.29.1`)، MCP `0.3.1` (`CONTROLLER_VERSION`)، Ghost component `1.2.1` (upstream `0.24.8`).
- **سرویس‌ها:** `rmmzit-server`, `farman-mcp`, `nginx`, `farman-logto`, `rmmzit-agent` همگی active؛ لاگ سرور شروع `version=0.29.1` و بدون خطای ERROR/WARN پس از ارتقا.

### ۲۲.۳. تأیید پس از ارتقا
- **داده‌ها:** برابری با مبنا — ۱۲ دستگاه، ۱ کاربر، ۴ اسکریپت، ۷۶ زمان‌بندی، ۸ تنظیم؛ MD5 فهرست دستگاه‌ها `ff149cab6e63d2d5ecbb2a279009f9cc` مطابق مبنا؛ هر ۱۲ دستگاه در ۱۰ دقیقه اخیر Online.
- **تنظیمات:** `security` شامل `scripts_as_user: true` حفظ شد؛ `server_updates={"auto": false, "hour": 5}` بدون تغییر.
- **برند و پورت‌ها:** عنوان `Sign in · Farman`؛ console روی 8443، MCP روی 127.0.0.1:8765، Logto روی 3001/3002، nginx روی 9443.
- **MCP:** سرویس active، `state.db` با `integrity_check=ok`، endpoint روی loopback پاسخ 401 (OAuth فعال)؛ صف `sequence_jobs` سالم (آخرین رکورد `done`).
- **اجرای اسکریپت پس از ارتقا:** از مسیر API، Task `1647` / Run `1582` روی یک دستگاه با Exit 0 (خروجی مورد انتظار) و رکورد Audit `4001`.
- **زمان‌بند پس از ارتقا:** هر دو زمان‌بندی Ensure (گروه‌های برچسب ۱ و ۲، دقیقهٔ 735 محلی) در 08:45 UTC اجرا شدند؛ Runs `1585`–`1596` روی ۱۲ دستگاه همگی Exit 0 و Audit `4009`–`4020`؛ بدون خطای ERROR/WARN در لاگ سرور.

### ۲۲.۴. وضعیت ریسک‌ها و محدودیت‌ها
- **REM-04** بدون تغییر (`DEFERRED_BY_OWNER`؛ auto-update خاموش، نصب فقط با Release برنددار Farman و بکاپ).
- **REM-03** بدون تغییر (`OWNER_APPROVED_SIMPLE_ED25519_PENDING_SECRET`)؛ Release فعلی unsigned candidate است و نصب با انتخاب صریح انجام شد.
- معماری جدید، Controller/DB/Listener جدید یا قابلیت جدیدی اضافه نشد؛ قابلیت‌های پذیرفته‌شده حفظ شدند.
