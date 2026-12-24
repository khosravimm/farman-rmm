# Farman Architecture Baseline — FAB-001
نسخه سند: 0.2.2 | تاریخ: 2026-12-24
وضعیت: قراردادهای یکپارچه‌سازی در مأموریت `FRM-PRODUCT-COMPLETION-001` به‌روزرسانی و پیاده‌سازی شدند؛ پذیرش عملیاتی T14 هنوز باز است.
مالک: مالک پروژه فرمان | مسئول نگهداری: تحلیلگر/طراح
مخزن یگانه: khosravimm/farman-rmm، شاخه main
مبنای مطالعه: [23f796f7624d6a5a2ac04a9c974caf9f3bb9b6e5](https://github.com/khosravimm/farman-rmm/tree/23f796f7624d6a5a2ac04a9c974caf9f3bb9b6e5)

## 1. هدف و حاکمیت
این سند اسکلت بیرونی و قرارداد معماری محصول موجود است، نه یک مؤلفه اجرایی جدید. تمام اصلاحات باید به مسئولیت مؤلفه، رابط موجود، نقص مشخص و معیار پذیرش این سند قابل ردیابی باشند. دستور صریح مالک بر سند مقدم است. سند مأموریت [FRM-GHOST-AUTO-001](FRM-GHOST-AUTO-001.md) مرجع اجرا و شواهد است؛ [FARMAN.md](../FARMAN.md) مرجع پذیرش ریبرندینگ است. هیچ‌یک بازنویسی یا حذف نمی‌شوند.
- FAB-R01: خروجی نهایی محصول ریبرندشده فرمان مجهز به Patcher خودکار است.
- FAB-R02: ریبرندینگ پذیرفته‌شده، نام داخلی rmmzit-server، سرویس‌ها، پروتکل، عامل‌ها، DB schema و هویت امضای upstream حفظ شوند.
- FAB-R03: Ghost محصول مستقل باقی بماند؛ یک اتصال MCP موجود، بدون کنترل‌کننده، صف، DB، scheduler، listener یا fork جدید.
- FAB-R04: نصب/ارتقا باید هر دو قابلیت برند و Ghost را حفظ کند؛ نه جایگزینی خاموش با upstream و نه توقف ارتقای لازم برای حفظ برند.
- FAB-R05: از اسکریپت‌های موجود استفاده شود؛ تغییر IAM/RBAC/OAuth، محدودیت اختیاری و پروژه یا آزمون جانبی خارج از مأموریت است. فقط پذیرش نهایی T14؛ T12 حذف‌شده باقی بماند.
- FAB-R06: تحلیلگر قرارداد و شکاف را تعیین می‌کند، برنامه‌نویس فقط تغییر محوله را اجرا می‌کند، ممیز مستقل شواهد نهایی را بررسی می‌کند.

## 2. نمای ساختاری
```mermaid
flowchart TD
 U[RMMZit upstream] --> S[Existing upstream sync]
 S --> B[Accepted branded build]
 B --> A[Branded server artifact]
 U --> P[Signed upstream DEB/RPM]
 G[Ghost upstream] --> C[Existing Ghost component builder]
 G --> D[Ghost release discovery]
 D --> K[GitHub ghost-package-bank]
 A --> I[Farman installation integration - gap]
 P --> I
 C --> I
 I --> R[Branded rmmzit-server]
 I --> H[Existing Ghost Patcher]
 H --> M[Existing Farman MCP Router and Skills]
 H --> N[Native scripts and schedules]
 N --> K
 N --> E[Windows/Linux Ghost managers]
 M --> J[Native jobs]
 J --> E
 E --> N
```
فلش‌های ورودی I قرارداد هدف هستند، نه ادعای پیاده‌سازی فعلی. مسیر ارتقای UI جداگانه از Root Helper عبور می‌کند.

## 3. فهرست مؤلفه‌ها و قراردادها
| ID | فایل/مؤلفه | ورودی → خروجی / مسئولیت | وضعیت |
|---|---|---|---|
| B01 | .github/workflows/farman-upstream-sync.yml | merge-upstream main؛ dispatch Build در صورت تغییر | حفظ |
| B02 | .github/workflows/farman-build.yml | source + release identity → dist/rmmzit-server, VERSION, SOURCE_COMMIT, SHA256SUMS, license؛ prerelease commit-specific | ریبرندینگ پذیرفته؛ انتشار یکپارچه هنوز نیست |
| B03 | internal/web/brand_internal_test.go | templateFS/docsFS و Far<b>man</b> | حفظ |
| P01 | tools/release/build.sh | ساخت upstream server/agents، nfpm و manifest امضاشده در صورت وجود کلید | مرجع upstream، نه جایگزین B02 |
| P02 | tools/release/publish.sh | انتشار به Max-Zit/rmmzit؛ نیازمند manifest.sig | برای انتشار فرمان اجرا نشود |
| P03 | tools/release/deploy-lab.sh | مسیرها و میزبان آزمایشگاه upstream، scp و restart | مسیر استقرار فرمان نیست |
| P04 | packaging/linux/nfpm-server.yaml | bin/pkg/rmmzit-server و downloads → DEB/RPM، service، env و postinstall | قرارداد بسته بومی حفظ |
| P05 | packaging/linux/server-postinstall.sh | migration نام قدیمی، user/dirs، downloads، permissions، systemd try-restart | حفظ رفتار بومی |
| P06 | packaging/install.sh | root، signed upstream manifest، SHA، apt/dnf، DB، service، سپس Ghost hook مشروط | شکاف G01/G02 |
| U01 | packaging/linux/rmmzit-helper.path + .service | request.json → root helper با همان binary | حفظ |
| U02 | internal/helper/helper.go | request/result/server.json؛ action update و سایر اعمال بومی | حفظ |
| U03 | internal/helper/update.go | signed package، backup DB/binary، install/restart، health/version، rollback | شکاف G03 |
| U04 | internal/update/update.go | TrustedKeys، Ed25519، manifest، source، SHA و نسخه | حفظ |
| G01 | providers/ghost/build-component.sh | Ghost 0.24.8 archives + runtime + lifecycle + schemas → tar.gz و SHA | استفاده مجدد |
| G02 | providers/ghost/post-install.sh | DB/env + bundle + existing MCP → tag sync، registration، updater، persistent bundle، hook | شکاف G04 |
| G03 | providers/ghost/install-component.sh | existing controller hook + venv + manifest → Router/Skills، backup/restart/rollback | نیازمند MCP موجود |
| G04 | providers/ghost/update-router-skills.py | version + schema files یا MCP binaries → staged runtime، shared installer، active-version | استفاده مجدد |
| G05 | providers/ghost/register-native.py | DB، server device، OS tags، bank URL، scripts → native SQL transaction | چهار اسکریپت موجود |
| G06 | providers/ghost/lifecycle/sync-os-tags.py | devices → OS-Linux/OS-Windows | native DB |
| G07 | providers/ghost/lifecycle/discover-release.py | latest stable Ghost + digests → local bank، Git bank، schema history → updater | شکاف G05 |
| G08 | providers/ghost/lifecycle/ensure-linux.sh | manifest + bank → verified binaries، lock، rollback | x86_64 |
| G09 | providers/ghost/lifecycle/ensure-windows.ps1 | manifest + bank → verified binaries، lock، rollback | AMD64 |
| G10 | providers/ghost/ghost_provider.py | injected client → native tools/list و tools/call | بدون مدیریت credential |
| G11 | providers/ghost/runtime/ghost_route.py | schemas + existing enqueue/status/result + registry → OS-specific native job | شکاف G06 |
| G12 | providers/ghost/runtime/windows/register-transport.ps1 | Root + InteractiveUser → existing interactive task | شکاف G06 |
| G13 | providers/ghost/runtime/windows/transport/invoke.ps1 | request.json → stdio MCP → call.json/error.txt | one-shot |
| G14 | skills/ghost-native/{SKILL.md,tools.json,linux-tools.json} | native schema و راهنمای ابزار | قرارداد Router؛ نه engine |

## 4. قرارداد مسیرها و هویت
| دارایی | مسیر/هویت |
|---|---|
| Server | /usr/bin/rmmzit-server؛ rmmzit-server.service؛ user/group rmmzit |
| Server config | SERVER_ENV_FILE |
| DB/data | PostgreSQL موجود؛ /var/lib/rmmzit |
| Helper | /var/lib/rmmzit/helper/{request,result,server}.json؛ /var/cache/rmmzit |
| MCP | /opt/farman-mcp/farman-controller.py؛ venv؛ farman-mcp.service؛ skills/manifest.json |
| Ghost integration | /opt/farman-mcp/ghost-component |
| Ghost version marker | /opt/farman-mcp/skills/ghost-native/.active-version |
| Ghost local bank | /var/lib/rmmzit/ghost-packages |
| Canonical distribution bank | https://raw.githubusercontent.com/khosravimm/farman-rmm/ghost-package-bank |
| Linux Ghost | /opt/farman/ghost/{version}/{ghost,ghost-mcp,ghost-http} |
| Windows Ghost | INTERNAL_LAB_ARCHIVE\Releases\Ghost\{version}\bin ؛ transport sibling |
| Windows task | Farman-Ghost-MCP-Invoke |
| Config contracts | RMMZIT_DB, FARMAN_ROOT, FARMAN_SERVICE, GHOST_PACKAGE_BASE_URL, GHOST_PACKAGE_BANK_GIT_DIR, FARMAN_SERVER_DEVICE_ID, GHOST_INTEGRATION_BUNDLE |
مقادیر بالا مسیرهای فعلی یا پیش‌فرض کد هستند، نه الزام به ثابت‌کردن محیط یا انتشار اطلاعات محرمانه.

## 5. جریان‌های اجرایی واقعی
### 5.1 Build پذیرفته‌شده
Sync → checkout کامل → بررسی ancestor و برابری upstream main با release → setup-go → TestBrandName → build/test موجود → باینری Linux amd64 با -X main.version → SHA/source/version → prerelease farman-{version}-rc-{commit12}. نام باینری داخلی حفظ می‌شود. خروجی فعلی signed DEB/RPM یا بسته کامل MCP نیست. upstream build جداگانه nfpm و امضای release دارد؛ نباید خروجی Farman را به‌عنوان upstream-signed معرفی کرد.
### 5.2 نصب CLI
install.sh ابتدا upstream signed manifest و package را بررسی می‌کند. در نصب موجود، mismatch در dpkg/rpm می‌تواند باعث SKIP_PKG شود (اثبات برند نیست). DB فقط در FRESH پیکربندی می‌شود. پس از restart و login health، hook فقط در صورت وجود controller و skills manifest اجرا می‌شود. Patcher موجود بر pinned candidate.3 اولویت دارد. در fresh بدون MCP، hook skip می‌شود.
### 5.3 ارتقای UI
Console → request.json → systemd path → root helper → UPDATE_SOURCE یا channel → verify با TrustedKeys → backup DB و binary → apt/dnf → restart → server.json version و HTTP login → result.json. در شکست، binary و DB بازیابی می‌شوند. install.sh در این مسیر فراخوانی نمی‌شود. نسخه با -version خوانده می‌شود. تغییر UPDATE_SOURCE به prerelease فعلی کافی نیست: manifest و امضای معتبر و package format لازم‌اند.
### 5.4 Ghost Patcher
source env → tag sync → register --check → shared router updater (مگر guard) → persist bundle → register-native → systemd drop-in. install-component.sh به controller hook از قبل موجود وابسته است؛ آن را ایجاد نمی‌کند. rollback آن محدود به فایل‌های integration و restart MCP است؛ rollback کامل DB و server نیست.
### 5.5 چرخه Ghost
OS Tag Sync ساعتی؛ Update Check هر شش ساعت؛ Ensure Linux/Windows ساعتی با offset پیش‌فرض 15 دقیقه. چهار اسکریپت در scripts و script_schedules ثبت می‌شوند؛ scheduler جدید وجود ندارد. Managerها manifest بانک را دریافت و SHA را بررسی می‌کنند؛ schema واقعی با GHOST_SCHEMA ثبت می‌شود. discover-release پس از دریافت schema هر دو OS برای نسخه هدف، shared updater را فراخوانی می‌کند. انتشار Git bank مشروط به checkout و auth موجود است.
### 5.6 Router و Transport
Router ابزارهای Windows و Linux را با schema موجود و device_id اختیاری ارائه می‌کند؛ device_id را قبل از forwarding حذف و registry/OS/online را بررسی می‌کند. Linux از native Bash job و stdio process؛ Windows از native PowerShell job، فایل request و task تعاملی استفاده می‌کند. پیش‌فرض‌ها Windows test device و 4، prefix لینوکس lab_gitlab_ هستند. Job state، exit_code، timeout و truncation بررسی می‌شوند. Session persistence و concurrency عمومی اثبات نشده‌اند.

## 6. شکاف‌های قطعی و حدود اصلاح
| ID | شاهد کد | اثر | قرارداد اصلاح (نه طرح اجرایی تصویب‌نشده) |
|---|---|---|---|
| GAP-01 | P06 فقط upstream package؛ B02 باینری جداگانه | fresh unbranded؛ skip مانع upgrade | مصرف artifact برندِ همان نسخه با provenance و حفظ نصب بومی؛ عدم تغییر ریبرندینگ |
| GAP-02 | P06 و G03 به controller/venv/manifest موجود وابسته‌اند | fresh install کامل Farman اثبات نشده | بازیابی مسیر نصب رسمی موجود MCP؛ بدون controller جدید |
| GAP-03 | U03 مستقل از install.sh؛ U04 فقط signed upstream-compatible manifest | UI upgrade ممکن است برند را بازنویسی کند | حفظ trust/rollback بومی؛ تصمیم اتصال پس از شناخت مسیر موجود؛ عدم جعل امضا یا تغییر کلید |
| GAP-04 | G02 drop-in عادی در سرویس user=rmmzit با ProtectSystem=strict؛ guard داخلی نسخه برابر را skip می‌کند؛ hook بیرونی می‌تواند کل registration را skip کند؛ --version در برابر -version بومی | Patcher خودکار قابل اتکا نیست | اجرای مجاز در چرخه موجود، حفظ isolation، strict-newer guard فقط برای downgrade؛ ثبت نتیجه واقعی |
| GAP-05 | G07 انتشار مشروط؛ checkout/auth عملیاتی مستقل تأیید نشده؛ diff error با change یکسان گرفته می‌شود | نسخه جدید ممکن است به بانک نرسد | فعال‌سازی مسیر موجود و ثبت موفقیت واقعی push؛ بدون سرویس جدید |
| GAP-06 | G08/G09 فقط سه binary؛ G12 نیازمند user و transport files؛ G11 Windows path ثابت نسخه‌ای و فایل مشترک request/call | نصب Ghost binary لزوماً transport آماده نیست | تکمیل اتصال transport موجود و نسخه/target صحیح؛ بدون تغییر Ghost core |
| GAP-07 | G02 از bundle نصب‌شده قبلی استفاده می‌کند؛ B02 و G01 خروجی جدا دارند | اصلاح source لزوماً به نصب نمی‌رسد | انتخاب صریح نسخه سازگار Patcher و branded artifact؛ استفاده از release موجود |
هیچ شکاف فوق مجوز تغییر مستقل core یا بازگشایی ریبرندینگ نیست. راهکار جزئی هنوز انتخاب نشده است.

## 7. شواهد و سطح اطمینان
- پذیرش ریبرندینگ طبق FARMAN.md: source a6c69834b48a10a7be21fa2b708d459f21aef3f4، CI 51198840122، security 51198840115، Scorecard 51198840151؛ release farman-0.27.0-rc-a6c69834b48a.
- شواهد عملیاتی ثبت‌شده: candidate.3، runs 502–503 build/publish، 509 Patcher، 550–551 حفظ SHA برند و 4 scripts/76 schedules. Task 584 به علت restart نتیجه نهایی نداشت؛ postconditions مستقل ثبت شده‌اند.
- بانک: ef6aabb680ac8dda41fc34845b608ffaa8bef9fb؛ گزارش NC01 runs 666–668 و 672–674 در سند مأموریت؛ در این مطالعه بازاجرا یا مستقلاً بازخوانی نشده‌اند.
- Commit 868556d6282b0f2708499efa05dbdc1030e441a0: دو فایل Ghost؛ Build run 51445776274 failure. ادعای تغییر workflow در آن commit رد شده است.
- این سند حاصل مطالعه source و سوابق است (E0 برای تحلیل کد، شواهد E2 محدود تاریخی). هیچ آزمون یا deployment جدید انجام نشده است.

## 8. پذیرش و کنترل تغییر
T14 تنها Gate عملیاتی موجود: نصب/ارتقای نسخه برند با SHA و source مشخص، اجرای خودکار Patcher همان release، MCP و native scripts/schedules عملیاتی، Ghost Windows/Linux و مسیرهای پشتیبانی‌شده، حفظ برند و rollback. T15 ثبت شواهد. آزمون‌های پذیرفته‌شده ریبرندینگ تکرار مستقل نمی‌شوند؛ CI موجود حفظ می‌شود.
هر اصلاح باید FAB-R و GAP مربوط، فایل‌های تغییر، وابستگی، اثر بر سازگاری و شاهد نتیجه را مشخص کند. تغییر معماری یا دامنه فقط با تصمیم مالک. وضعیت مطالعه یا فرض به‌عنوان واقعیت عملیاتی ثبت نشود.

## 9. حدود شناخت و ادامه مطالعه
مطالعه مستقیم: دو workflow برند، FARMAN.md، installer، تعریف nfpm و postinstall، سه unit/path مرتبط، helper.go/update.go، update.go، release build/publish/deploy، brand test، همه اسکریپت‌های اصلی Ghost و Router/Provider/Windows transport و اسناد مأموریت.
باز: مسیر نصب اولیه MCP و منشأ artifact آن در canonical main (فایل controller در tree مشاهده نشد؛ نبود فایل در این شاخه به معنی نبود محصول نیست)، کد دقیق adapter/authorization موجود و قرارداد actual inventory، مسیرهای appliance/docker و native web update entrypoint در حد ارتباط با مأموریت، تطبیق نسخه واقعی deploy با source. تا روشن شدن این موارد، طراحی تفصیلی GAP-02/GAP-03 قطعی نیست.
## 9.1 تکمیل شواهد عملیاتی — 2026-12-24
مبنای بررسی جاری: cd02b21ea6e51fe29a545014ac4940672b691a68. شاخه main در آغاز بررسی دقیقاً همین HEAD بود.
- FAB-R01/R02، GAP-01/GAP-03: Native Job 615 / Task 741 / Run 706، registered server device، exit 0، 534 ms، بدون timeout/truncation: SHA256 باینری عملیاتی d92a6dd115346987eb5dbe4a9f669eef824af99426c714a90c5efae4b6dcc8ac با Artifact برند قبلی برابر است. این شاهد حفظ برند فعلی است، نه پذیرش نصب تازه یا ارتقا.
- FAB-R03، GAP-02/GAP-06: همان Run وجود controller، rmmzit_adapter.py، farman_token_verifier.py، farman_sequence.py، farman_task_reconcile.py، farman_recovery_migration.py، mission_state.py، ghost_provider.py، ghost_route.py و skills/manifest.json را احراز کرد. Controller SHA256 b7a6594d8fc2d807b0f64d0f248030009098e4b6314eb3d0c41e77bb9e312dda. تحلیل AST: import RMMZit از rmmzit_adapter، FastMCP، FarmanTokenVerifier، farman_sequence و install از ghost_route. وجود فایل به معنی ضرورت یا استفاده فعال تمام مؤلفه‌ها نیست.
- سرویس farman-mcp.service فعال، unit در /etc/systemd/system/farman-mcp.service، کاربر farman-mcp؛ drop-in موجود. Registry زنده ۱۲ دستگاه آنلاین؛ registered server device سرور، 4 GitLab، 1 Win11، 2 Windows Test Workstation. Skills زنده: farman-native 0.2.1، knowledge-maintenance 1.0.1، ssh-connect 1.0.1، github-access 1.0.0، ghost-native 1.1.0.
- قرارداد مشاهده‌شده Job: submit_script با device_id/shell/script/timeout/idempotency_key، UUID کنترل‌کننده و seq، state queued سپس done، native_id=741 و run_id=706؛ run_result شامل exit_code، duration_ms، timed_out، truncated، output. این قرارداد مشاهده‌شده است؛ کد داخلی Adapter هنوز کامل مطالعه نشده.
- بررسی فهرست Release رسمی: ۲۷ release بازگشت داده شد؛ assetهای برند شامل binary و metadata، Ghost component شامل tar.gz و checksum، و بانک Ghost شامل archive و release.json است. بسته مستقل نصب MCP در این فهرست مشاهده نشد؛ منشأ نصب اولیه هنوز باز است.
- مطالعه مستقیم packaging/appliance/install.sh: نصب DEB از /root/rmmzit-install، marker appliance و firstboot service؛ در خود این فایل MCP یا Patcher فراخوانی نمی‌شود. tools/release/promote.sh صریحاً Max-Zit/rmmzit را هدف می‌گیرد و مسیر انتشار فرمان نیست.
- GAP-05 و GAP-06: سند ghost-integration.md رفع NC-01 و موفقیت runs 666–668 و 672–674 را گزارش می‌کند؛ این نوبت مستقلاً بازخوانی نشده‌اند. NC-02 انتشار Git bank مشروط به checkout/auth است؛ GAP-05 باز. NC-03 drop-in در source گزارش شده ولی deployment نسخه اصلاح‌شده و ارتقای واقعی احراز نشده؛ GAP-03/04/07 باز. رفع NC-01 را نباید دوباره به عنوان نقص قطعی شبکه تعریف کرد.
- گام بعد: بازیابی installer و provenance MCP از سوابق نصب و بانک دانش، مطالعه کامل controller/adapter و قرارداد venv بدون افشای credential، سپس تکمیل قراردادهای FAB و طراحی اصلاحات. هیچ تغییر runtime یا ریبرندینگ انجام نشده؛ T14 باز و T12 حذف‌شده باقی است.

## 9.2 شواهد تکمیلی قرارداد MCP — 2026-12-24
- FAB-R03 / GAP-02: Job 616 / Task 742 / Run 707، exit 0، 1590 ms، بدون timeout/truncation. AST فایل‌های عملیاتی: controller 125، adapter 43، sequence 49، reconcile 33، recovery migration 28، mission_state 37 خط. وجود فایل به معنی فعال بودن آن نیست.
- Adapter RMMZit: constructor(certificate, credential)، get(path)، inventory()، task_status(task_id)، run_result(run_id)، post(path,payload,key=None)، submit_script(device_id,shell,script,timeout,key). inventory از /devices استفاده می‌کند. قرارداد بدنه هنوز کامل مطالعه نشده؛ Adapter جدید ایجاد نشود.
- venv عملیاتی: /opt/farman-mcp/venv؛ mcp 1.30.0، httpx 0.29.0، pydantic 2.14.4، PyJWT 2.15.1، cryptography 51.0.1، starlette 1.11.2، uvicorn 0.58.0. این فهرست جزئی است نه lockfile.
- Build Host: checkout تاریخی INTERNAL_RUNNER_WORKSPACE/farman-legacy در 176d7df6e762dfd5a42aa796c5b0ff16e1805aa0؛ providers/ghost/runtime/farman-controller.py و providers/ghost/install-component.sh موجودند. فقط مرجع تاریخی؛ توسعه و انتشار صرفاً canonical. خطای dubious ownership با اجرای Git تحت build-service-account رفع شد؛ تنظیم Git تغییر نکرد. Installer کامل MCP هنوز احراز نشده.
- هیچ تغییر runtime یا معماری؛ GAP-02 و T14 باز.

## 9.3 مطالعه کامل بدنه MCP — 2026-12-24
FAB-R03/R05، GAP-02/GAP-06: Job 620 / Task 746 / Run 711، exit 0، 43 ms، بدون timeout/truncation؛ شش فایل 315 خط کامل خوانده شدند.
- Controller status version 0.2.0-rc.41 (مقدار در source، نه release provenance). FastMCP stateless streamable-http، JSON response، loopback:8765، verifier و auth_settings موجود، DNS rebinding protection فعال.
- Adapter: HTTPS localhost:8443/api/v1 با CA موجود و systemd credential؛ GET /devices، /tasks/{id}، /script-runs/{id}؛ POST /devices/{id}/tasks با kind=script، shell، script، timeout و Idempotency-Key؛ POST /tasks/{id}/cancel. HTTP timeout=15s. خطاهای POST به ساختار error/http_status/detail تبدیل می‌شوند.
- Sequence موجود: SQLite WAL، sequence_jobs، UUID و seq، unique idem، تعارض payload رد می‌شود؛ queued→submitting→running→terminal؛ worker قدیمی‌ترین job غیرنهایی را پردازش می‌کند. حد 86400 ثانیه برای ambiguity retention در source موجود است؛ پس از آن خطا ثبت می‌شود ولی job terminal نمی‌شود. احتمال head-of-line blocking، نه رخداد عملیاتی اثبات‌شده؛ خارج از مسیر بحرانی Ghost مگر شاهد اثر.
- reconcile_one قبل از sequence.step اجرا می‌شود؛ migration افزایشی jobs و بازیابی health/reconcile. mission_state.py در controller فراخوانی مستقیم ندارد؛ توسعه آن خارج از مسیر بحرانی.
- Ghost از ghost_route.install با همان submit/status/result و root موجود ثبت می‌شود؛ Skills manifest با کنترل containment و SHA256 خوانده می‌شود. هیچ Controller/Adapter/DB/Scheduler جدید لازم نیست.
- منشأ installer و release artifact هنوز باز؛ هیچ تغییر اجرایی یا آزمون T14 انجام نشده.

## 9.4 تطبیق منشأ Controller و Installer تاریخی — 2026-12-24
- FAB-R03/GAP-02: SHA256 فایل providers/ghost/runtime/farman-controller.py در checkout تاریخی 176d7df6e762dfd5a42aa796c5b0ff16e1805aa0 دقیقاً برابر فایل عملیاتی Run 706 است: b7a6594d8fc2d807b0f64d0f248030009098e4b6314eb3d0c41e77bb9e312dda. تطابق محتوا احراز شد، نه منشأ نصب.
- مطالعه کامل providers/ghost/install-component.sh تاریخی: نیازمند controller و venv موجود؛ backup، نصب provider/router/skills، درج hook در controller، به‌روزرسانی manifest و SHA256، py_compile، restart و is-active، rollback با trap ERR. این component installer است نه bootstrap مستقل MCP.
- Workspaceهای بازیابی روی Build Host: farman-rmm، farman-ghost-build.o2utOs، ghost-final.ucu0p5، ghost-patcher.bWtMXR، ghost-patcher.yKMSnV، ghost-release، ghost-updater.A6tA3c. صرف وجود مسیر دلیل اعتبار artifact نیست. مخازن تاریخی فقط خواندنی.
- GAP-02 باز؛ هیچ تغییر اجرایی یا T14 انجام نشده.

## 9.5 بازیابی سوابق نصب MCP — 2026-12-24
- Job 623 / Task 749 / Run 714، exit 0، 173 ms: farman-mcp.service با User/Group=farman-mcp، StateDirectory=farman-mcp، Restart=on-failure، After=rmmzit-server.service و credential.conf موجود. جست‌وجوی محدود سرور و GitLab installer مستقل را پیدا نکرد.
- بانک D:/AI-LAB/Scripts شامل controller، adapter، verifier و اسکریپت‌های auth/native-rc30/errors-rc34/sequential-rc37/reconcile/recovery است. سند KnowledgeBase/Architecture/FRM-RMMZIT-MCP-001.md در بخش rc37 صریحاً بسته‌بندی را تا پذیرش یکپارچه و تصویب مالک به تعویق انداخته است. خروجی سند ناقص (truncated) بود؛ تاریخچه rc24–40 مشاهده شد.
- SHA256 نسخه‌های بانک controller=d1f805f4fa10c556f217d0d7905e29aa79f3530c995f766a7ac1147951c91b28، adapter=b683b328000b77c445bcf682d559d889b75fbc7dfcb785b0986ebaa09d5a6930 (بدون فاصله)، verifier=2cc0ec2b3d9e8d63ccc5c848018fbf2978dbfb1ef66e750fd659beb6e9d88c5e. Controller بانک با نسخه عملیاتی یکسان نیست؛ جایگزینی مستقیم ممنوع.
- پیشنهاد GAP-02: بسته‌بندی مؤلفه‌های عملیاتی موجود در چرخه انتشار، بدون معماری جدید. هنوز پیاده‌سازی نشده. ممیزی مستقل GitHub-only باید کمبود source و شواهد خارج مخزن را صریح اعلام کند.

## 9.6 آماده‌سازی ممیزی مستقل — 2026-12-24
- Source عملیاتی ۹ فایل Python در audit/runtime-mcp ثبت شد (commit 945f5e2، task756/run721). SHA256 هر ۹ فایل با Run719 برابر است.
- پنج Skill، manifest، دو catalog ابزار Ghost، active-version و pip freeze در commit 94c9136 ثبت شدند (task758/run723). این snapshot فقط شاهد ممیزی است؛ نه مسیر نصب یا پیاده‌سازی موازی.
- Build Host main همگام و working tree clean؛ 930 فایل tracked قبل از این به‌روزرسانی. بررسی نام فایل‌های موقت/backup/credential مورد قابل حذف نشان نداد؛ internal/backup و internal/legacy کد محصول هستند و حفظ شدند.
- Gitleaks working-tree scan سه هشدار: دو fixture ناقص PEM در internal/web/diagnostics_internal_test.go:15 و fuzz_internal_test.go:149؛ یک کلید عمومی امضای release در packaging/install.sh:25. بر اساس context این موارد secret عملیاتی نیستند؛ حذف نشدند. تاریخچه کامل Git اسکن نشده است.
- ممیزی GitHub-only می‌تواند Source موجود و snapshot عملیاتی را بررسی کند. Installer مستقل، lock قابل بازتولید و اسکریپت‌های تاریخی خارج مخزن هنوز به عنوان شواهد ناقص گزارش شوند؛ T14 انجام نشده.

## 10. تاریخچه نسخه
| نسخه | تاریخ | تغییر |
|---|---|---|
| 0.1.0 | 2026-12-24 | ایجاد baseline بیرونی، فهرست مسئولیت و رابط، جریان واقعی و شکاف‌های مستند؛ بدون تغییر اجرایی |
| 0.1.1 | 2026-12-24 | ثبت شواهد زنده MCP، Registry، Job، Artifact و بررسی appliance/promote؛ بدون تغییر معماری |
| 0.1.2 | 2026-12-24 | ثبت قرارداد اولیه Adapter، وابستگی‌ها و منشأ تاریخی Controller |
| 0.1.3 | 2026-12-24 | مطالعه کامل بدنه شش فایل MCP و ثبت مسیر اجرا و محدودیت شناخت |
| 0.1.4 | 2026-12-24 | تطابق SHA256 Controller و مطالعه Installer تاریخی Ghost |
| 0.1.5 | 2026-12-24 | ثبت منشأ تاریخی نصب و قرارداد سرویس برای ممیزی مستقل |
| 0.1.6 | 2026-12-24 | ثبت snapshot عملیاتی و بررسی پاکیزگی برای ممیزی مستقل |
| 0.2.0 | 2026-12-24 | به‌روزرسانی قراردادهای یکپارچه‌سازی پس از FRM-PRODUCT-COMPLETION-001: بسته‌بندی یکپارچه DEB/RPM+MCP+Ghost در `farman-build.yml`، مسیر رسمی `farman-mcp/` v0.3.0 با صف‌بندی per-lane، Ghost component v1.2.0، انتقال hook به `server-postinstall.sh` (اجرای root)، انتشار خودکار بانک از طریق GitHub Actions، سخت‌سازی ACL و correlation ID ویندوز، و libpq env برای psql؛ پذیرش T14 و تصمیم کلید امضای Farman برای `TrustedKeys` باز است |
نسخه سند مستقل از نسخه Farman و Ghost است. اصلاح شناخت/شواهد patch، توسعه قرارداد minor، تغییر مصوب معماری major؛ تاریخچه Git و این جدول حفظ شود.

## تصمیم مالک — اصلاح مسیر Signing (2026-12-24)
FAB-R02/R04: Agentهای رسمی و TrustedKeys و اعتبارسنجی upstream حفظ شوند. تولید کلید اختصاصی، FARMAN_RELEASE_KEY و تغییر Trust Store پیش‌نیاز مأموریت نیستند و فعلاً تعلیق می‌شوند. مسیر اول بررسی ارتقای بومی امضاشده upstream و اعمال مجدد ریبرندینگ پذیرفته‌شده و Patcher موجود در چرخه نصب/ارتقا است؛ امکان‌پذیری و rollback هنوز اثبات نشده‌اند. بسته ریبرندشده بدون امضا فقط Candidate آزمون است؛ کنترل امضا حذف نشود. REM-03 تعلیق تصمیم، REM-04 باز، REM-05 تا REM-12 مستقل ادامه یابند. T14 تنها پذیرش نهایی است.

## تصریح محدوده توسط مالک — 2026-12-24
چرخه Agentهای RMMZit کاملاً خارج از Scope پروژه Farman است. هیچ مأموریت توسعه، ساخت، امضا، انتشار، ارتقا، مدیریت چرخه عمر یا آزمون مستقل Agent تعریف نشود. رفتار بومی upstream بدون مداخله حفظ شود. استفاده از Agent موجود برای اجرای وظایف و پذیرش یکپارچگی Farman به معنی ورود چرخه Agent به محدوده نیست. این تصمیم بر هر دستور قبلی متعارض مقدم است.
