# Summary — X-FR07: FR-07 Giỏ hàng (`POST /api/cart`, đọc lại bằng `GET /api/cart`)

- SUT: `http://localhost:3000`, header `X-Student-Id: 23120017`. Ngày chạy: 2026-12-09.
- Đặc tả: `api_specification.md` mục 4 (4.1, 4.2); README FR-07 (FR-06, FR-08 dẫn chiếu); SEC-02, SEC-03, SEC-05.
- Chuẩn bị dữ liệu chỉ dùng `POST /api/register`, `POST /api/login`; mỗi TC có tài khoản riêng (`cart.<role>.{{ts}}@eshop.test`).
- File: [spec_digest.md](spec_digest.md) · [tcs.json](tcs.json) · [check_report.md](check_report.md) · [tcs.md](tcs.md) · [collection.json](collection.json) · [newman.html](newman.html)

## 1. Số liệu

| Chỉ số | Giá trị | Nguồn |
|---|---|---|
| TC AI sinh (4 lượt) | **55** (Domain 22, State 12, Security 15, Schema 6) | `check_report.md` |
| Độ phủ lớp / chuyển trạng thái / SEC / schema | **36/36** | `check_report.md` |
| Vòng kiểm tự động đến 0 lỗi | 1 | bước 3 |
| Nhãn audit | VALID 50 · INCOMPLETE 3 · INVALID 2 | `tcs.json` |
| Sau audit (VALID + bản sửa `r`) | **53** | |
| TC tự thêm (nhóm E) | **5** | Cổng 3 |
| Chạy (Newman) | **58** TC · 202 request · 259 assertion | `newman.html` |
| Pass / Fail | **21 / 37** (66 assertion fail) | `newman.html` |

TC Fail theo nhóm: Domain 18/21 · State 7/12 · Security 7/15 · Schema 2/5 · Extend 3/5.

## 2. Quyết định ở các cổng

| Cổng | Quyết định | Ai quyết |
|---|---|---|
| 1 | Không token / token sai → 401; đầu vào sai (kể cả sản phẩm không tồn tại) → 400, giỏ không đổi; thành công → 200, cùng sản phẩm thì tăng quantity; giá lấy từ hệ thống; giỏ tách theo user; giới hạn trên quantity không làm oracle | Người duyệt (sửa đề xuất 404 → 400 của AI) |
| 1 | G6, G8–G11 (thiếu quantity → 400, Content-Type sai → 4xx, dạng GET, body lỗi `{error}`, trường thừa bị bỏ qua) | AI đề xuất, người duyệt không phản đối |
| 2 | INVALID: SC-01 (trùng S-01), D-21 (chỉ kiểm 200, trùng S-11) · INCOMPLETE: D-20 → D-20r (thêm đọc lại) | AI đề xuất, người duyệt đồng ý |
| 2 | INCOMPLETE: SC-02 → SC-02r, SC-06 → SC-06r (chỉ kiểm `id`, `name`, `price`, `quantity`) | Người duyệt |
| 2 | Ngoại lệ "D-xx INVALID vì giới hạn quantity": không có TC nào kiểm giới hạn tối đa → không đổi TC nào | Người duyệt (sau khi AI hỏi lại) |
| 3 | Chọn ứng viên 1, 2, 3, 5, 7 → E-01…E-05 | Người duyệt |

## 3. Phân loại TC Fail

Đã đối chiếu từng TC Fail với căn cứ trong `basis`: **không có lỗi TC / lỗi script** (chạy thử ở bước 4 và chạy cuối cho cùng kết quả; các bước chuẩn bị đều đúng status). Cả 37 TC Fail là **bug SUT ứng viên**, gom thành 6 bug:

