# A-FR02 — Test case `POST /api/login` (Đăng nhập & khóa tài khoản)

- **Nguồn:** [Spec_Digest.md](Spec_Digest.md) mục A (API spec 1.2, SRS FR-02, FR-01 về định dạng email / mật khẩu, SEC-01, SEC-05).
- **Oracle:** kỳ vọng theo **đặc tả**, không theo mã hiện tại.
- **Trạng thái file:** bản do AI (Claude Code) sinh, chưa audit. Nhãn audit sẽ thêm ở Bước 3.

**Quy ước chung cho mọi TC:**

| Mục | Giá trị |
|---|---|
| Request | `POST {{baseUrl}}/api/login`, header `Content-Type: application/json`, `X-Student-Id: 23120017` (pre-request script) |
| Tài khoản | `test@eshop.com` / `Test1234!` (seed). TC gửi mật khẩu sai dùng **tài khoản riêng** do pre-request đăng ký (`POST /api/register`), dạng `fr02.d<xx>@eshop.test` / `Valid@123`, để bộ đếm khóa không ảnh hưởng TC khác |
| "Thành công" | 200; body có `token` (chuỗi JWT 3 phần) và `user`; `user` **không** có `password` (SEC-01) |
| "Từ chối chung" | Mã lỗi 4xx (401 cho thông tin sai; 400 chấp nhận được cho đầu vào sai định dạng / thiếu); body `{"error": "<thông báo>"}`; thông báo **không cho biết** email hay mật khẩu sai (FR-02 "không để lộ chi tiết nguyên nhân"); **không** có `token` |

## 1. Phân hoạch miền (Domain: EP + BVA)

**Lớp tương đương:**

| Tham số | Lớp hợp lệ | Lớp không hợp lệ |
|---|---|---|
| `email` | V1: định dạng đúng, đã đăng ký | I1: định dạng đúng, chưa đăng ký · I2: thiếu `@` · I3: thiếu domain / TLD · I4: rỗng · I5: thiếu trường · I6: sai kiểu (số, null) · I7: khác hoa/thường so với email đã đăng ký · I8: khoảng trắng đầu / cuối · I9: vượt độ dài tối đa (> 254 ký tự) |
| `password` | V2: đúng mật khẩu của email | I10: sai · I11: rỗng · I12: thiếu trường · I13: sai kiểu · I14: khác hoa/thường · I15: thêm khoảng trắng · I16: rất dài (1.000 ký tự) |

