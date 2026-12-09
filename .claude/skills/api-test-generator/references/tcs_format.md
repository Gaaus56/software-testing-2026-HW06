# Định dạng `tcs.json`

Một file cho một API. `apigen.py` đọc file này để kiểm (`check`), xuất bảng (`md`) và xuất Postman collection (`collection`). Ví dụ đầy đủ: [example_tcs.json](example_tcs.json).

## `meta`

| Trường | Bắt buộc | Ý nghĩa |
|---|---|---|
| `api` | ✔ | Tên API / FR, ví dụ `FR-07 Giỏ hàng` |
| `prefix` | ✔ | Tiền tố ID TC, ví dụ `X-FR07`. ID TC: `<prefix>-<D\|S\|SEC\|SC\|E>-NN`, bản sửa thêm hậu tố `r` |
| `student_id` | ✔ | Giá trị header `X-Student-Id` |
| `base_url` | | Mặc định `http://localhost:3000` (environment `baseUrl` ghi đè) |
| `source` | ✔ | Mục đặc tả đã dùng (API spec, SRS FR, SEC) |
| `endpoints` | ✔ | `[{method, path}]` thuộc API. **Bước cuối** của mọi TC phải nằm trong danh sách này |
| `setup_endpoints` | | Endpoint chỉ dùng để chuẩn bị dữ liệu ở các bước trước (ví dụ `POST /api/register`) |
| `roles` | | Vai trò đăng nhập: `{ten: {register?: {path, body}, login: {path, body, token_field}}}`. `{{ts}}` trong body được thay bằng thời điểm chạy, nên mỗi TC có tài khoản riêng |
| `params` | ✔ | `[{name, classes: [mã lớp]}]`: lớp tương đương / biên **từ spec digest**. Bộ kiểm báo lớp chưa có TC nào phủ |
| `transitions` | ✔ nếu có trạng thái | `[{id, desc}]`: chuyển trạng thái cần phủ |
| `sec_applicable` | ✔ | Mã SEC áp dụng cho API (ví dụ `SEC-02`, `SEC-05`) |
| `schemas` | ✔ | Tên schema response cần phủ; định nghĩa ở `schema_defs` |
| `schema_defs` | | `{TEN: JSON Schema}`; collection lưu thành biến `schema_TEN` |

## `tcs[]`

| Trường | Bắt buộc | Ý nghĩa |
|---|---|---|
| `id` | ✔ | Xem quy tắc ở trên. Nhóm suy ra từ ID: `D` Domain, `S` State, `SEC` Security, `SC` Schema, `E` Extend (tự thêm) |
| `group` | ✔ | Phải khớp ID |
| `technique` | | EP, BVA, State transition, SQL injection, IDOR, JSON Schema… |
| `covers` | ✔ | Mã lớp / chuyển trạng thái / SEC / schema mà TC phủ (dùng cho kiểm độ phủ) |
| `title` | ✔ | Tiêu đề ngắn |
| `basis` | ✔ | **Căn cứ của kỳ vọng** trong đặc tả (mục spec, câu SRS, mã SEC, quy ước oracle O*n*). Không có căn cứ thì không được đặt kỳ vọng |
| `steps` | ✔ | Chuỗi request. Các bước trước chạy trong pre-request (`pm.sendRequest`), **bước cuối** là request chính được kiểm |
| `needs` | | Vai trò cần đăng ký / đăng nhập trước mà request không gắn token (ví dụ TC khóa tài khoản cần tài khoản riêng) |
| `expect` | ✔ | Kỳ vọng của bước cuối (bảng dưới) |
| `expect_text` | | Diễn giải kỳ vọng bằng lời (hiện trong bảng md và mô tả request) |
| `label` | | `VALID` / `INCOMPLETE` / `INVALID`, điền ở bước audit. Trống = chưa audit |
| `audit_reason` | ✔ nếu INCOMPLETE / INVALID | Lý do gắn nhãn |
| `fix_id` | ✔ nếu INCOMPLETE | ID bản sửa (hậu tố `r`), bản sửa là một TC riêng trong `tcs` |
| `why_missed` | ✔ với nhóm Extend | Vì sao AI bỏ sót: prompt, giới hạn model, hay đặc điểm API |

### `steps[]`

| Trường | Ý nghĩa |
|---|---|
| `method`, `path` | Request |
| `auth` | `none` (không token), `bad` (token sai dạng `abc.def.ghi`), hoặc tên vai trò trong `meta.roles` |
| `body` | Object hoặc chuỗi (chuỗi dùng cho JSON hỏng). `{{ts}}` được thay |
| `headers` | Header thêm / ghi đè (ví dụ `Content-Type` khác) |
| `expect_status` | (Bước trước) status mong đợi, kiểm trong test script |

### `expect`

| Trường | Kiểm |
|---|---|
| `status` | **Một** số (`401`) hoặc một lớp có căn cứ (`"4xx"`). Danh sách `[400, 401]` bị bộ kiểm báo **KỲ_VỌNG_HAI_NGHĨA** |
| `has` / `not_has` | Đường dẫn dạng `user.id`, `items.0.quantity` có / không có trong body JSON |
| `equals` | `{đường dẫn: giá trị}` |
| `types` | `{đường dẫn: "string" \| "number" \| "array" \| "object" \| "boolean"}` |
| `schema` | Tên schema trong `meta.schema_defs` |
| `not_contains_text` | Chuỗi không được xuất hiện trong body (stack trace, lỗi SQL…) |

## Mã lỗi của `apigen.py check`

| Mã | Nghĩa | Xử lý |
|---|---|---|
| `SAI_ID`, `TRÙNG_ID`, `SAI_NHÓM`, `THIẾU_TRƯỜNG` | Cấu trúc | Sửa TC |
| `NGOÀI_PHẠM_VI` | Bước cuối không thuộc endpoint của API, hoặc bước chuẩn bị gọi endpoint không khai báo | Bỏ TC hoặc đổi cách chuẩn bị dữ liệu |
| `KỲ_VỌNG_HAI_NGHĨA`, `THIẾU_STATUS` | Oracle không kiểm được | Chốt quy ước oracle, sửa kỳ vọng |
| `CHƯA_PHỦ` | Lớp / chuyển trạng thái / SEC / schema chưa có TC | Quay lại bước sinh của nhóm tương ứng |
| `THIẾU_SỐ_LƯỢNG`, `THIẾU_NHÓM` | Dưới ngưỡng (mặc định 35 TC AI sinh) hoặc thiếu một nhóm | Sinh thêm |
| `THIẾU_BẢN_SỬA`, `THIẾU_LÝ_DO`, `THIẾU_LÝ_DO_BỎ_SÓT` | Audit / mở rộng chưa đủ | Bổ sung |
| Cảnh báo `ORACLE_YẾU`, `TRÙNG_REQUEST`, `KỲ_VỌNG_HAI_NGHĨA?` | Người duyệt xem khi audit | Quyết định VALID / INCOMPLETE / INVALID |
