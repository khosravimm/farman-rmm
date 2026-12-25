# گزارش اجرای پایپلاین و ممیزی کارهای باقی‌مانده فرمان

- **زمان اجرا (UTC):** `2026-12-25T09:02:18.442909+00:00`
- **Commit مبنا:** `c556a0284f6446ff94afaab5f0d842cf90ef3a35`
- **وضعیت کلی DAG:** `PASS` (19/19 تسک در 9 موج اجرایی)
- **ممیزی سند انتقال دانش:** `PASS`
- **یافته‌های محرمانگی `F-12`:** 0 نشانه (0 تکرار)

## ۱. خلاصه شمارش وضعیت اجرا

| وضعیت | تعداد |
| :--- | ---: |
| `BLOCKED_ARTIFACT_UNAVAILABLE` | 1 |
| `DEFERRED_BY_OWNER` | 1 |
| `OWNER_APPROVED_SIMPLE_ED25519_PENDING_SECRET` | 1 |
| `PASS` | 3 |
| `PASS_E2` | 11 |
| `PASS_HISTORICAL_CI` | 2 |

## ۲. ترتیب موج‌های اجرایی (Topological Waves)

1. `GATE-00-DOC-AUDIT`, `REM-01`, `REM-02`
2. `GATE-01-CONFIDENTIALITY`, `GATE-02-REPO-SYNC`, `REM-03`
3. `DELIVERY-001-VERIFY`, `REM-04`, `REM-06`
4. `REM-05`, `REM-07`, `REM-08`, `REM-11`
5. `REM-09`, `REM-12`
6. `REM-10`
7. `REM-13`
8. `T14-ACCEPTANCE`
9. `T15-FINAL-DOCS`

## ۳. نتایج ممیزی به تفکیک کار