| ID | Kỹ thuật | Lớp / biên | Tiền điều kiện | Body request | Kỳ vọng (đặc tả) |
|---|---|---|---|---|---|
| A-FR02-D-01 | EP | V1 + V2 | Backend vừa khởi động | `{"email":"test@eshop.com","password":"Test1234!"}` | **Thành công** |
| A-FR02-D-02 | EP | V1 (admin) + V2 | — | `{"email":"admin@eshop.com","password":"Admin123!"}` | Thành công; `user.role` = `"admin"` |
| A-FR02-D-03 | EP | I1 | Email chưa đăng ký | `{"email":"nobody.fr02@eshop.test","password":"Valid@123"}` | **Từ chối chung** (401) |
| A-FR02-D-04 | EP | I2 | — | `{"email":"test.eshop.com","password":"Test1234!"}` | Từ chối chung (400 / 401) |
| A-FR02-D-05 | EP | I3 | — | `{"email":"test@","password":"Test1234!"}` | Từ chối chung (400 / 401) |
| A-FR02-D-06 | EP | I4 | — | `{"email":"","password":"Test1234!"}` | Từ chối chung (400 / 401) |
| A-FR02-D-07 | EP | I5 | — | `{"password":"Test1234!"}` | Từ chối chung (400 / 401) |
| A-FR02-D-08 | EP | I6 | — | `{"email":12345,"password":"Test1234!"}` | Từ chối chung (400 / 401); không 500 |
| A-FR02-D-09 | EP | I6 (null) | — | `{"email":null,"password":"Test1234!"}` | Từ chối chung (400 / 401); không 500 |
| A-FR02-D-10 | EP | I7 | — | `{"email":"TEST@ESHOP.COM","password":"Test1234!"}` | **Thành công** (email không phân biệt hoa/thường theo chuẩn email) |
| A-FR02-D-11 | EP | I8 | — | `{"email":"  test@eshop.com  ","password":"Test1234!"}` | Thành công (khoảng trắng đầu/cuối được cắt) hoặc từ chối chung; không 500 |
| A-FR02-D-12 | BVA | Độ dài email = 254 (biên trên hợp lệ) | Đăng ký trước tài khoản có email 254 ký tự | `{"email":"<242 ký tự a>@eshop.test","password":"Valid@123"}` | Thành công |
| A-FR02-D-13 | BVA | Độ dài email = 255 (vượt biên) | — | `{"email":"<243 ký tự a>@eshop.test","password":"Valid@123"}` | Từ chối chung (400 / 401) |
| A-FR02-D-14 | EP | V1 + I10 | Tài khoản riêng `fr02.d14@eshop.test` | `{"email":"fr02.d14@eshop.test","password":"Wrong@123"}` | Từ chối chung (401); thông báo giống D-03 |
| A-FR02-D-15 | EP | V1 + I11 | Tài khoản riêng `fr02.d15@eshop.test` | `{"email":"fr02.d15@eshop.test","password":""}` | Từ chối chung (400 / 401) |
| A-FR02-D-16 | EP | V1 + I12 | — | `{"email":"test@eshop.com"}` | Từ chối chung (400 / 401) |
| A-FR02-D-17 | EP | V1 + I13 | — | `{"email":"test@eshop.com","password":12345678}` | Từ chối chung (400 / 401); không 500 |
| A-FR02-D-18 | EP | V1 + I14 | Tài khoản riêng `fr02.d18@eshop.test` / `Valid@123` | `{"email":"fr02.d18@eshop.test","password":"valid@123"}` | Từ chối chung (401): mật khẩu phân biệt hoa/thường |
| A-FR02-D-19 | EP | V1 + I15 | Tài khoản riêng `fr02.d19@eshop.test` / `Valid@123` | `{"email":"fr02.d19@eshop.test","password":"Valid@123 "}` | Từ chối chung (401): không tự cắt khoảng trắng trong mật khẩu |
| A-FR02-D-20 | BVA | Mật khẩu 8 ký tự (biên dưới của FR-01) | Đăng ký tài khoản `fr02.d20@eshop.test` / `Abcde@1x` | `{"email":"fr02.d20@eshop.test","password":"Abcde@1x"}` | Thành công |
| A-FR02-D-21 | BVA | Mật khẩu 7 ký tự (dưới biên FR-01) | Tài khoản `fr02.d20@eshop.test` | `{"email":"fr02.d20@eshop.test","password":"Abcd@1x"}` | Từ chối chung (401) |
| A-FR02-D-22 | EP | I16 | Tài khoản riêng `fr02.d22@eshop.test` | `{"email":"fr02.d22@eshop.test","password":"<1.000 ký tự A>"}` | Từ chối chung (400 / 401); không 500, phản hồi < 2 s |
| A-FR02-D-23 | EP | Body rỗng | — | `{}` | Từ chối chung (400 / 401) |
| A-FR02-D-24 | EP | Body không phải JSON hợp lệ | — | `{bad` (raw) | 400; không 500 |

## 2. Chuyển trạng thái (State: khóa tài khoản theo SRS FR-02)

**Máy trạng thái** ([Spec_Digest.md](Spec_Digest.md) mục A.5): `S0` (0 lần sai) → `S1` → `S2` → `L` (khóa 30 s) → `U` (hết khóa). Đăng nhập đúng khi chưa khóa đưa bộ đếm về `S0`.

**Quy ước:**
- Mỗi TC dùng **một tài khoản riêng**, đăng ký ở bước 0: `POST /api/register` `{"name":"FR02 Sxx","email":"fr02.s<xx>@eshop.test","password":"Valid@123"}`.
- "Sai" là `POST /api/login` với `password: "Wrong@123"`; "Đúng" là với `password: "Valid@123"`.
- `wait(n s)` là thời gian chờ giữa hai request (Postman: `setTimeout` trong pre-request, hoặc Newman `--delay-request`).
- "Bị khóa" nghĩa là: mã 4xx, body `{"error": ...}`, **không** có `token`, thông báo phù hợp, không lộ chi tiết nguyên nhân.

