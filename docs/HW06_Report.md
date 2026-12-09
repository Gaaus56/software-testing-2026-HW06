# HW06 — API Testing on EShop — Report

| | |
|---|---|
| Sinh viên | Trần Thanh An (23120017) |
| Môn | CS423 / CSC13003 – Software Testing 2026 |
| SUT | [EShop](https://github.com/ttbhanh/eshop-sut) commit `85af3ba`, backend `http://localhost:3000` (DB seed lại mỗi lần khởi động) |
| Công cụ | Postman Desktop, Newman 6.2.3 + `newman-reporter-htmlextra`, GitHub Actions; AI: Claude Code (Claude Opus 5.5) |
| Repo public | https://github.com/Gaaus56/software-testing-2026-HW06 |
| Thời gian | 08/12/2026 20:40 – 09/12/2026 |

## 1. Phạm vi

Ba API (Gói 3, chốt với nhóm ngày 08/12, không trùng với hai thành viên còn lại):

| Pool | FR | Endpoint | Máy trạng thái |
|---|---|---|---|
| A | FR-02 Đăng nhập & khóa tài khoản | `POST /api/login` | 0 → 1 → 2 → 3 lần sai → khóa 30 s → hết khóa; đăng nhập đúng thì bộ đếm về 0 |
| B | FR-09 Mã giảm giá | `POST /api/apply-coupon`, `POST /api/coupon-usage` | Chưa dùng → dùng n lần → hết lượt (C5); còn hạn / hết hạn (C2); tồn tại / đã xóa (C1) |
| C | FR-16 Import sản phẩm | `POST /api/admin/import-products` | DB trước → import → DB sau (thêm đủ, hoặc giữ nguyên khi có dòng lỗi) |

**Ngoài phạm vi:**
- Ràng buộc mức file CSV của FR-16 (đuôi `.csv`, dòng header, RFC 4180) do trang Web Admin xử lý trước khi gọi API. Các lỗi này đã báo ở HW02 / HW04 (#104–#106).
- Giao diện web.

## 2. Quy trình

Mỗi API đi qua 5 bước, mỗi bước một commit có tiền tố `[<API>][<bước>]` (xem [`git_log.txt`](../git_log.txt)):

```mermaid
flowchart LR
  S[spec digest] --> G[gen: AI sinh 4 lượt<br/>Domain, State, Security, Schema]
  G --> A[audit: gán nhãn<br/>VALID / INCOMPLETE / INVALID]
  A --> E[extend: tự thêm TC<br/>AI bỏ sót]
  E --> R[run: Postman + Newman]
  R --> B[bugs: Bug report + GitHub Issues]
```

| Bước | Làm gì | Kết quả |
|---|---|---|
| Spec digest | Đọc `api_specification.md`, SRS (FR, SEC-01…07), mã `server.js`. Tóm tắt request, tham số, mã phản hồi, schema, máy trạng thái, SEC áp dụng, các chỗ đặc tả và mã khác nhau | [`testcases/Spec_Digest.md`](../testcases/Spec_Digest.md) |
| Gen | AI sinh 4 lượt riêng cho mỗi API, mỗi lượt một kỹ thuật. Mỗi lượt một commit `[gen]` giữ nguyên văn bản AI sinh | `testcases/<API>.md` mục 1–4 |
| Audit | Từng TC được gắn nhãn kèm lý do. INCOMPLETE thì có bản sửa `…r`; INVALID thì loại hoặc gộp. Các điểm đặc tả bỏ ngỏ được chốt thành quy ước oracle O1–O8 | mục 5 |
| Extend | Tự thêm ít nhất 5 TC mà AI bỏ sót, kèm lý do bỏ sót | mục 6 |
| Run | `scripts/build_collection.py` sinh collection từ các file TC. Newman chạy chính thức từng API, xuất HTML + JSON | `postman/`, `reports/` |
| Bugs | Mỗi TC Fail được quy về một bug SUT (không có Fail do script). Bug đã có issue thì bình luận "HW06", bug mới thì tạo issue, mỗi issue có ảnh | [`docs/Bug_Report.md`](Bug_Report.md) |

**Chống gian lận (§11):**
- Pre-request script cấp collection gắn `X-Student-Id: 23120017` vào mọi request và in ra console ([ảnh](../evidence/postman_console_xstudentid.png)).
- Output Newman có hostname `localhost:3000` ([ảnh CLI A-FR02](../evidence/newman_A-FR02_cli.png)).
- Sơ đồ generator do sinh viên tự vẽ ([`generator/diagram.png`](../generator/diagram.png), nguồn `.drawio`).

## 3. Kết quả theo API

Nguồn số liệu: [`testcases/HW06_TestCases.xlsx`](../testcases/HW06_TestCases.xlsx), sinh tự động bằng `scripts/build_excel.py` từ `testcases/*.md` và `reports/newman_*.json`.

| API | TC AI sinh (D / S / SEC / SC) | VALID / INCOMPLETE / INVALID | TC sau audit | TC tự thêm | Đã chạy | Pass | Fail | Bug |
|---|---|---|---|---|---|---|---|---|
| A-FR02 Login | 63 (24 / 12 / 16 / 11) | 27 / 18 / 18 | 49 | 8 | 57 | 41 | 16 | 5 |
| B-FR09 Coupon | 51 (22 / 9 / 13 / 7) | 42 / 2 / 7 | 44 | 6 | 50 | 27 | 23 | 6 |
| C-FR16 Import | 48 (24 / 8 / 9 / 7) | 40 / 3 / 5 | 44 | 6 | 50 | 25 | 25 | 7 |
| **Tổng** | **162** | **109 / 23 / 30** | **137** | **20** | **157** | **93** | **64** | **17** |

Ngoài ra, folder data-driven `A-FR02-DD` chạy 9 dòng CSV bằng Newman `-d`: 9 iteration, 7 Pass, 2 Fail (BUG-01). Tổng số bug theo API là 18, lớn hơn 17, vì BUG-17 dùng chung cho FR-09 và FR-16.

### 3.1 A — FR-02 Login (`POST /api/login`)

- **Sinh:** 63 TC. Mỗi tham số `email`, `password` được phân hoạch đủ lớp: hợp lệ, chưa đăng ký, sai định dạng, rỗng, thiếu, sai kiểu, khác hoa/thường, khoảng trắng, rất dài. Máy trạng thái khóa được phủ đủ (0 → 3 lần sai, biên 29 s / 31 s, đăng nhập đúng thì bộ đếm về 0). Bảo mật: SEC-01, SEC-05, không lộ nguyên nhân, brute force. Schema của 200 / 401 / 403.
- **Audit:** VALID chỉ 43%. Kiểu lỗi AI:
  - kỳ vọng hai nghĩa ("400 / 401"): 12 TC;
  - tự đặt yêu cầu ngoài đặc tả (RFC 254, ngưỡng ms, `exp`, `X-Powered-By`): 10 TC;
  - áp luật mật khẩu đăng ký FR-01 cho đăng nhập: 2 TC;
  - gọi API của FR khác để kiểm: 3 TC;
  - trùng lặp: 4 TC;
  - oracle không kiểm được: 2 TC;
  - kỳ vọng theo mã thay vì theo đặc tả: 1 TC.
- **Tự thêm (8):**
  - E-01 leo quyền qua trường `role` (mass assignment);
  - E-02 reset bộ đếm khóa qua mass assignment;
  - E-03, E-04 vượt khóa bằng biến thể hoa/thường và khoảng trắng của email;
  - E-05 JWT không chứa dữ liệu nhạy cảm;
  - E-06 mật khẩu Unicode;
  - E-07 sai `Content-Type`;
  - E-08 null byte trong email.

  AI bỏ sót các TC này vì mỗi lượt chỉ xét một kỹ thuật, nên không ghép State × Security. AI cũng không xét trường thừa và kiểu nội dung của request. E-07 tìm ra **BUG-05** (stack trace, 500), bug chỉ TC tự thêm phát hiện.
- **Chạy:** 57 TC, 41 Pass, 16 Fail ([`reports/newman_A-FR02.html`](../reports/newman_A-FR02.html)).
- **Bug:**
  - BUG-01 trả `password` dạng rõ (#121);
  - BUG-02 mỗi lần sai cộng 2 (#90);
  - BUG-03 khóa 180 s (#91);
  - BUG-04 lộ tài khoản có thật qua 403 (**#133** mới);
  - BUG-05 JSON hỏng trả stack trace (**#134** mới).

### 3.2 B — FR-09 Coupon (`POST /api/apply-coupon`, `POST /api/coupon-usage`)

- **Sinh:** 51 TC theo 5 điều kiện C1–C5 của SRS: mã tồn tại và đang hoạt động, còn hạn, tổng ≥ min (biên = min), JWT, số lượt dùng. Phủ hai loại mã `percent` và `fixed`, IDOR qua `user_id`, `coupon-usage`.
- **Audit:** VALID 82%. Prompt FR-09 đã đưa các bài học từ audit FR-02 vào ("mỗi kỳ vọng một mã", "không thêm yêu cầu ngoài đặc tả"). Lỗi còn lại chủ yếu là giả định ngầm:
  - AI tự lập bảng mã status khi đặc tả không cho mã: một quyết định áp lên 26 TC, sửa thành lớp `4xx` (O1c);
  - giả định ngoài đặc tả: 5 TC;
  - không nhận ra mâu thuẫn giữa SRS C3 và API spec 5.1: 1 TC;
  - lấy schema từ mã: 1 TC;
  - trùng lặp: 1 TC.
- **Tự thêm (6):**
  - E-01 `percent` 100%;
  - E-02 đúng ngày hết hạn;
  - E-03 min = 0;
  - E-04 C5 tính theo từng mã;
  - E-05 ghi lượt cho mã đã xóa;
  - E-06 token của user đã xóa.

  E-05 cùng các biến thể khác tìm ra **BUG-10**: `coupon-usage` ghi lượt cho mã bất kỳ.
- **Chạy:** 50 TC, 27 Pass, 23 Fail ([`reports/newman_B-FR09.html`](../reports/newman_B-FR09.html)).
- **Bug:**
  - BUG-06 công thức `percent` sai (#96);
  - BUG-07 C3 dùng `>` thay vì `>=` (#97);
  - BUG-08 không kiểm JWT (#98);
  - BUG-09 IDOR qua `user_id` (#99);
  - BUG-10 (**#135** mới);
  - BUG-17 token sai trả 403 (**#137** mới).

### 3.3 C — FR-16 Import (`POST /api/admin/import-products`)

- **Sinh:** 48 TC.
  - Ràng buộc theo dòng: `name` không rỗng, ≤ 255; `price` dương; `category_id` tồn tại.
  - Tính nguyên tử: dòng lỗi ở đầu / giữa / cuối → rollback, kiểm DB trước và sau bằng `GET /api/products`.
  - SEC-02 / SEC-03: không token, user thường.
  - SEC-04 / SEC-05; schema báo cáo import.
- **Audit:** VALID 83%. Lỗi chính:
  - AI chọn mã 400 cho tình huống đặc tả chỉ mô tả bằng kết quả (rollback, báo cáo). Một quyết định áp lên 20 TC, được thay bằng oracle DB / `inserted` / `errors` (O1i);
  - mặc định `category_id = 1` lấy từ mã;
  - suy luận ngoài đặc tả: 3 TC;
  - áp yêu cầu UI cho API: 2 TC;
  - schema có trường bắt buộc không có trong đặc tả.
- **Tự thêm (6):**
  - E-01 danh mục đã xóa;
  - E-02 ghi đè sản phẩm qua `id`;
  - E-03 255 ký tự tiếng Việt;
  - E-04 rollback lô 501 dòng;
  - E-05 phần tử `null`;
  - E-06 `category_id` = 0.

  E-05 tìm ra **BUG-16**: 500 kèm stack trace, các dòng trước vẫn được thêm.
- **Chạy:** 50 TC, 25 Pass, 25 Fail ([`reports/newman_C-FR16.html`](../reports/newman_C-FR16.html); JSON nén gzip vì 86 MB).
- **Bug:**
  - BUG-11 không rollback (#102);
  - BUG-12 không kiểm `price` (#103);
  - BUG-13 user thường import được (#107);
  - BUG-14 `category_id` không kiểm (#108);
  - BUG-15 tên 256 ký tự (#109);
  - BUG-16 (**#136** mới);
  - BUG-17.

### 3.4 Bug

Có 17 bug: **5 mới** (#133–#137) và **12 đã có issue** (bình luận HW06 kèm ảnh vào #90, #91, #96–#99, #102, #103, #107–#109, #121).
- Theo severity: 3 Critical (BUG-08, BUG-09, BUG-13), 6 High, 6 Medium, 2 Low.
- Chi tiết, bước tái hiện, response thực tế và ảnh: [`docs/Bug_Report.md`](Bug_Report.md).
- Ảnh trang Issues: [`evidence/bugs/issues_hw06.png`](../evidence/bugs/issues_hw06.png).

## 4. Tính năng Postman

16 tính năng, chi tiết và ảnh trong [`docs/Postman_Features.md`](Postman_Features.md):
- workspace; collection có folder và sub-folder; collection variables (thư viện script, JSON Schema); environment (`local`, `ci`, `mock`);
- pre-request script cấp collection (`X-Student-Id`) và cấp request (`pm.sendRequest` dựng trạng thái); test script (Chai, `jsonSchema`); biến động; Console;
- data-driven CSV (Newman `-d`); Example; **Mock server**; **Monitor** (15/15 Pass trên cloud); Collection Runner; Newman htmlextra; export JSON.

**Giới hạn đã gặp:**
- Secret Scanner của Postman chặn import collection có chuỗi giống JWT. Đã đổi sang `badToken` dựng trong script.
- Postman Free khóa data file trong Runner, nên chạy data-driven bằng Newman.
- Monitor chạy trên cloud, không gọi được `localhost`, nên monitor chạy vào mock server. Mock trả các Example viết theo đặc tả.

## 5. CI/CD

Chi tiết trong [`docs/CI_CD_Report.md`](CI_CD_Report.md).

**Pipeline** [`.github/workflows/api-tests.yml`](../.github/workflows/api-tests.yml), chạy trên mỗi lần push:
1. clone SUT ở commit `85af3ba`;
2. khởi động backend;
3. Newman chạy folder **Regression** (30 TC: 10 mỗi API, chọn TC Pass ổn định, nhanh, phủ đủ 4 kỹ thuật);
4. upload artifact HTML + JUnit.

**Hai commit mẫu:**
- ✅ [`4477534`](https://github.com/Gaaus56/software-testing-2026-HW06/commit/4477534): run [#48219062947](https://github.com/Gaaus56/software-testing-2026-HW06/actions/runs/48219062947), 30 TC, 92/92 assertion.
- ❌ [`bb3e59b`](https://github.com/Gaaus56/software-testing-2026-HW06/commit/bb3e59b): run [#48219169371](https://github.com/Gaaus56/software-testing-2026-HW06/actions/runs/48219169371). Thêm đúng 1 TC (A-FR02-D-01, BUG-01), **1 assertion Fail**.
- Sau đó [`567d462`](https://github.com/Gaaus56/software-testing-2026-HW06/commit/567d462) bỏ TC minh họa, pipeline xanh trở lại.

## 6. AI-driven API test generator (Agent Skill)

| Thành phần | File |
|---|---|
| Sơ đồ (tự vẽ, draw.io) | [`generator/diagram.png`](../generator/diagram.png), [`generator/diagram.drawio`](../generator/diagram.drawio) |
| Pseudocode (theo đúng các khối của sơ đồ) | [`generator/pseudocode.md`](../generator/pseudocode.md) |
| Agent Skill | [`.claude/skills/api-test-generator/SKILL.md`](../.claude/skills/api-test-generator/SKILL.md), công cụ [`apigen.py`](../.claude/skills/api-test-generator/scripts/apigen.py) |
| Video demo | [YouTube](https://youtu.be/6XLXPMBWsFI) |

**Thiết kế:**
- 8 bước, trong đó có 3 cổng người duyệt:
  - cổng 1: chốt quy ước oracle;
  - cổng 2: duyệt nhãn audit;
  - cổng 3: đủ ít nhất 5 TC bổ sung.
- Vòng lặp `apigen check` tối đa 3 lần quay về bước sinh.
- Bước phân loại: TC sai thì quay về audit.

Mỗi khối thiết kế xuất phát từ một lỗi AI đã gặp khi làm tay 3 API:
- **Sinh 4 lượt riêng** vì một lượt chung làm AI bỏ nhóm.
- **`apigen check` tất định** bắt các lỗi ở mục 3: kỳ vọng hai nghĩa, ngoài phạm vi, thiếu độ phủ, thiếu lý do.
- **Cổng 1** vì đặc tả bỏ ngỏ mã lỗi, AI tự chọn rồi áp lên hàng chục TC.
- **Bước mở rộng** có danh sách gợi ý State × Security, mass assignment, Content-Type, vì đó là chỗ AI bỏ sót ở cả 3 API.

**Kiểm chứng:**
- Ví dụ `example_tcs.json` (login): 19/19 assertion Pass.
- **Demo trong video**, trên API mới FR-07 giỏ hàng (`POST /api/cart`, đọc lại bằng `GET /api/cart`). Kết quả trong [`generator/runs/X-FR07/`](../generator/runs/X-FR07/summary.md):
  - AI sinh 55 TC; `apigen check` cho 0 lỗi, độ phủ 36/36 sau 1 vòng;
  - audit: 50 VALID / 3 INCOMPLETE / 2 INVALID;
  - tự thêm 5 TC;
  - Newman chạy 58 TC: 21 Pass, 37 Fail, gom thành 6 bug. Các bug gồm: không kiểm đầu vào; không gộp dòng cùng sản phẩm; giá lấy từ client; lưu trường thừa; token sai trả 403; JSON hỏng lộ stack trace.
  - 3 TC tự thêm Fail (E-03, E-04, E-05). Đây là biến thể mới của BUG-C1 và BUG-C3 (không gửi `price`, body là mảng, `id` là chuỗi số).

## 7. OpenAPI (tùy chọn)

[`spec/openapi.yaml`](../spec/openapi.yaml): AI chuyển 4 endpoint của đặc tả (commit `[spec][gen]`), sau đó audit đối chiếu SRS (commit `[spec][audit]`).
- Bản AI chỉ có mã 200, kiểu tiền là `integer`, thiếu `coupon-usage`, thiếu bảo mật cho `apply-coupon`.
- Audit có 14 phát hiện. Sau audit: 5 endpoint, 17 mã phản hồi, 13 schema; mỗi phần có `x-source` và `x-known-issues`.
- Cả hai bản đều qua `openapi-spec-validator`.
- Chi tiết: [`docs/OpenAPI_Audit.md`](OpenAPI_Audit.md).

## 8. Giới hạn

- **Đếm Pass / Fail:** đơn vị là TC (request). Một TC có nhiều assertion; TC Fail khi có ít nhất 1 assertion Fail. Newman JSON đếm trùng lượt chạy khi test script dùng `pm.sendRequest`, nên `build_excel.py` gom theo mã TC trong tên request (DD-FR02 gom theo iteration).
- **FR-02:** các TC biên thời gian khóa (29 s / 31 s) làm lần chạy A kéo dài; không đưa vào Regression.
- **FR-09:** `coupon-usage` không có trong `api_specification.md`, nên oracle dựa vào SRS C5. `is_active = 0` không đạt được qua API (không có endpoint), nên dùng "mã đã xóa" làm trường hợp tương đương.
- **FR-16:** response của request import không còn trong Newman JSON (bị request đếm DB ghi đè), nên cột "Thực tế" của bug report lấy từ lần tái hiện bằng `curl`.
- **SUT:** chạy trên máy cá nhân. Mọi TC tự tạo tài khoản và dữ liệu riêng (`{{ts}}`), nên thứ tự chạy không ảnh hưởng kết quả.

## 9. Tài liệu liên quan

- AI: [`ai/AI_Audit_Report.md`](../ai/AI_Audit_Report.md), [`ai/AI_Critique.md`](../ai/AI_Critique.md), [AI-03](../ai/forms/AI-03_Disclosure_Form.md), [AI-04](../ai/forms/AI-04_Reflective_Statement.md).
- Tự chấm và test summary: [`README.md`](../README.md).