| Bug | Mô tả | TC Fail | Tái hiện | Mong đợi (đặc tả) | Thực tế |
|---|---|---|---|---|---|
| **BUG-C1** | `POST /api/cart` không kiểm tra đầu vào; request sai vẫn ghi vào giỏ | D-03…D-16, D-18, D-19, SEC-11, SEC-12, SC-04, S-06, S-07, S-08, E-04, E-05 (24) | Đăng nhập → `POST /api/cart {"id":1,"quantity":0}` → `GET /api/cart` | 400 `{error}`, giỏ không đổi (FR-06 số lượng ≥ 1; Cổng 1) | 200 `{"message":"Added to cart"}`; dòng quantity 0 / −1 / id 99999 / `"abc"` / mảng xuất hiện trong giỏ |
| **BUG-C2** | Không gộp dòng khi thêm cùng sản phẩm | S-03, S-04, S-12 (3) | `POST {"id":1,"quantity":2}` rồi `POST {"id":1,"quantity":3}` → `GET` | 1 dòng, quantity 5 (FR-07) | 2 dòng (quantity 2 và 3) |
| **BUG-C3** | Giá trong giỏ lấy từ client | D-22, S-11, E-03 (3) | `POST {"id":1,"price":1,"quantity":1}` → `GET` | `price` = 30000000 (giá hệ thống; FR-08, Cổng 1) | `price` = 1 (D-22: −100; E-03 không gửi price → dòng không có price) |
| **BUG-C4** | Lưu nguyên body, kể cả trường thừa | SEC-10 (1) | `POST {..., "user_id":1}` → `GET` | Trường thừa bị bỏ qua (G11) | Dòng giỏ chứa `"user_id":1` |
| **BUG-C5** | Token sai trả 403 thay vì 401 | SEC-02, SEC-05, SEC-07, SC-05 (4) | `GET /api/cart` với `Authorization: Bearer abc.def.ghi` | 401 (SEC-02, Cổng 1) | 403 `{"error":"Forbidden"}` (không token thì đúng 401) |
| **BUG-C6** | JSON hỏng trả trang HTML lộ stack trace | D-17, SEC-15 (2) | `POST /api/cart` body `{"id": 1, "quantity": }` | 400 `{error}`, không lộ stack / đường dẫn (O3) | 400 HTML `<pre>SyntaxError … at JSON.parse … node_modules…</pre>` |

Ghi chú: BUG-C5 phụ thuộc quy ước 401 chốt ở Cổng 1 (đặc tả chỉ nói "yêu cầu JWT hợp lệ"), mức độ thấp hơn các bug còn lại. BUG-C1 có tác động trạng thái: quantity âm / 0 và sản phẩm không tồn tại được lưu vào giỏ, có thể ảnh hưởng tổng tiền ở checkout.

Phần đạt: cô lập giỏ giữa hai user (SEC-08, SEC-09, E-01), giỏ gắn với user qua nhiều token (E-02), không token → 401 (SEC-01, SEC-03, SEC-04, SEC-06), thêm hợp lệ và thêm sản phẩm khác (D-01, D-02, S-02, S-05), Unicode tiếng Việt (D-20r), dạng dòng giỏ (SC-02r, SC-06r).

## 4. TC tự thêm (nhóm E) và lý do AI bỏ sót

| TC | Nội dung | Kết quả | why_missed |
|---|---|---|---|
| E-01 | Hai user cùng thêm id 1: không gộp chéo | Pass | Lượt State và Security tách riêng, không lượt nào kết hợp |
| E-02 | Token đăng nhập lần 2 vẫn thấy giỏ | Pass | Máy trạng thái không mô tả phiên; model coi vai trò = token |
| E-03 | Không gửi price → giá catalog | **Fail** (BUG-C3) | Model bám body mẫu 4.2 (luôn có price) |
| E-04 | Body là mảng → 400, giỏ rỗng | **Fail** (BUG-C1) | Checklist chỉ nêu sai kiểu từng trường |
| E-05 | `id: "1"` chuỗi số → 400 | **Fail** (BUG-C1) | Model chọn chuỗi rõ sai `"abc"` |

TC tự thêm không tìm ra bug mới, nhưng thêm biến thể cho BUG-C1 (body mảng, chuỗi số) và BUG-C3 (thiếu price → dòng không có giá).

## 5. Câu hỏi làm rõ (không làm oracle)

1. Giới hạn trên của `quantity` / tồn kho?
2. Giỏ có bị xóa sau checkout (FR-08)? Cần `POST /api/checkout`, ngoài endpoint được phép trong lần chạy này.
3. `name` chứa payload XSS: API phải từ chối / làm sạch, hay chỉ UI escape (SEC-04)?
4. Khóa `__proto__` trong body: kỳ vọng 400 hay bỏ qua?
5. JWT có chứa dữ liệu nhạy cảm? Kiểm cần giải mã token từ `/api/login` (ngoài phạm vi O5).
6. Token sai: 401 hay 403? (Cổng 1 chốt 401; xác nhận với người viết đặc tả.)