| ID | Chuyển trạng thái được phủ | Chuỗi request (sau bước 0) và thời gian chờ | Kỳ vọng từng bước (đặc tả) |
|---|---|---|---|
| A-FR02-S-01 | S0 → S1 | 1. Sai | 1. 401, từ chối chung |
| A-FR02-S-02 | S0 → S1 → S2 (chưa khóa) | 1. Sai · 2. Sai · 3. Đúng | 1–2. 401 · 3. **200**, có token (2 lần sai chưa đủ để khóa) |
| A-FR02-S-03 | S2 → L (khóa ở đúng lần sai thứ 3) | 1. Sai · 2. Sai · 3. Sai | 1–2. 401 · 3. Bị khóa (hoặc 401 và từ lần kế tiếp bị khóa) |
| A-FR02-S-04 | L: đúng mật khẩu trong lúc khóa | 1–3. Sai × 3 · 4. Đúng ngay (wait 0 s) | 4. **Bị khóa**, không có token |
| A-FR02-S-05 | L: vẫn khóa ở gần biên 30 s | 1–3. Sai × 3 · wait(**29 s**) · 4. Đúng | 4. Bị khóa |
| A-FR02-S-06 | L → U: hết khóa đúng biên 30 s | 1–3. Sai × 3 · wait(**31 s**) · 4. Đúng | 4. **200**, có token |
| A-FR02-S-07 | U → S0: đăng nhập đúng sau khóa đưa bộ đếm về 0 | 1–3. Sai × 3 · wait(31 s) · 4. Đúng · 5. Sai · 6. Sai · 7. Đúng | 4. 200 · 5–6. 401 · 7. **200** (bộ đếm đã về 0 ở bước 4) |
| A-FR02-S-08 | S2 → S0: đúng ở lần thứ 3 đưa bộ đếm về 0 | 1. Sai · 2. Sai · 3. Đúng · 4. Sai · 5. Sai · 6. Đúng | 3. 200 · 4–5. 401 · 6. **200** |
| A-FR02-S-09 | L: sai thêm trong lúc khóa không làm hỏng | 1–3. Sai × 3 · 4. Sai · wait(31 s) · 5. Đúng | 4. Bị khóa · 5. 200 (khóa 30 s tính từ lúc bị khóa) |
| A-FR02-S-10 | Khóa theo từng tài khoản | 1–3. Sai × 3 với `fr02.s10a` · 4. Đúng với `fr02.s10b` (tài khoản khác) | 4. **200**: khóa của tài khoản A không ảnh hưởng tài khoản B |
| A-FR02-S-11 | "Liên tiếp": sai xen kẽ đúng không cộng dồn | 1. Sai · 2. Đúng · 3. Sai · 4. Đúng · 5. Sai · 6. Sai · 7. Đúng | Mọi bước "Đúng" đều 200; không bị khóa vì chưa có 3 lần sai **liên tiếp** |
| A-FR02-S-12 | Thông báo khi khóa không lộ nguyên nhân | 1–3. Sai × 3 · 4. Sai | 4. Thông báo "phù hợp" nhưng không xác nhận mật khẩu đúng hay sai |

## 3. Bảo mật (Security: SEC-01…07 phần áp dụng, SQL injection, brute force, không lộ nguyên nhân)

**SEC áp dụng cho `POST /api/login`** ([Spec_Digest.md](Spec_Digest.md) mục 0 và A.6): SEC-01 (mật khẩu không ở dạng plaintext), SEC-05 (parameterized query), FR-02 "không để lộ chi tiết nguyên nhân", chống brute force bằng cơ chế khóa.
- SEC-02, SEC-03 không áp dụng: đây là API công khai, không có quyền admin.
- SEC-04: dữ liệu trả về được hiển thị lại trên UI, nên chỉ kiểm phần API trả gì.
- SEC-06, SEC-07 thuộc FR-04, FR-03.

