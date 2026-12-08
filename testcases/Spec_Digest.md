# Spec Digest — 3 API của HW06 (Bước 1)

Tóm tắt đặc tả làm **nguồn chung** cho các lượt AI sinh test case (Bước 2). Chưa có test case trong file này.

| Nguồn | Phần dùng |
|---|---|
| `eshop-sut/api_specification.md` (v2.0, 2026-05-14) | 1.2 Đăng nhập; 5.1 Áp dụng mã giảm giá; 6 (mở đầu) API Admin; 6.3 Import sản phẩm |
| `eshop-sut/README.md` (SRS) | FR-02, FR-09, FR-16, mục 9 SEC-01…SEC-07 |
| `eshop-sut/backend/server.js`, `database.js` | Commit `85af3ba`: hành vi thật để lập bảng "đặc tả nói / mã làm" |

**Oracle:** kỳ vọng của test case lấy theo **đặc tả** (SRS + API spec). Mã chỉ dùng để biết hành vi hiện tại. Chỗ mã khác đặc tả là ứng viên bug.

Cột "Kiểm chứng" ghi kết quả gọi thật lên backend vừa khởi động (08/12/2026, header `X-Student-Id: 23120017`).

## 0. Quy ước chung

| Mục | Đặc tả | Mã (`85af3ba`) |
|---|---|---|
| Base URL | `http://localhost:3000` | Cổng 3000 |
| Body | JSON, `Content-Type: application/json` | `body-parser.json()`; JSON hỏng trả **400** (trang lỗi HTML mặc định của Express) |
| Xác thực | `Authorization: Bearer <token>` cho API có tính bảo mật (SEC-02). API Admin yêu cầu tài khoản quyền Admin (spec 6, SEC-03) | Middleware `authenticateToken`: **thiếu header → 401 `{"error":"Unauthorized"}`**; **token sai → 403 `{"error":"Forbidden"}`**. Middleware **không kiểm `role`** |
| JWT | Không nêu hạn dùng | Payload `{id, role, iat}`, **không có `exp`** (không hết hạn); khóa ký viết cứng trong mã |
| Định dạng lỗi | Không quy định | `{"error": "<thông báo>"}` |
| Header `X-Student-Id` | (Yêu cầu của đề HW06) | Backend bỏ qua header này, không ảnh hưởng kết quả |
| Dữ liệu | — | **Mỗi lần khởi động backend, DB bị xóa và seed lại** |

**Dữ liệu seed** (`database.js`):

| Loại | Dữ liệu |
|---|---|
| Tài khoản | `admin@eshop.com` / `Admin123!` (role `admin`, id 1); `test@eshop.com` / `Test1234!` (role `user`, id 2) |
| Mã giảm giá | `SAVE10` (percent 10, tối thiểu 300.000, hạn 2099-12-31, 1 lượt/người, id 1); `BIGBUY` (fixed 50.000, tối thiểu 500.000, 1 lượt, id 2); `VIP100` (fixed 100.000, tối thiểu 300.000, 2 lượt, id 3); `EXPIRED` (percent 20, tối thiểu 100.000, hạn 2020-01-01, 1 lượt, id 4). Cả 4 đều `is_active = 1` |
| Sản phẩm / danh mục | 5 sản phẩm (id 1–5), 3 danh mục (id 1–3) |

**SEC áp dụng cho 3 API** (README mục 9):

| SEC | Yêu cầu | FR-02 login | FR-09 coupon | FR-16 import |
|---|---|---|---|---|
| SEC-01 | Mật khẩu không lưu plaintext | ✔ (response login) | — | — |
| SEC-02 | API có tính bảo mật phải yêu cầu JWT hợp lệ | — (API công khai) | ✔ (C4) | ✔ |
| SEC-03 | API Admin phải kiểm `role = 'admin'` trong token | — | — | ✔ |
| SEC-04 | Dữ liệu người dùng hiển thị trên UI phải được escape | — | — | ✔ (gián tiếp: tên / mô tả sản phẩm chứa HTML được lưu và trả lại nguyên văn; escape là việc của UI) |
| SEC-05 | Parameterized query, không nối chuỗi | ✔ | ✔ | ✔ |
| SEC-06 | Không đổi `role` từ client ở API hồ sơ | — | — | — |
| SEC-07 | OTP đủ entropy, có hạn, dùng 1 lần | — | — | — |