| شناسه | فاز | نقش مسئول | وضعیت اجرا | یادداشت ممیزی |
| :--- | :--- | :--- | :--- | :--- |
| `GATE-00-DOC-AUDIT` | `P0-AUDIT` | ایجنت تحلیل / ممیز فنی | `PASS` | ساختار سند، نگاشت کامل REM/T14 و فرمت Commit/SHA256 بررسی شد. |
| `GATE-01-CONFIDENTIALITY` | `P0-AUDIT` | ایجنت تحلیل / ممیز فنی | `PASS` | 0 نشانه/برچسب داخلی (0 مورد) بررسی شد. |
| `REM-01` | `P0-BASELINE` | ایجنت برنامه‌نویس | `PASS_HISTORICAL_CI` | بر مبنای شواهد CI ثبت‌شده در سند؛ در این Sandbox بازاجرا نشده است. |
| `REM-02` | `P0-BASELINE` | ایجنت برنامه‌نویس | `PASS_HISTORICAL_CI` | بر مبنای شواهد CI ثبت‌شده در سند؛ در این Sandbox بازاجرا نشده است. |
| `REM-03` | `P1-DECISION` | مالک پروژه | `OWNER_APPROVED_SIMPLE_ED25519_PENDING_SECRET` | مالک امضای ساده Ed25519 با relsign را برای RC تأیید کرده است؛ secret انتشار FARMAN_RELEASE_KEY هنوز در مخزن موجود نیست. Candidate unsigned فقط با انتخاب صریح نصب می‌شود. |
| `GATE-02-REPO-SYNC` | `P1-PREP` | ایجنت عملیات | `PASS_E2` | شاخه main، Commit محلی و Remote منطبق؛ Working Tree پاک پس از انتشار. |
| `DELIVERY-001-VERIFY` | `P1-PREP` | ایجنت تحلیل / ممیز فنی | `BLOCKED_ARTIFACT_UNAVAILABLE` | بسته DELIVERY-001 در Library، workspace ساخت، شاخه‌ها و PRهای مخزن یافت نشد. پیاده‌سازی فعلی مستقل بررسی شده، اما اصالت و محتوای بسته تحویلی قابل تأیید نیست. |
| `REM-04` | `P2-DECISION-FIX` | مالک پروژه | `DEFERRED_BY_OWNER` | Hook ارتقای Native برای حفظ Ghost و MCP در بسته DEB/RPM پیاده‌سازی شده است؛ بسته امضاشده بالادستی برند embedded را بازنویسی می‌کند و آزمون Native UI Upgrade امضاشده انجام نشد. تصمیم/وضعیت مالک: ریسک ثبت‌شده و به‌روزرسانی خودکار خاموش است (server_updates.auto=false)؛ مسیر پذیرفته‌شده، نصب Releaseهای Farman با بکاپ و --allow-unsigned-candidate است. |
| `REM-08` | `P2-FIX` | ایجنت برنامه‌نویس | `PASS_E2` | Ghost Windows/Linux 1.2.1 با upstream 0.24.8 مستقر؛ active-version، transport task و ACLها روی میزبان‌های واقعی بررسی شدند؛ اجرای Ghost MCP System/User روی Windows و Linux موفق بود. |
| `REM-05` | `P2-FIX` | ایجنت برنامه‌نویس | `PASS_E2` | نصب/ارتقا/تعمیر واقعی با install.sh در واحد systemd مستقل: Result=success و Exit 0؛ بکاپ کامل PostgreSQL/SQLite/باینری/کانفیگ؛ Restore واقعی dump در PostgreSQL موقت با شمارش منطبق تأیید و سپس DB موقت حذف شد (devices 12، users 1، scripts 4، script_schedules 76، script_runs 1544، audit_log 3926، settings 7). Rollback کامل و مخرب روی سرویس عملیاتی اجرا نشد (محدودیت ثبت‌شده). |
| `REM-06` | `P2-FIX` | ایجنت برنامه‌نویس | `PASS_E2` | MCP 0.3.1 مستقر شد؛ Windows Native User از مسیر واقعی MCP با execution_context=user و target_user: Job 4495a662-484b-4456-865b-37d4ca81f50b / Task 1633 / Run 1568، Exit 0، session=2، admin=False. آزمون‌های منفی 400؛ Linux با runuser؛ سازگاری صف قدیمی و بازگردانی Skill در rollback حفظ شد. |
| `REM-07` | `P2-FIX` | ایجنت برنامه‌نویس | `PASS_E2` | آزمون زنده restart: Job A (a100b566-0c5f-4526-8ac4-89224e3b4a7f، Sleep 25s) و Job B وابسته (3d3e904e-1404-4b61-ac99-03edf469aae4، depends_on=A)؛ پس از systemctl restart farman-mcp هر دو done شدند (Task 1631/1632، Run 1566/1567، Exit 0). شاهد مستقل قبلی: Run 1436. |
| `REM-11` | `P2-FIX` | ایجنت عملیات | `PASS_E2` | کلاینت/نقش موقت M2M با Logto Management API ساخته و پس از آزمون حذف شد (204؛ app=0، role=0). توکن واقعی client_credentials با claims iss/aud/scope=farman:admin/exp(+3600s) پذیرفته شد؛ initialize 200 با serverInfo Farman 1.30.0؛ tools/list 104 ابزار؛ بدون توکن/نامعتبر/بدون scope → 401. انتظار زمانی برای انقضای واقعی 3600 ثانیه انجام نشد (اعمال exp در verifier؛ محدودیت ثبت‌شده). |
| `REM-09` | `P2-FIX` | ایجنت عملیات | `PASS_E2` | Ensure Linux/Windows پس از اصلاح IPv4 و حذف schema probe و پس از ارتقای c556a02 در چرخه‌های زمان‌بندی‌شده موفق اجرا شدند؛ پس از ارتقا (07:45 UTC): Jobهای #125/#126 و Runs 1570-1581 همگی Exit 0 (Audit 3985-3998). OS Tag Sync پس از ارتقا: Job #124 / Run 1569 در 07:30 UTC، Exit 0 (Audit 3982/3983)؛ Patcher پس از نصب اجرا شد و Router/Skills به‌روزرسانی شد. |
| `REM-10` | `P3-RELEASE` | ایجنت برنامه‌نویس | `PASS_E2` | Release farman-0.28.0-rc-c556a0284f64 دارای assetهای farman-mcp-0.3.1.tar.gz و farman-ghost-1.2.1.tar.gz همراه .sha256؛ COMPONENT.txt شامل Source commit c556a0284f6446ff94afaab5f0d842cf90ef3a35؛ SHA256 مؤلفه‌های نصب‌شده ثبت شد؛ CI build 51743265998، security 51743266022 و Ghost bank sync 51743289214 موفق. |
| `REM-12` | `P3-DOCS-CLEANUP` | ایجنت تحلیل / ممیز فنی | `PASS_E2` | F-12 روی README، FARMAN.md، docs/**، audit/** و workflowها صفر یافته؛ F-16: هیچ وابستگی build/runtime به audit/runtime-mcp یافت نشد؛ جداسازی تاریخی مستندات حفظ شد. |
| `REM-13` | `P3-RELEASE` | ایجنت عملیات | `PASS_E2` | Release یکپارچه farman-0.28.0-rc-c556a0284f64 از Commit c556a0284f6446ff94afaab5f0d842cf90ef3a35 منتشر و روی سرور عملیاتی مستقر شد؛ CI build 51743265998، security 51743266022 و Ghost bank sync 51743289214 موفق. |
| `T14-ACCEPTANCE` | `P4-GATE` | مالک پروژه / ایجنت عملیات | `PASS_E2` | ۲۴/۲۴ معیار T14 در ماتریس با شاهد E2/E3 ثبت شد؛ شواهد کلیدی: ScriptsAsUser MCP Task 1633/Run 1568، Restart Recovery Runs 1566/1567، Scheduler Run 1569 و Ensure پس از ارتقا (Runs 1570-1581)، OAuth واقعی Logto، Restore واقعی در DB موقت، Snapshot منطبق (12 devices/1 user/4 scripts/76 schedules/8 settings، 12/12 online). محدودیت‌های ثبت‌شده: T14-01 VM تمیز مستقل، T14-05 انتظار انقضای واقعی 3600s، T14-20 Rollback مخرب production، REM-04 ریسک باز با auto-update خاموش. |
| `T15-FINAL-DOCS` | `P5-CLOSURE` | ایجنت تحلیل / ممیز فنی | `PASS` | FARMAN-ACCEPTANCE-MATRIX، FARMAN-SESSION-SUMMARY، FARMAN-PROJECT-HANDOVER (بخش ۲۱)، FARMAN.md، INSTALL-UPGRADE و مانیفست با شواهد Release c556a02 به‌روزرسانی و پایپ‌لاین audit با Doc audit pass=True و F-12=0 بازتولید شد. |

## ۴. یافته‌های اسکن محرمانگی (`F-12`)

| نشانه داخلی | تعداد تکرار در سند |
| :--- | ---: |

## ۵. پوشش معیارهای `T14`

تمامی ۲۴ معیار `T14-01` تا `T14-24` در مانیفست به بسته‌های `REM` متصل و پوشش داده شده‌اند.

## ۶. هشدار صداقت شواهد

این اسکریپت ممیزی ساختار اسناد، DAG، نگاشت T14 و سطح عمومی F-12 را اجرا می‌کند؛ عملیات خارجی را خودش اجرا نمی‌کند. وضعیت‌های E2 در مانیفست به Run IDهای واقعی ثبت‌شده در status_detail متکی‌اند و باید با لاگ‌های سامانه تطبیق داده شوند. موارد PENDING/BLOCKED همچنان باز هستند.