| ID | Mục tiêu | Tiền điều kiện | Request (`POST /api/login`) | Kỳ vọng (đặc tả) |
|---|---|---|---|---|
| A-FR02-SEC-01 | SEC-01: response không lộ mật khẩu | — | `{"email":"test@eshop.com","password":"Test1234!"}` | 200; `user` **không có** trường `password`; toàn bộ body không chứa chuỗi `Test1234!` |
| A-FR02-SEC-02 | SEC-01: không lộ trường nội bộ liên quan xác thực | — | Như SEC-01 | `user` không có `reset_token`, `login_attempts`, `locked_until` |
| A-FR02-SEC-03 | SEC-01: mật khẩu không lưu plaintext (kiểm gián tiếp) | Admin đăng nhập lấy token | `GET /api/admin/users` (token admin) | Không bản ghi nào có `password` bằng chuỗi gốc (ví dụ `Test1234!`); nếu có trường mật khẩu thì là hash |
| A-FR02-SEC-04 | SEC-05: SQLi bỏ qua mật khẩu ở `email` | — | `{"email":"test@eshop.com' --","password":"x"}` | Từ chối chung (401); **không** có token |
| A-FR02-SEC-05 | SEC-05: SQLi luôn đúng ở `email` | — | `{"email":"' OR '1'='1","password":"' OR '1'='1"}` | Từ chối chung; không token; không 500 |
| A-FR02-SEC-06 | SEC-05: SQLi ở `password` | — | `{"email":"test@eshop.com","password":"' OR 1=1 --"}` | Từ chối chung (401) |
| A-FR02-SEC-07 | SEC-05: SQLi UNION / lỗi cú pháp không lộ thông tin CSDL | — | `{"email":"x' UNION SELECT 1,2,3 --","password":"x"}` | 4xx; body **không** chứa `SQLITE`, `syntax`, tên bảng / cột |
| A-FR02-SEC-08 | SEC-05: kiểu dữ liệu object (NoSQL-style injection) | — | `{"email":{"$ne":null},"password":{"$ne":null}}` | Từ chối chung; không token; không 500 |
| A-FR02-SEC-09 | Không lộ nguyên nhân: email không tồn tại vs sai mật khẩu | Tài khoản riêng `fr02.sec09@eshop.test` | 1. `{"email":"nobody.sec09@eshop.test","password":"Wrong@123"}` · 2. `{"email":"fr02.sec09@eshop.test","password":"Wrong@123"}` | Hai response **cùng mã và cùng thông báo** |
| A-FR02-SEC-10 | Không lộ nguyên nhân qua thời gian phản hồi | — | Lặp 10 lần mỗi loại như SEC-09 | Chênh lệch thời gian trung bình không đủ để phân biệt (< 50 ms) |
| A-FR02-SEC-11 | Brute force: khóa kích hoạt, chặn đoán tiếp | Tài khoản riêng `fr02.sec11` | 5 lần sai liên tiếp, rồi 1 lần **đúng** | Từ lần thứ 4 trở đi bị khóa; lần đúng cuối cũng bị từ chối (đang khóa) |
| A-FR02-SEC-12 | Brute force: email chưa đăng ký không làm lộ tài khoản qua khóa | — | 5 lần sai với `ghost.sec12@eshop.test` (chưa đăng ký) | Mọi response **giống** khi sai với tài khoản có thật (không có thông báo "bị khóa" chỉ dành cho tài khoản tồn tại) |
| A-FR02-SEC-13 | Token đăng nhập dùng được cho API cần xác thực | — | 1. Login đúng lấy `token` · 2. `GET /api/users/me` với `Bearer <token>` | 2. 200, đúng user đã đăng nhập |
| A-FR02-SEC-14 | Token không cấp quyền cao hơn vai trò | Login `test@eshop.com` | `GET /api/admin/users` với token user | **403** (token user không được truy cập API admin) |
| A-FR02-SEC-15 | Header lạ / giả mạo không ảnh hưởng xác thực | — | Login sai mật khẩu kèm header `X-Forwarded-For: 127.0.0.1`, `X-Student-Id: 23120017` | Vẫn 401; header không bỏ qua được kiểm tra |
| A-FR02-SEC-16 | Không phản xạ dữ liệu người dùng trong lỗi (SEC-04 phía API) | — | `{"email":"<script>alert(1)</script>@x.com","password":"x"}` | 4xx; body lỗi **không** lặp lại nguyên chuỗi `<script>` |