---

## A. FR-02 Đăng nhập & khóa tài khoản — `POST /api/login`

### A.1 Request

| Mục | Giá trị |
|---|---|
| Method / URL | `POST {{baseUrl}}/api/login` |
| Header | `Content-Type: application/json`; không cần `Authorization` (API công khai) |
| Body (spec 1.2) | `{"email": "test@domain.com", "password": "Password123!"}` |

### A.2 Tham số và ràng buộc (để phân hoạch miền)

| Tham số | Ràng buộc theo đặc tả | Lớp gợi ý |
|---|---|---|
| `email` | Bắt buộc; định dạng email (FR-02: `type="email"`, validate HTML5); phải là tài khoản đã đăng ký | Hợp lệ đã đăng ký; hợp lệ chưa đăng ký; sai định dạng (thiếu `@`, thiếu domain); rỗng; thiếu trường; sai kiểu (số, null, mảng); khác hoa/thường; có khoảng trắng đầu/cuối; rất dài |
| `password` | Bắt buộc; khớp mật khẩu đã lưu | Đúng; sai; rỗng; thiếu trường; sai kiểu; khác hoa/thường; có khoảng trắng; rất dài |
| Số lần sai liên tiếp | FR-02: mỗi lần sai **+1**; **≥ 3** lần liên tiếp thì khóa | 0, 1, 2 (chưa khóa); 3 (khóa); > 3 |
| Thời gian khóa | FR-02: **30 giây** (môi trường demo) | < 30 s (vẫn khóa); ≥ 30 s (hết khóa) |

### A.3 Mã phản hồi (đặc tả chỉ nêu 200; phần còn lại là cách hiểu hợp lý)

| Tình huống | Đặc tả | Mã làm (kiểm chứng) |
|---|---|---|
| Đúng email + mật khẩu, không bị khóa | **200**, trả `token` (JWT) và `user` | 200 `{"message","token","user"}` |
| Sai email hoặc mật khẩu | Lỗi, thông báo phù hợp, **không lộ nguyên nhân** | 401 `{"error":"Invalid email or password"}` (cùng thông báo cho email không tồn tại và sai mật khẩu ✔) |
| Thiếu email / mật khẩu, body rỗng | Không quy định riêng | 401 cùng thông báo trên (không có 400 kiểm đầu vào) |
| Đang bị khóa | Lỗi, thông báo phù hợp, **không lộ chi tiết nguyên nhân** | **403** `{"error":"Tài khoản đã bị khóa. Vui lòng thử lại sau."}`, kể cả khi nhập **đúng** mật khẩu |
| JSON hỏng | — | 400 (trang HTML của Express) |

### A.4 Schema response

200 (đặc tả: "token và thông tin user"; SEC-01 suy ra **không được trả mật khẩu**):
```json
{
  "message": "string",
  "token": "string (JWT, 3 phần ngăn bởi dấu chấm)",
  "user": { "id": "integer", "name": "string", "email": "string", "role": "string (user|admin)", "...": "không có password / trường nội bộ" }
}
```
Lỗi (401 / 403): `{"error": "string"}`.

Thực tế 200 trả `user` gồm: `id, name, email, password, role, login_attempts, locked_until, reset_token, shipping_address, phone`. Tức là có **`password` dạng rõ** và các trường nội bộ (`login_attempts`, `locked_until`, `reset_token`).

### A.5 Máy trạng thái (SRS FR-02)

