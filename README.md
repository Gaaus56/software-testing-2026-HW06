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

_Điền sau khi chạy: số API, test case AI sinh / tự thêm / đã chạy / pass / fail, số bug._

## Tự đánh giá

_Điền khi nộp._