## 4. Schema response (Schema: 200 / 401 / 403 / 400)

**JSON Schema dùng trong test script Postman** (`pm.response.to.have.jsonSchema(schema)`), suy từ API spec 1.2 ("trả về JWT `token` và thông tin `user`") và SEC-01:

`LOGIN_200`:
```json
{
  "type": "object",
  "required": ["token", "user"],
  "properties": {
    "message": { "type": "string" },
    "token":   { "type": "string", "pattern": "^[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+\\.[A-Za-z0-9_-]+$" },
    "user": {
      "type": "object",
      "required": ["id", "name", "email", "role"],
      "properties": {
        "id":    { "type": "integer", "minimum": 1 },
        "name":  { "type": "string" },
        "email": { "type": "string", "format": "email" },
        "role":  { "type": "string", "enum": ["user", "admin"] },
        "phone": { "type": ["string", "null"] },
        "shipping_address": { "type": ["string", "null"] }
      },
      "additionalProperties": false
    }
  },
  "additionalProperties": false
}
```

`ERROR`:
```json
{ "type": "object", "required": ["error"], "properties": { "error": { "type": "string", "minLength": 1 } }, "additionalProperties": false }
```

| ID | Response được kiểm | Request (`POST /api/login`) | Kỳ vọng (đặc tả) |
|---|---|---|---|
| A-FR02-SC-01 | 200, user thường | `{"email":"test@eshop.com","password":"Test1234!"}` | Status 200; header `Content-Type` chứa `application/json`; body khớp `LOGIN_200` |
| A-FR02-SC-02 | 200: `user` không có trường thừa | Như SC-01 | `user` chỉ gồm các trường trong `LOGIN_200`; **không** có `password`, `reset_token`, `login_attempts`, `locked_until` (`additionalProperties: false`) |
| A-FR02-SC-03 | 200: kiểu và giá trị trường | Như SC-01 | `user.id` là số nguyên ≥ 1; `user.email` = email đã gửi; `user.role` = `"user"` |
| A-FR02-SC-04 | 200, admin | `{"email":"admin@eshop.com","password":"Admin123!"}` | Khớp `LOGIN_200`; `user.role` = `"admin"` |
| A-FR02-SC-05 | 200: token là JWT hợp lệ, payload đúng | Như SC-01 | `token` có 3 phần base64url; payload (giải mã phần 2) có `id` = `user.id` và `role` = `user.role`; có `exp` (token có hạn) |
| A-FR02-SC-06 | 401: sai mật khẩu | Tài khoản riêng `fr02.sc06@eshop.test`, `{"email":"fr02.sc06@eshop.test","password":"Wrong@123"}` | Status 401; `Content-Type` JSON; body khớp `ERROR`; không có `token`, `user` |
| A-FR02-SC-07 | 401: email không tồn tại | `{"email":"nobody.sc07@eshop.test","password":"x"}` | Status 401; body khớp `ERROR`; `error` giống hệt SC-06 |
| A-FR02-SC-08 | 403: tài khoản đang khóa | Tài khoản riêng `fr02.sc08`: 3 lần sai, rồi 1 lần đúng | Response cuối: status 403; body khớp `ERROR`; không có `token` |
| A-FR02-SC-09 | 400: body không phải JSON | Raw `{bad`, `Content-Type: application/json` | Status 400; body **JSON** khớp `ERROR` (không phải trang HTML) |
| A-FR02-SC-10 | 400: thiếu trường bắt buộc | `{"email":"test@eshop.com"}` | Status 400; body khớp `ERROR` |
| A-FR02-SC-11 | Header bảo mật tối thiểu | Như SC-01 | Không có header lộ công nghệ (`X-Powered-By`) |