```
           sai (+1)            sai (+1)            sai (+1, đủ 3)
  [0 lần] ─────────► [1 lần] ─────────► [2 lần] ─────────────────► [KHÓA 30 s]
     ▲                  │                  │                           │ hết 30 s
     │ đúng (về 0)      │ đúng (về 0)      │ đúng (về 0)               ▼
     └──────────────────┴──────────────────┴────────────────────── [hết khóa] ── đúng → 200, bộ đếm về 0
                                                                       (đúng / sai trong lúc khóa → từ chối)
```

| Từ | Sự kiện | Sang (đặc tả) |
|---|---|---|
| n lần sai (n < 3) | Đăng nhập sai | n + 1; nếu n + 1 ≥ 3 thì KHÓA 30 s |
| n lần sai | Đăng nhập đúng | 0, trả 200 |
| KHÓA | Bất kỳ đăng nhập nào trước 30 s | Từ chối |
| KHÓA | Sau 30 s | Hết khóa; đăng nhập đúng được |

### A.6 SEC áp dụng

| SEC | Cách kiểm qua API |
|---|---|
| SEC-01 | Response 200 không chứa mật khẩu; mật khẩu không ở dạng plaintext |
| SEC-05 | Email / password chứa chuỗi SQL injection (`' OR 1=1 --`) phải bị từ chối như thông tin sai |
| FR-02 "không lộ nguyên nhân" | Thông báo cho email không tồn tại, sai mật khẩu, bị khóa không giúp đoán tài khoản |
| Brute force | Khóa phải kích hoạt đúng ngưỡng; JWT phải tin cậy được (không hết hạn là rủi ro) |

### A.7 Đặc tả nói / mã làm

