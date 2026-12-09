# Tính năng Postman đã dùng — HW06 (23120017)

Collection: `postman/HW06_EShop_API.postman_collection.json` (194 request: 157 TC + 1 request data-driven + 6 Mock + 30 Regression), sinh bằng `scripts/build_collection.py` từ `testcases/*.md`. Workspace Postman: **HW06 EShop 23120017**. Ảnh: `evidence/postman/` (ảnh chụp trong Postman Desktop) và `evidence/` (Newman).

## 1. Tổng hợp

| # | Tính năng | Dùng trong HW06 như thế nào | Ở đâu | Ảnh |
|---|---|---|---|---|
| 1 | Workspace | Workspace riêng **HW06 EShop 23120017** chứa 2 collection (`HW06 EShop API`, `HW06 Mock Monitor`), 2 environment, 1 mock server, 1 monitor | Postman Desktop | [pm_workspace.png](../evidence/postman/pm_workspace.png) |
| 2 | Collection, folder, sub-folder | 6 folder: `A-FR02 Login`, `B-FR09 Coupon`, `C-FR16 Import` (mỗi folder chia `Domain / State / Security / Schema / Extend`), `DD-FR02 Login (data file)`, `Mock`, `Regression` (tập con cho CI, xem [CI_CD_Report.md](CI_CD_Report.md)). Tên request bắt đầu bằng mã TC | `postman/HW06_EShop_API.postman_collection.json` | [pm_workspace.png](../evidence/postman/pm_workspace.png) |
| 3 | Collection variables | `studentId`; thư viện script dùng chung `libPre`, `libTest`; JSON Schema `schema_LOGIN_200`, `schema_ERROR`, `schema_COUPON_200`, `schema_IMPORT_REPORT`; token cache `adminToken`, `userToken` | Collection → Variables | [pm_variables.png](../evidence/postman/pm_variables.png) |
| 4 | Environment | `HW06 local (23120017)`: `baseUrl = http://localhost:3000`, `studentId`. `HW06 mock (23120017)`: `mockUrl` (URL Postman mock server), `mockToken`. Trong repo `mockUrl` để giá trị mẫu; mỗi người tự tạo mock và điền URL | `postman/local.postman_environment.json`, `postman/mock.postman_environment.json` | [pm_environment.png](../evidence/postman/pm_environment.png) |
| 5 | Pre-request script cấp collection | Gắn header `X-Student-Id: 23120017` vào **mọi** request và `console.log` (đề §6.4, §11) | Collection → Scripts → Pre-request. Cùng script gán `badToken` cho 3 TC token sai (xem mục 3) | [pm_scripts.png](../evidence/postman/pm_scripts.png) |
| 6 | Pre-request script cấp request, `pm.sendRequest` | Mỗi TC tự dựng trạng thái: đăng ký / đăng nhập tài khoản riêng, tạo mã giảm giá, xóa danh mục, đếm DB, chạy chuỗi bước bằng `runSteps` (gọi `pm.sendRequest` nối tiếp) | Request bất kỳ → Scripts | [pm_scripts.png](../evidence/postman/pm_scripts.png) |
| 7 | Test script (`pm.test`, Chai, JSON Schema) | Kiểm status, body, header, schema (`pm.response.to.have.jsonSchema`) theo quy ước oracle O1…O8; kiểm DB trước / sau bằng `pm.sendRequest` | Request → Scripts → Post-response | [pm_scripts.png](../evidence/postman/pm_scripts.png) |
| 8 | Biến động (`pm.variables`, `pm.iterationData`, `pm.execution.skipRequest`) | Email / mã duy nhất theo thời gian (`ts`), body dựng trong script (`{{payload}}`, `{{ddBody}}`), bỏ qua request khi thiếu data file / `mockUrl` (`pm.variables.get` nên nhận `mockUrl` ở environment lẫn biến collection) | `libPre`, folder DD-FR02, Mock | [pm_mock_call.png](../evidence/postman/pm_mock_call.png) (console) |
| 9 | Console | Xem log `X-Student-Id: 23120017 → POST …` và Request Headers | Postman Console | [postman_console_xstudentid.png](../evidence/postman_console_xstudentid.png) |
| 10 | Data-driven (data file CSV) | 9 dòng `postman/data/fr02_login_data.csv` → 9 iteration của `A-FR02-DD`. Postman Free khóa data file trong Collection Runner, nên chạy bằng Newman `-d` | `postman/data/`, `reports/newman_DD-FR02.*` | [newman_DD-FR02_cli.png](../evidence/newman_DD-FR02_cli.png), [newman_DD-FR02_html.png](../evidence/newman_DD-FR02_html.png) |
| 11 | Example (saved response) | 6 request folder `Mock` (M-01…M-06), mỗi request 1 Example **viết theo đặc tả** FR-02, FR-09, FR-16 (hợp đồng API, không phải response của SUT) | Folder `Mock` | [pm_example.png](../evidence/postman/pm_example.png) |
| 12 | Mock server | Mock `HW06 Mock 23120017` (Public) tạo từ collection `HW06 Mock Monitor` bằng **⋯ → More → Create mock server**, URL `https://cc3817aa-39d2-4042-b403-e20ea36dbf6c.mock.pstmn.io`. Request chọn Example bằng header `x-mock-response-name`. Gọi thử M-03: 200, `discount_amount` 50.000, Test Results 3/3 | Postman cloud (`*.mock.pstmn.io`) | [pm_mock_server.png](../evidence/postman/pm_mock_server.png), [pm_mock_call.png](../evidence/postman/pm_mock_call.png), [pm_mock_call_body.png](../evidence/postman/pm_mock_call_body.png) |
| 13 | Monitor (chạy theo lịch trên cloud) | Monitor `HW06 Mock Monitor — 23120017` tạo bằng **⋯ → More → Create monitor**, region US (East), không environment (`mockUrl`, `mockToken` là biến collection). Lần chạy 10:05 09/12/2026: 6 request, 15/15 test Pass, trạng thái Healthy | `postman/HW06_Mock_Monitor.postman_collection.json` | [pm_monitor.png](../evidence/postman/pm_monitor.png) |
| 14 | Collection Runner | Chạy collection `HW06 Mock Monitor` (Run type Functional, Local, 1 iteration): 6 request, 15/15 test Pass, 0 Skipped | Postman Runner | [pm_runner_mock.png](../evidence/postman/pm_runner_mock.png) |
| 15 | Newman CLI + reporter `htmlextra` | Chạy chính thức từng API, xuất HTML + JSON | `reports/newman_*.html`, `.json` | [newman_A-FR02_cli.png](../evidence/newman_A-FR02_cli.png), [newman_A-FR02_html.png](../evidence/newman_A-FR02_html.png) |
| 16 | Export collection / environment JSON | Collection, environment (`local`, `ci`, `mock`), data file lưu trong repo để chạy lại bằng Newman và CI (GitHub Actions chạy folder `Regression`) | `postman/`, `.github/workflows/api-tests.yml` | [ci_pass.png](../evidence/ci/ci_pass.png) |

