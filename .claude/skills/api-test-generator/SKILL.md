---
name: api-test-generator
description: Sinh bộ test case API (Domain / State / Security / Schema) từ đặc tả, kiểm tự động, audit có người duyệt, mở rộng TC AI bỏ sót rồi xuất Postman collection và chạy Newman. Dùng khi được yêu cầu "sinh test case API", "generate API tests" cho một endpoint / FR của SUT có file api_specification.md (ví dụ EShop).
---

# api-test-generator

Quy trình HW06 (việc 2–14) đóng gói thành skill: AI làm từng bước theo kỹ thuật kiểm thử, **người duyệt quyết định** ở các cổng ⛔. Không sinh "tất cả TC" bằng một prompt.

Công cụ: `scripts/apigen.py` (Python chuẩn, không cần cài gói). Tài liệu: [references/tcs_format.md](references/tcs_format.md), [references/oracle_rules.md](references/oracle_rules.md), ví dụ [references/example_tcs.json](references/example_tcs.json).

## Đầu vào (hỏi người dùng nếu thiếu)

| Đầu vào | Ví dụ |
|---|---|
| File đặc tả API | `../eshop-sut/api_specification.md` |
| SRS + bảng SEC | `../eshop-sut/README.md` (mục FR-xx, SEC-01…07) |
| API cần test (FR + nhóm endpoint) | `FR-07, POST /api/cart (+ GET /api/cart để đọc lại)` |
| Mã sinh viên (header `X-Student-Id`) | `23120017` |
| Tiền tố ID, thư mục đầu ra | `X-FR07`, `generator/runs/X-FR07/` |
| Ngưỡng số TC AI sinh | mặc định 35 |

Đầu ra trong thư mục chạy: `spec_digest.md`, `tcs.json`, `check_report.md`, `tcs.md`, `collection.json`, `newman.html`, `summary.md`.

## Quy trình

Đánh dấu tiến độ bằng TodoWrite theo 8 bước. Sau mỗi bước báo ngắn: đầu vào, đầu ra, số liệu.

### Bước 1 — Spec digest
Đọc **chỉ** mục đặc tả của API được chọn (API spec, SRS FR, SEC áp dụng). Viết `spec_digest.md`:
1. Endpoint, method, header, body, response đặc tả nêu.
2. Bảng tham số → lớp tương đương / biên, mỗi lớp có mã (`V-qty`, `I-qty-zero`…). Đây là `meta.params`.
3. Máy trạng thái (nếu SRS có): trạng thái, chuyển, điều kiện → `meta.transitions`.
4. SEC áp dụng và lý do → `meta.sec_applicable`; schema response → `meta.schemas`, `schema_defs`.
5. Bảng **"đặc tả bỏ ngỏ"**: điểm không quy định (mã lỗi, hành vi biên). Đề xuất quy ước oracle cho từng điểm theo [oracle_rules.md](references/oracle_rules.md) mục 1.

⛔ **Cổng 1:** dừng, trình bày bảng "đặc tả bỏ ngỏ" + quy ước oracle đề xuất. Người dùng chốt hoặc sửa. Ghi quyết định vào `spec_digest.md`.

### Bước 2 — Sinh TC theo 4 lượt riêng
Tạo `tcs.json` với `meta` từ bước 1. Sinh **4 lượt riêng**, mỗi lượt một nhóm, prompt mỗi lượt gồm: bảng tham số / trạng thái / SEC tương ứng, quy ước oracle đã chốt, checklist nhóm ([oracle_rules.md](references/oracle_rules.md) mục 2), định dạng [tcs_format.md](references/tcs_format.md).
- Lượt Domain (`D`): EP + BVA mọi lớp trong `meta.params`.
- Lượt State (`S`): mọi chuyển trong `meta.transitions`, có bước đọc lại trạng thái.
- Lượt Security (`SEC`): mọi mã trong `meta.sec_applicable`, IDOR, mass assignment.
- Lượt Schema (`SC`): mọi schema trong `meta.schemas`.
Mỗi TC có `basis` trỏ về đặc tả. Chưa gắn `label`.