| # | Đặc tả nói | Mã làm (`server.js`) | Kiểm chứng 08/12 | Issue đã có |
|---|---|---|---|---|
| A1 | Mỗi lần sai **+1** | `login_attempts + 2` | Sai lần 2 đã khóa | #90 |
| A2 | Khóa khi sai **≥ 3** lần | Khóa khi `newAttempts >= 3`, tức **lần sai thứ 2** | Lần 1, 2: 401; lần 3: 403 | #90 |
| A3 | Khóa **30 s** | `Date.now() + 180000`, tức **180 s** | (HW05: còn khóa sau khoảng 80 s) | #91 |
| A4 | Hết khóa thì đăng nhập lại; đăng nhập đúng thì bộ đếm về 0 | Đăng nhập đúng đặt bộ đếm về 0 ✔. Nhưng hết hạn khóa **không** xóa bộ đếm, nên lần sai tiếp theo khóa ngay | HW05 `Lockout_Reset`: 9 tài khoản còn bộ đếm sau khi hết khóa | (bình luận HW05 ở #90) |
| A5 | Không lộ chi tiết nguyên nhân | Đang khóa thì 403 với thông báo "bị khóa", **kể cả khi mật khẩu đúng**: lộ trạng thái khóa, phân biệt được tài khoản tồn tại | 403 | — |
| A6 | SEC-01: không plaintext | Response trả nguyên dòng `users`, **có `password` dạng rõ**, `reset_token`, `login_attempts` | `"password"` có trong body | #121 (Ngọc, HW05) |
| A7 | Email theo định dạng | Không kiểm định dạng; tìm `WHERE email = ?` **phân biệt hoa/thường** | `TEST@ESHOP.COM` trả 401 | — |
| A8 | SEC-05 parameterized | Dùng `?` ✔ | SQLi trả 401 ✔ | — |
| A9 | (Không nêu) hạn JWT | Token không có `exp` | payload `{id, role, iat}` | — |
| A10 | (Không nêu) email trùng | `register` không chặn trùng; login lấy dòng đầu tiên khớp email | — | — |

---

## B. FR-09 Mã giảm giá — `POST /api/apply-coupon` + `POST /api/coupon-usage`

### B.1 Request

| | `POST /api/apply-coupon` | `POST /api/coupon-usage` |
|---|---|---|
| Đặc tả | API spec 5.1 | **Không có trong `api_specification.md`**. Chỉ có trong mã: "lưu lượt dùng mã sau khi thanh toán thành công". Oracle dựa vào SRS C5 (đếm lượt dùng theo user) |
| Header | `Content-Type: application/json`. SRS **C4: phải có JWT hợp lệ** (SEC-02). Spec 5.1 không ghi header | `Authorization: Bearer <token>` |
| Body | `{"code": "SAVE10", "total_amount": 500000, "user_id": 1}` | `{"coupon_id": <id>}` |

### B.2 Tham số và ràng buộc (5 điều kiện C1–C5 của SRS, tất cả phải thỏa)

| Tham số / điều kiện | Ràng buộc theo đặc tả | Lớp gợi ý |
|---|---|---|
| `code` (C1) | Có trong CSDL **và** `is_active = 1` | Mã đúng (`SAVE10`, `BIGBUY`, `VIP100`); mã không tồn tại; rỗng; thiếu; khác hoa/thường (`save10`); khoảng trắng; chuỗi SQLi; mã đã bị admin xóa |
| Hạn dùng (C2) | Ngày hiện tại **trước** `expired_at` | Còn hạn (`2099-12-31`); hết hạn (`EXPIRED` 2020-01-01); mã tạo mới có hạn = hôm nay / hôm qua |
| `total_amount` (C3) | **≥** `min_order_amount` | < min; **= min (biên)**; min + 1; rất lớn; 0; âm; chuỗi; thiếu |
| Token (C4) | JWT hợp lệ | Có token hợp lệ; thiếu; token sai; token của user khác |
| Lượt dùng (C5) | Số lần user đã dùng < `max_uses_per_user` | 0 lượt; = max − 1; = max (hết lượt); VIP100 cho 2 lượt |
| `user_id` | Spec 5.1 có trong body; lẽ ra lấy từ token | Đúng của mình; của người khác (IDOR); không tồn tại; thiếu |
| Loại mã | `percent`: `discount = total × value / 100`; `fixed`: `discount = value`; `final = total − discount` | percent (SAVE10, EXPIRED); fixed (BIGBUY, VIP100) |
| `coupon_id` (coupon-usage) | Phải là mã vừa áp dụng thành công cho đúng user | id đúng; id không tồn tại; thiếu; id của mã đã hết lượt |

### B.3 Mã phản hồi

| Tình huống | Đặc tả | Mã làm (kiểm chứng) |
|---|---|---|
| Thỏa C1–C5 | 200, JSON có `discount_amount`, `final_amount` | 200 `{"success":true,"coupon_id","discount_amount","final_amount","message"}` |
| `code` rỗng / thiếu | Lỗi (không quy định mã) | 400 "Vui lòng nhập mã giảm giá" |
| C1 sai | Lỗi | 404 "Mã giảm giá không tồn tại hoặc đã bị vô hiệu hóa" |
| C2 sai | Lỗi | 400 "Mã giảm giá đã hết hạn" (chỉ khi C3 đã qua, xem B7) |
| C3 sai | Lỗi | 400 "Đơn hàng chưa đủ giá trị tối thiểu …" |
| C4 sai (không token) | Lỗi xác thực (401 hợp lý) | **200**: không kiểm token |
| C5 sai | Lỗi | 400 "Bạn đã sử dụng mã này n lần (đã đạt giới hạn)" (chỉ khi body có `user_id`) |
| `coupon-usage` thiếu / sai token | 401 / 403 | 401 `Unauthorized` / 403 `Forbidden` ✔ |
| `coupon-usage` id không tồn tại / thiếu | Lỗi (không được ghi lượt) | **200** "Usage recorded" |

### B.4 Schema response

`apply-coupon` 200:
```json
{ "success": true, "coupon_id": "integer", "discount_amount": "number >= 0", "final_amount": "number, = total_amount - discount_amount, >= 0", "message": "string" }
```
Lỗi: `{"error": "string"}`. `coupon-usage` 200: `{"message": "string"}`.

Ràng buộc nghiệp vụ trên số: `discount_amount` không âm; `final_amount ≤ total_amount`. Với `SAVE10` và tổng 500.000: `discount = 50.000`, `final = 450.000`.

### B.5 Máy trạng thái (vòng đời mã theo từng user)

```
 [chưa dùng] --apply OK + coupon-usage--> [dùng 1 lần] --...--> [dùng = max_uses] --apply--> từ chối (C5)
 [còn hạn] --qua expired_at--> [hết hạn] --apply--> từ chối (C2)
 [hoạt động] --is_active = 0 / admin xóa--> [không dùng được] --apply--> từ chối (C1)
```

| Từ | Sự kiện | Sang (đặc tả) |
|---|---|---|
| Đã dùng k < max | apply + coupon-usage | k + 1 |
| Đã dùng = max | apply | Từ chối (C5) |
| Mã tồn tại | Admin `DELETE /api/admin/coupons/:id` | Apply bị từ chối (C1) |
| Mã mới tạo (`POST /api/admin/coupons`, FR-17) | apply | Áp dụng được nếu thỏa C2–C5 |

Không có API nào đặt `is_active = 0`. Trạng thái "tắt" chỉ đạt được bằng cách sửa DB, hoặc xem "đã xóa" là trường hợp tương đương.

### B.6 SEC áp dụng

| SEC | Cách kiểm qua API |
|---|---|
| SEC-02 / C4 | apply-coupon không có token / token sai phải bị từ chối; coupon-usage cũng vậy |
| IDOR | `user_id` trong body là của user khác: không được dùng để đọc / ghi lượt của người khác |
| SEC-05 | `code` chứa SQLi phải bị coi là mã không tồn tại |
| Toàn vẹn | coupon-usage không được ghi lượt cho mã không tồn tại, mã chưa áp dụng, hay vượt `max_uses_per_user` |

### B.7 Đặc tả nói / mã làm

| # | Đặc tả nói | Mã làm (`server.js`) | Kiểm chứng 08/12 | Issue đã có |
|---|---|---|---|---|
| B1 | C4: phải có JWT hợp lệ | `apply-coupon` **không** có `authenticateToken` | Không token vẫn 200 | #98 |
| B2 | C3: tổng **≥** min | `if (total_amount > coupon.min_order_amount)` | `VIP100`, tổng = 300.000 (= min) trả **400** | #97 |
| B3 | percent: `total × value / 100` | `Math.floor(total * (1 - value))` | `SAVE10`, 500.000: `discount_amount = -4.500.000`, `final_amount = 5.000.000` | #96 |
| B4 | C5 kiểm lượt dùng của **user đăng nhập** | Lấy `user_id` **từ body**; **không gửi `user_id` thì bỏ qua C5** | `VIP100` đã dùng 3 lần: có `user_id` thì 400, bỏ `user_id` thì **200** | #99 |
| B5 | C3 dùng tổng đơn hàng thật | Dùng `total_amount` client gửi | Tổng 50.000 cho giỏ ≥ 4 triệu vẫn được tính theo 50.000 | #100 |
| B6 | Thiếu `total_amount` là lỗi đầu vào | `undefined > min` là false nên trả thông báo "chưa đủ giá trị tối thiểu" | 400 thông báo sai nguyên nhân | — |
| B7 | Đặc tả không nêu thứ tự kiểm | C1 → C3 → C2 → C5. Mã hết hạn + tổng < min trả thông báo **C3**, không phải "hết hạn" | `EXPIRED`, 50.000: "chưa đủ giá trị tối thiểu" | — |
| B8 | coupon-usage chỉ ghi khi áp mã hợp lệ (suy từ C5) | `INSERT` thẳng, không kiểm mã tồn tại, đã áp dụng hay đã hết lượt | `coupon_id = 9999` → 200; thiếu `coupon_id` → 200 (ghi `NULL`) | — |
| B9 | `code` phân biệt hoa/thường? (không nêu) | `WHERE code = ?` phân biệt hoa/thường | `vip100` → 404 | — |
| B10 | SEC-05 | Parameterized ✔ | — | — |
| B11 | API spec không có coupon-usage | Endpoint tồn tại, dùng được | — | — |
| B12 | `final_amount = total − discount` không âm (suy từ nghiệp vụ) | Mã fixed không chặn `discount > total`. Với mã seed thì min ≥ giá trị nên không xảy ra; mã do admin tạo (FR-17) với min nhỏ thì thành tiền âm | (cần tạo mã bằng `POST /api/admin/coupons`) | #101 |

---

## C. FR-16 Import sản phẩm — `POST /api/admin/import-products`

### C.1 Request

| Mục | Giá trị |
|---|---|
| Method / URL | `POST {{baseUrl}}/api/admin/import-products` |
| Header | `Content-Type: application/json`; `Authorization: Bearer <token admin>` (spec 6: "tất cả API dưới đây yêu cầu … tài khoản phải có quyền Admin") |
| Body (spec 6.3) | `{"products": [{"name": "SP 1", "price": 10000, "description": "Mô tả 1", "imageUrl": "", "category_id": 1}]}`. Web Admin tự chuyển file CSV thành mảng JSON này; API nhận JSON |

Các ràng buộc **ở mức file CSV** của SRS (đuôi `.csv`, dòng header `name,price,description,imageUrl,category_id`, RFC 4180 dấu phẩy trong nháy kép) do trang Web Admin xử lý trước khi gọi API. Qua API chỉ kiểm được **ràng buộc theo dòng** và **rollback**. Những ràng buộc file đã báo ở HW02/HW04 (#104, #105, #106), nên ngoài phạm vi API.

### C.2 Tham số và ràng buộc

| Tham số | Ràng buộc theo đặc tả | Lớp gợi ý |
|---|---|---|
| `products` | Mảng các dòng sản phẩm; không rỗng (suy từ "báo cáo bao nhiêu dòng thành công") | Mảng 1 dòng; nhiều dòng; mảng rỗng; không phải mảng (object, chuỗi, null); thiếu trường; mảng rất lớn |
| `name` | **Không được rỗng** (SRS); ≤ 255 ký tự (FR-15 dùng chung bảng `products`) | Có; rỗng `""`; thiếu; chỉ khoảng trắng; 255 / 256 ký tự; có HTML / ký tự đặc biệt; trùng tên sản phẩm có sẵn |
| `price` | **Số dương** (SRS) | > 0 (1, 10000); **0**; **âm**; thập phân; chuỗi số `"100"`; chuỗi chữ `"abc"`; thiếu; null; rất lớn |
| `description`, `imageUrl` | Không ràng buộc riêng | Có; rỗng; thiếu; HTML |
| `category_id` | Danh mục tồn tại (suy từ FR-14 / FR-15) | 1–3 (có); 999 (không có); thiếu; 0; âm; chuỗi |
| Token | Admin (SEC-02, SEC-03) | Admin; **user thường**; thiếu; sai; token admin của tài khoản đã bị xóa |
| Tính nguyên tử | **Có lỗi ở bất kỳ dòng nào → rollback toàn bộ** (all-or-nothing) | Tất cả đúng; 1 dòng lỗi ở đầu / giữa / cuối; tất cả lỗi |

### C.3 Mã phản hồi

| Tình huống | Đặc tả | Mã làm (kiểm chứng) |
|---|---|---|
| Admin, mọi dòng hợp lệ | Thành công; báo số dòng thành công | 200 `{"message":"Import hoàn tất: n/n …","inserted":n,"errors":[]}` |
| Có dòng lỗi | **Rollback**, báo rõ số dòng lỗi và lý do; không thêm gì | **200**, các dòng đúng **vẫn được thêm**, `errors` chỉ liệt kê dòng thiếu tên |
| `products` rỗng / không phải mảng | Lỗi | 400 "Không có dữ liệu để import" ✔ |
| Thiếu token | 401 (SEC-02) | 401 `Unauthorized` ✔ |
| Token sai | 401 / 403 | 403 `Forbidden` |
| **Token user thường** | **403** (SEC-03) | **200, import thành công** |

### C.4 Schema response

200:
```json
{ "message": "string", "inserted": "integer >= 0", "errors": ["string, dạng 'Hàng <n>: <lý do>'"] }
```
Đặc tả SRS: báo cáo **bao nhiêu dòng thành công, bao nhiêu dòng lỗi và lý do**. Khi có lỗi phải rollback, nên `inserted` phải là 0. Lỗi: `{"error": "string"}`.

Số hàng trong thông báo lỗi là `index + 2` (đếm như file CSV có dòng header). Ví dụ phần tử thứ 2 của mảng được báo là "Hàng 3".

### C.5 Máy trạng thái (trạng thái của bảng `products` quanh một lần import)

```
 [DB có N sản phẩm] --import k dòng, tất cả hợp lệ--> [DB có N + k]
 [DB có N sản phẩm] --import có ≥ 1 dòng lỗi-------> [DB vẫn N] (rollback)
 [DB có N] --import bởi user thường / không token--> [DB vẫn N] (từ chối)
```

Kiểm bằng `GET /api/products` **trước và sau** mỗi lần import (đếm số dòng, tìm tên vừa import).

### C.6 SEC áp dụng

| SEC | Cách kiểm qua API |
|---|---|
| SEC-02 | Không token / token sai → từ chối, DB không đổi |
| SEC-03 | Token user thường (`test@eshop.com`) → **403**, DB không đổi |
| SEC-04 | `name` / `description` chứa `<script>` được lưu và trả nguyên văn qua `GET /api/products`. Escape là trách nhiệm của UI; ghi nhận để TC FR-05 / UI dùng |
| SEC-05 | `name` chứa `'); DROP TABLE products; --` được lưu như chuỗi, bảng không bị ảnh hưởng (mã dùng prepared statement) |

### C.7 Đặc tả nói / mã làm

| # | Đặc tả nói | Mã làm (`server.js`) | Kiểm chứng 08/12 | Issue đã có |
|---|---|---|---|---|
| C1 | Chỉ Admin (spec 6, SEC-03) | Chỉ `authenticateToken`, **không kiểm `role`** | Token `test@eshop.com` import thành công (200, `inserted: 1`) | #107 |
| C2 | Lỗi ở bất kỳ dòng nào → **rollback** | Không có transaction; dòng đúng vẫn `INSERT` | 4 dòng (1 thiếu tên): `inserted: 3`, DB tăng 3 | #102 |
| C3 | `price` phải là **số dương** | Không kiểm `price` | `price: -5` và `price: "abc"` được lưu (DB có giá `-5`, `"abc"`) | #103 |
| C4 | Báo rõ lý do từng dòng lỗi | Chỉ báo lỗi thiếu tên; giá sai không bị coi là lỗi | `errors` chỉ có "Hàng 3: Thiếu tên sản phẩm" | #103 |
| C5 | `category_id` hợp lệ (suy luận) | `category_id || 1`, không kiểm tồn tại | `category_id: 999` → 200 | #108 |
| C6 | `name` ≤ 255 (FR-15) | Không kiểm độ dài | (HW04: 256 ký tự được import) | #109 |
| C7 | Có lỗi thì không nên trả 200 thành công | Luôn 200 khi mảng không rỗng | 200 "Import hoàn tất: 3/4" | #102 |
| C8 | Token sai (SEC-02) | 403 `Forbidden` (không phải 401) | 403 | — |
| C9 | SEC-05 | Prepared statement ✔ | — | — |
