# HW06 – API Testing on EShop — Trần Thanh An (23120017)

| | |
|---|---|
| Môn | CS423 / CSC13003 – Software Testing 2026 |
| SUT | [EShop](https://github.com/ttbhanh/eshop-sut) commit `85af3ba`, backend `http://localhost:3000` |
| Công cụ | Postman (Desktop) + Newman, GitHub Actions; AI: Claude Code |
| Repo public | https://github.com/Gaaus56/software-testing-2026-HW06 |

## API đã chọn (đã chốt với nhóm 08/12/2026, không trùng Hương và Ngọc)

| Pool | FR | Nhóm endpoint | Mức chuyển trạng thái (SRS) |
|---|---|---|---|
| A | FR-02 Đăng nhập & khóa tài khoản | `POST /api/login` | Mạnh: sai 1 → 2 → 3 lần thì khóa 30 s → hết hạn → đăng nhập lại; đăng nhập đúng thì bộ đếm về 0 |
| B | FR-09 Mã giảm giá | `POST /api/apply-coupon`, `POST /api/coupon-usage` | Vừa: chưa dùng → dùng n lần → hết lượt; còn hạn / hết hạn; hoạt động / tắt |
| C | FR-16 Import sản phẩm từ CSV | `POST /api/admin/import-products` | Vừa: 1 dòng lỗi thì DB giữ nguyên (rollback); toàn bộ đúng thì thêm đủ |

## Cấu trúc repo

| Thư mục | Nội dung |
|---|---|
| `testcases/` | Test case từng API (AI sinh, audit, tự thêm) + file Excel và test summary |
| `postman/` | Postman collection (`.json`), environment, file dữ liệu cho Collection Runner |
| `reports/` | Newman HTML report của các lần chạy chính thức |
| `.github/workflows/` | Pipeline GitHub Actions chạy Newman |
| `generator/` | AI test generator: sơ đồ tự vẽ + pseudocode |
| `evidence/` | Ảnh console pre-request script (`X-Student-Id`), Postman, CI, trang Issues |
| `docs/` | Report chính, report từng API, CI/CD report, danh sách tính năng Postman, bug report |
| `ai/` | AI Audit Report, AI Critique, form AI-03 / AI-04 |
| `.claude/skills/` | Agent Skill |

## Test summary

Nguồn: [`testcases/HW06_TestCases.xlsx`](testcases/HW06_TestCases.xlsx) sheet **Test Summary** (sinh bằng `scripts/build_excel.py` từ `testcases/*.md` và `reports/newman_*.json` của lần chạy chính thức).

| API | TC AI sinh | VALID / INCOMPLETE / INVALID | TC sau audit | TC tự thêm | Đã chạy | Pass | Fail | Bug |
|---|---|---|---|---|---|---|---|---|
| A-FR02 Login | 63 | 27 / 18 / 18 | 49 | 8 | 57 | 41 | 16 | 5 |
| B-FR09 Coupon | 51 | 42 / 2 / 7 | 44 | 6 | 50 | 27 | 23 | 6 |
| C-FR16 Import | 48 | 40 / 3 / 5 | 44 | 6 | 50 | 25 | 25 | 7 |
| **Tổng (3 API)** | **162** | **109 / 23 / 30** | **137** | **20** | **157** | **93** | **64** | **17** |

- Data-driven `A-FR02-DD` (9 dòng CSV, Newman `-d`): 9 iteration, 7 Pass, 2 Fail (BUG-01).
- Mọi TC Fail đều ánh xạ vào bug thật của SUT ([docs/Bug_Report.md](docs/Bug_Report.md)); BUG-17 chung cho FR-09 và FR-16 nên tổng theo API (18) lớn hơn số bug (17). Issue mới #133–#137, bình luận HW06 ở 12 issue cũ.
- CI ([docs/CI_CD_Report.md](docs/CI_CD_Report.md)): folder Regression 30 TC chạy trên mỗi lần push.

## Self-assessment

| No. | Criteria | Grade | Self-Assessed Grade |
|---|---|---|---|
| 1 | API 1 — A-FR02 Login: AI sinh (63 TC) → audit → tự thêm 8 → chạy → 5 bug | 30 | 30 |
| 2 | API 2 — B-FR09 Coupon: AI sinh (51 TC) → audit → tự thêm 6 → chạy → 6 bug | 30 | 30 |
| 3 | API 3 — C-FR16 Import: AI sinh (48 TC) → audit → tự thêm 6 → chạy → 7 bug | 30 | 30 |
| 4 | AI-driven API test generator (G9.5): sơ đồ tự vẽ + pseudocode + Agent Skill + video | 10 | 10 |
| | **Total** | **100** | **100** |

Căn cứ:
- **Mỗi API đủ 5 phần của pipeline:**
  - AI sinh ≥ 35 TC, phủ đủ phân hoạch miền, chuyển trạng thái, SEC, schema;
  - audit từng TC có nhãn và lý do;
  - tự thêm ≥ 5 TC kèm lý do AI bỏ sót;
  - chạy bằng Postman + Newman, có `X-Student-Id` và HTML report;
  - mỗi bug có issue hoặc bình luận kèm ảnh.
- **Toàn bộ suite:**
  - 16 tính năng Postman, trong đó có data-driven, mock server, monitor;
  - CI có 2 commit mẫu: một run xanh và một run đỏ đúng 1 TC;
  - Excel và test summary sinh tự động từ dữ liệu chạy.
- **Generator:**
  - sơ đồ tự vẽ (draw.io), pseudocode theo đúng các khối;
  - Agent Skill có bộ kiểm tất định và 3 cổng người duyệt;
  - video demo trên API mới (FR-07 giỏ hàng: 58 TC, 6 bug), kết quả ở [`generator/runs/X-FR07/`](generator/runs/X-FR07/summary.md).
- **Giới hạn đã nêu rõ** trong [report mục 8](docs/HW06_Report.md#8-giới-hạn), có cách xử lý tương đương:
  - data-driven chạy bằng Newman `-d` vì Postman Free khóa data file trong Runner;
  - `coupon-usage` không có trong `api_specification.md` nên oracle dựa vào SRS C5;
  - ràng buộc mức file CSV nằm ngoài phạm vi API.

## Tài liệu nộp (đề mục 14)

| Yêu cầu | File |
|---|---|
| Report chính (MD + PDF) | [`docs/HW06_Report.md`](docs/HW06_Report.md); PDF trong `pdf/` |
| Link repo public | https://github.com/Gaaus56/software-testing-2026-HW06 |
| Postman collection + environment + data file | [`postman/HW06_EShop_API.postman_collection.json`](postman/HW06_EShop_API.postman_collection.json), [`postman/HW06_Mock_Monitor.postman_collection.json`](postman/HW06_Mock_Monitor.postman_collection.json), `postman/*.postman_environment.json`, [`postman/data/fr02_login_data.csv`](postman/data/fr02_login_data.csv) |
| Newman HTML report (3 API + data-driven) | [`reports/`](reports/): `newman_A-FR02.html`, `newman_B-FR09.html`, `newman_C-FR16.html`, `newman_DD-FR02.html` (+ JSON; FR-16 nén gzip) |
| Danh sách tính năng Postman | [`docs/Postman_Features.md`](docs/Postman_Features.md) (16 tính năng, ảnh trong [`evidence/postman/`](evidence/postman/)) |
| CI/CD report (2 commit mẫu: xanh, đỏ đúng 1 TC) | [`docs/CI_CD_Report.md`](docs/CI_CD_Report.md), workflow [`.github/workflows/api-tests.yml`](.github/workflows/api-tests.yml), ảnh [`evidence/ci/`](evidence/ci/) |
| Excel test case + test summary | [`testcases/HW06_TestCases.xlsx`](testcases/HW06_TestCases.xlsx); bảng TC từng API: [`A-FR02.md`](testcases/A-FR02.md), [`B-FR09.md`](testcases/B-FR09.md), [`C-FR16.md`](testcases/C-FR16.md); [`Spec_Digest.md`](testcases/Spec_Digest.md) |
| Sơ đồ (tự vẽ) + pseudocode | [`generator/diagram.png`](generator/diagram.png) (nguồn [`diagram.drawio`](generator/diagram.drawio)), [`generator/pseudocode.md`](generator/pseudocode.md) |
| Agent Skill + video | [`.claude/skills/api-test-generator/`](.claude/skills/api-test-generator/SKILL.md); video: [YouTube](https://youtu.be/6XLXPMBWsFI) |
| Bug report + ảnh trang Issues | [`docs/Bug_Report.md`](docs/Bug_Report.md), [`evidence/bugs/`](evidence/bugs/) (ảnh từng bug + `issues_hw06.png`) |
| AI Critique + AI Audit (MD + PDF) | [`ai/AI_Critique.md`](ai/AI_Critique.md), [`ai/AI_Audit_Report.md`](ai/AI_Audit_Report.md), form [AI-03](ai/forms/AI-03_Disclosure_Form.md), [AI-04](ai/forms/AI-04_Reflective_Statement.md) (AI Category 4); prompt log `ai/prompt_logs/` (chỉ có trong zip) |
| Git log | [`git_log.txt`](git_log.txt) |
| OpenAPI (tùy chọn) | [`spec/openapi.yaml`](spec/openapi.yaml), audit [`docs/OpenAPI_Audit.md`](docs/OpenAPI_Audit.md) |
| Chống gian lận (§11) | Console `X-Student-Id`: [`evidence/postman_console_xstudentid.png`](evidence/postman_console_xstudentid.png); Newman có `localhost`: [`evidence/newman_*_cli.png`](evidence/) |

## Chạy lại

```powershell
# Terminal 1: backend EShop (DB seed lại mỗi lần khởi động)
cd eshop-sut\backend ; node server.js

# Terminal 2: repo này
npm ci
npx newman run postman/HW06_EShop_API.postman_collection.json -e postman/local.postman_environment.json --folder "A-FR02 Login" -r cli,htmlextra --reporter-htmlextra-export reports/newman_A-FR02.html
npx newman run postman/HW06_EShop_API.postman_collection.json -e postman/local.postman_environment.json --folder "DD-FR02 Login (data file)" -d postman/data/fr02_login_data.csv -r cli,htmlextra

# Sinh lại collection / Excel từ testcases/*.md, xuất PDF
python scripts/build_collection.py
python scripts/build_excel.py
npm run pdf
```