### Bước 3 — Bộ kiểm tự động (vòng lặp)
```bash
python .claude/skills/api-test-generator/scripts/apigen.py check <dir>/tcs.json --min-ai 35
```
Có lỗi (`CHƯA_PHỦ`, `KỲ_VỌNG_HAI_NGHĨA`, `NGOÀI_PHẠM_VI`, `THIẾU_SỐ_LƯỢNG`…) → sửa hoặc **sinh lại đúng lượt bị thiếu** (không sinh lại tất cả), chạy lại. Tối đa 3 vòng; còn lỗi thì báo người dùng. Kết quả ở `check_report.md`.

### Bước 4 — Chạy thử trước audit (tùy chọn nhưng nên làm)
Xuất collection và chạy Newman (bước 7) để thấy TC nào lỗi **script** (sai dữ liệu chuẩn bị, sai đường dẫn JSON). Lỗi script sửa ngay; TC Fail vì SUT giữ nguyên để audit.

### Bước 5 — Audit (human review)
Xuất bảng cho người duyệt:
```bash
python .claude/skills/api-test-generator/scripts/apigen.py md <dir>/tcs.json <dir>/tcs.md
```
Với từng TC, AI **đề xuất** nhãn `VALID` / `INCOMPLETE` / `INVALID` + `audit_reason`, đối chiếu [oracle_rules.md](references/oracle_rules.md) mục 3. INCOMPLETE kèm bản sửa (TC mới, ID hậu tố `r`, `fix_id` trỏ tới). INVALID không có bản sửa thì bị loại khỏi collection.

⛔ **Cổng 2:** trình bày bảng đề xuất nhãn (gom theo lý do). Người dùng duyệt / đổi nhãn. Ghi nhãn cuối vào `tcs.json`, chạy lại `check` (phải 0 lỗi).

### Bước 6 — Mở rộng (TC AI bỏ sót)
AI liệt kê **ứng viên** mà 4 lượt chưa có, ưu tiên: kết hợp State × Security, mass assignment, trường thừa, Unicode tiếng Việt, sai `Content-Type`, ký tự điều khiển, dữ liệu nhạy cảm trong response / JWT, dữ liệu của người khác (IDOR). Mỗi ứng viên nêu oracle và căn cứ; ứng viên không có oracle trong đặc tả ghi thành câu hỏi làm rõ.

⛔ **Cổng 3:** người dùng chọn ≥ 5 ứng viên. Thêm thành TC nhóm `E` với `why_missed` (prompt, giới hạn model, hay đặc điểm API).

### Bước 7 — Xuất collection và chạy
```bash
python .claude/skills/api-test-generator/scripts/apigen.py collection <dir>/tcs.json <dir>/collection.json
npx newman run <dir>/collection.json -e postman/local.postman_environment.json -r cli,htmlextra --reporter-htmlextra-export <dir>/newman.html
```
Collection có pre-request cấp collection gắn `X-Student-Id`, mỗi TC tự đăng ký / đăng nhập tài khoản riêng (`meta.roles`, `{{ts}}`), các bước trước chạy bằng `pm.sendRequest`, test sinh từ `expect`.

### Bước 8 — Phân loại kết quả và phản hồi
Với mỗi TC Fail: **bug SUT** (kỳ vọng có căn cứ, SUT sai) hay **lỗi TC** (sửa TC, quay lại bước 5). Gom TC Fail theo nguyên nhân thành bug ứng viên (bước tái hiện, mong đợi theo đặc tả, thực tế). Ghi `summary.md`: số TC AI sinh / nhãn / sau audit / tự thêm / chạy / Pass / Fail, bug ứng viên, câu hỏi làm rõ. Lớp / chuyển trạng thái phát hiện thêm khi chạy → bổ sung `meta`, quay lại bước 2 cho nhóm đó.

## Nguyên tắc

- Không chép kỳ vọng từ mã nguồn SUT; mã chỉ dùng để biết cách chuẩn bị dữ liệu.
- Không tự quyết ở cổng ⛔; nếu người dùng bảo "tự làm hết", vẫn ghi rõ quyết định nào AI đề xuất, quyết định nào người duyệt.
- Không gọi API ngoài phạm vi để kiểm (O5).
- Báo cáo trung thực: số liệu lấy từ `check_report.md` và Newman, không ước lượng.