## 2. Mock server và Monitor

**Vì sao cần mock:** Postman Monitor chạy trên cloud của Postman nên không gọi được `http://localhost:3000` (README nhóm 8.5). Monitor vì vậy chạy vào **mock server**: mock trả các Example viết theo đặc tả, monitor kiểm tra hợp đồng API (status, trường bắt buộc, công thức) theo lịch.

| Request | Example (header `x-mock-response-name`) | Đặc tả | Test |
|---|---|---|---|
| M-01 `POST /api/login` | `200 Login OK`: `token`, `user` **không có** `password` | FR-02, SEC-01 | 200, JWT 3 phần, không có `password` |
| M-02 `POST /api/login` | `401 Invalid credentials` | FR-02 (thông báo chung) | 401, không token, có `error` |
| M-03 `POST /api/apply-coupon` | `200 SAVE10 10 percent`: `discount_amount` 50.000, `final_amount` 450.000 | FR-09 công thức `total × value / 100` | discount = 50.000, final = total − discount |
| M-04 `POST /api/apply-coupon` | `400 Below minimum` | FR-09 C3 | 4xx, không có `discount_amount` |
| M-05 `POST /api/admin/import-products` | `200 Import 2 of 2`: `inserted` 2, `errors` [] | FR-16 | `inserted` 2, `errors` rỗng |
| M-06 `POST /api/admin/import-products` | `400 Rollback with reasons`: `inserted` 0, `errors` nêu lý do | FR-16 (rollback, báo lý do) | `inserted` 0, `errors` ≥ 1 |

Ghi chú:

- Tên Example chỉ dùng ký tự ASCII vì nó đi trong header HTTP `x-mock-response-name` (tên có dấu làm request lỗi, đã gặp khi chạy thử).
- Mã status của M-06 và câu chữ `error` là minh họa: SRS chỉ yêu cầu rollback và báo cáo, không quy định status (quy ước O1i).
- Folder `Mock` có pre-request `pm.execution.skipRequest()` khi không có `mockUrl` (kiểm bằng `pm.variables.get`), nên Newman local và CI không gọi nhầm: chạy với environment local thì folder Mock 0 request.
- Postman Desktop bản đang dùng không cho chọn environment trong Collection Runner và danh sách environment ở thanh trên báo trống, nên `mockUrl`, `mockToken` được khai báo làm **biến collection** của `HW06 Mock Monitor`. Giá trị phải được đồng bộ lên cloud (biểu tượng ☁): lần đầu để giá trị local, monitor chạy 0 request vì cloud không thấy `mockUrl`.
- Newman chạy collection Mock Monitor vào mock thật: 6 request, 15/15 assertion Pass (trùng kết quả Runner và Monitor).
- Trước khi dùng Postman cloud, 6 request đã được chạy bằng Newman vào một mock giả lập trên máy (trả đúng các Example theo header): 6 request, 15/15 assertion Pass.

## 3. Hạn chế của Postman Free đã gặp

| Tính năng | Hạn chế | Cách xử lý |
|---|---|---|
| Collection Runner + data file | Bị khóa ("Upgrade to use datasets and data files") | Newman `-d postman/data/fr02_login_data.csv` |
| Mock server | Giới hạn số lần gọi mỗi tháng | Chỉ gọi khi chụp minh chứng và khi monitor chạy |
| Monitor | Giới hạn số lần chạy mỗi tháng; cloud không gọi được `localhost`; chỉ đọc giá trị biến đã đồng bộ cloud | Lịch thưa, chạy vào mock server; biến `mockUrl` đồng bộ cloud; tạm dừng sau khi chụp kết quả |
| Import collection (Secret Scanner) | Postman từ chối import ("Import Failed", không nêu lý do) collection chứa chuỗi giống token thật: JWT `eyJ…` trong Example M-01 và header `Authorization: Bearer abc.def.ghi` của B-FR09-SEC-02, B-FR09-SEC-08, C-FR16-SEC-02. Tìm ra bằng cách import từng phần collection | Example dùng token giả `mock-header.mock-payload.mock-signature`; token sai dựng trong pre-request cấp collection (`badToken`), giá trị gửi đi vẫn là `abc.def.ghi`, kết quả Newman không đổi |
| Environment trong Runner | Không có ô chọn environment | Đặt `mockUrl` làm biến collection |
