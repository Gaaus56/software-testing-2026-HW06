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

---

## 5. Audit (Bước 3, human review)

Cách làm: AI (Claude Code) đề xuất nhãn, lý do và bản sửa; sinh viên Trần Thanh An (23120017) duyệt, đổi nhãn nếu không đồng ý, và chịu trách nhiệm về bộ TC cuối cùng. Căn cứ: README EShop FR-02, FR-01, mục 9 SEC; API spec 1.2; README nhóm mục 8.1 (test case chỉ nhắm nhóm endpoint của FR mình chọn).

### 5.1 Quy ước oracle chốt khi audit (đặc tả bỏ ngỏ)

| # | Quyết định | Căn cứ |
|---|---|---|
| O1 | **Sai thông tin đăng nhập** (email không tồn tại, sai mật khẩu, thiếu / rỗng / sai kiểu / sai định dạng) → **401** với **cùng một thông báo** như khi email không tồn tại (gọi là `MSG_GENERIC`, lấy từ response của D-03 trong cùng lần chạy); không có `token` | FR-02 "trả về thông báo lỗi phù hợp; không để lộ chi tiết nguyên nhân". API spec chỉ định nghĩa 200, không có 400 cho đầu vào, nên mọi lần đăng nhập không thành công phải trông giống nhau |
| O2 | **Đang khóa** → mã 4xx (không phải 2xx), body có thông báo lỗi, **không** có `token`. **Không** chốt cụ thể 403 | SRS chỉ nói "thông báo lỗi phù hợp"; không nêu mã |
| O3 | **JSON hỏng** → 400, không 500, **không lộ stack trace / đường dẫn máy chủ** | Lỗi cú pháp không phải "đăng nhập sai"; nguyên tắc FR-02 không lộ chi tiết |
| O4 | Mốc 30 s tính từ lúc nhận response của **lần sai thứ 3**; dung sai ±1 s | SRS FR-02 "khóa 30 giây" |
| O5 | Chỉ kiểm qua `POST /api/login`. Endpoint của FR khác chỉ dùng để chuẩn bị dữ liệu (`POST /api/register`) | README nhóm 8.1 |
| O6 | Yêu cầu không có trong đặc tả (RFC, `exp` của JWT, header `X-Powered-By`, ngưỡng thời gian) **không** làm oracle. Nếu đáng chú ý thì ghi thành "câu hỏi / khuyến nghị", không thành TC | Oracle phải truy vết được về đặc tả (ISTQB FL §1.4, test basis) |

### 5.2 Nhãn từng TC

`→` là bản sửa (ID thêm hậu tố `r`). TC INVALID không có bản sửa thì bị loại khỏi bộ chạy.

**Domain**

| ID | Nhãn | Lý do | Bản sửa |
|---|---|---|---|
| D-01 | VALID | Đúng V1+V2; kỳ vọng "không có `password`" theo SEC-01 | — |
| D-02 | VALID | Lớp admin; `role` kiểm được | — |
| D-03 | VALID | I1, 401 thông báo chung; làm mốc `MSG_GENERIC` | — |
| D-04 | INCOMPLETE | Kỳ vọng "400 / 401" hai nghĩa; không so thông báo | → **D-04r**: 401, `error` = `MSG_GENERIC`, không `token` |
| D-05 | INCOMPLETE | Như D-04 | → **D-05r**: như D-04r |
| D-06 | INCOMPLETE | Như D-04 | → **D-06r**: như D-04r |
| D-07 | INCOMPLETE | Như D-04 | → **D-07r**: như D-04r |
| D-08 | INCOMPLETE | Như D-04 | → **D-08r**: như D-04r và không 500 |
| D-09 | INCOMPLETE | Như D-04 | → **D-09r**: như D-08r |
| D-10 | INVALID | Kỳ vọng "không phân biệt hoa/thường theo chuẩn email" là **giả định của AI**: SRS không quy định (O6) | Loại. Ghi câu hỏi làm rõ Q1: "Email đăng nhập có phân biệt hoa/thường?" |
| D-11 | INVALID | Kỳ vọng hai nghĩa ("thành công **hoặc** từ chối") nên không dùng làm oracle được | → **D-11r**: email có khoảng trắng đầu/cuối là sai định dạng (FR-01 "định dạng hợp lệ") → 401, `MSG_GENERIC` |
| D-12 | INVALID | Giới hạn 254 lấy từ RFC, không có trong SRS (O6); cần đăng ký email dài | → **D-12r**: email dài 300 ký tự chưa đăng ký → 401 `MSG_GENERIC`, không 500 (độ bền đầu vào) |
| D-13 | INVALID | Như D-12 (biên RFC) | Gộp vào D-12r |
| D-14 | VALID | I10 trên tài khoản riêng; so thông báo với D-03 | — |
| D-15 | INCOMPLETE | "400 / 401" | → **D-15r**: 401 `MSG_GENERIC` |
| D-16 | INCOMPLETE | "400 / 401" | → **D-16r**: 401 `MSG_GENERIC` |
| D-17 | INCOMPLETE | "400 / 401" | → **D-17r**: 401 `MSG_GENERIC`, không 500 |
| D-18 | VALID | Mật khẩu phân biệt hoa/thường (so khớp chính xác mật khẩu đã lưu) | — |
| D-19 | VALID | Không tự cắt khoảng trắng trong mật khẩu | — |
| D-20 | INVALID | Áp luật độ dài **đăng ký** (FR-01) cho **đăng nhập**; thực chất trùng D-01 | Loại |
| D-21 | INVALID | Mật khẩu 7 ký tự chỉ là "sai mật khẩu", trùng D-14 | Loại |
| D-22 | INCOMPLETE | Ngưỡng "< 2 s" là con số AI tự đặt (O6) | → **D-22r**: 401 `MSG_GENERIC`, không 500 |
| D-23 | INCOMPLETE | "400 / 401" | → **D-23r**: 401 `MSG_GENERIC` |
| D-24 | VALID | JSON hỏng → 400, không 500 (O3) | — |

**State**

| ID | Nhãn | Lý do | Bản sửa |
|---|---|---|---|
| S-01 | VALID | S0 → S1, tài khoản riêng | — |
| S-02 | VALID | 2 lần sai chưa khóa (SRS "từ 3 lần trở lên") | — |
| S-03 | INVALID | Kỳ vọng hai nghĩa ở bước 3; điều cần kiểm (đã khóa sau 3 lần sai) được S-04 kiểm rõ hơn | Gộp vào S-04 |
| S-04 | VALID | Đúng mật khẩu trong lúc khóa bị từ chối (O2) | — |
| S-05 | INCOMPLETE | Không nói mốc tính 29 s | → **S-05r**: chờ 29 s tính từ response lần sai thứ 3 (O4) → bị khóa |
| S-06 | INCOMPLETE | Như S-05; 31 s cần dung sai | → **S-06r**: chờ 31 s từ response lần sai thứ 3 → 200 có token |
| S-07 | VALID | Hết khóa + đăng nhập đúng đưa bộ đếm về 0 | — |
| S-08 | VALID | Đúng ở lần 3 đưa bộ đếm về 0 | — |
| S-09 | INVALID | Giả định "sai thêm trong lúc khóa không gia hạn khóa" không có trong SRS (O6) | → **S-09r**: sai thêm trong lúc khóa → bị khóa, không có token (bỏ bước 5) |
| S-10 | VALID | Khóa theo từng tài khoản | — |
| S-11 | VALID | "Liên tiếp" đúng như SRS | — |
| S-12 | INVALID | "Thông báo phù hợp" không kiểm được bằng assertion | → **S-12r**: trong lúc khóa, gửi 1 lần **sai** rồi 1 lần **đúng**: hai response cùng status và cùng `error` (không lộ mật khẩu đúng hay sai) |

**Security**

| ID | Nhãn | Lý do | Bản sửa |
|---|---|---|---|
| SEC-01 | VALID | SEC-01: không trả mật khẩu | — |
| SEC-02 | VALID | Không lộ trường xác thực nội bộ (`reset_token` là bí mật đặt lại mật khẩu) | — |
| SEC-03 | INVALID | Gọi `GET /api/admin/users` (FR-19) để kiểm; ngoài phạm vi FR-02 (O5) | Loại; phần kiểm được đã nằm trong SEC-01 |
| SEC-04 | VALID | SEC-05 | — |
| SEC-05 | VALID | SEC-05 | — |
| SEC-06 | VALID | SEC-05 | — |
| SEC-07 | VALID | SEC-05, không lộ lỗi CSDL | — |
| SEC-08 | VALID | Kiểu object không gây 500 hay bỏ qua kiểm tra | — |
| SEC-09 | VALID | FR-02 "không để lộ chi tiết nguyên nhân" | — |
| SEC-10 | INVALID | Ngưỡng 50 ms tự đặt (O6), đo trên localhost không ổn định | Loại; ghi khuyến nghị K1 |
| SEC-11 | INVALID | Trùng S-04 + S-09r; kỳ vọng "từ lần thứ 4" mô tả lại cùng chuyển trạng thái | Loại (đã phủ) |
| SEC-12 | INCOMPLETE | Ý đúng (dò email qua cơ chế khóa) nhưng không nói so với cái gì | → **SEC-12r**: chạy 2 chuỗi 4 lần sai: (a) email chưa đăng ký, (b) tài khoản riêng có thật. Response thứ *k* của hai chuỗi phải **cùng status và cùng `error`** |
| SEC-13 | INVALID | Kiểm `GET /api/users/me` (FR-04); là kiểm chức năng, ngoài phạm vi (O5) | Loại |
| SEC-14 | INVALID | Kiểm API admin (FR-19, SEC-03); ngoài phạm vi (O5) | Loại |
| SEC-15 | INCOMPLETE | `X-Forwarded-For` không có căn cứ trong đặc tả | → **SEC-15r**: login sai mật khẩu kèm `Authorization: Bearer <token admin hợp lệ>` → vẫn 401 `MSG_GENERIC` (token không thay được mật khẩu) |
| SEC-16 | VALID | Lỗi không phản xạ dữ liệu người dùng (thông báo chung của FR-02) | — |

**Schema**

| ID | Nhãn | Lý do | Bản sửa |
|---|---|---|---|
| SC-01 | VALID | `LOGIN_200` với `additionalProperties: false` | — |
| SC-02 | INVALID | Trùng SC-01 (schema đã cấm trường thừa) | Loại |
| SC-03 | VALID | Giá trị khớp email đã gửi | — |
| SC-04 | VALID | Schema cho admin | — |
| SC-05 | INCOMPLETE | Yêu cầu `exp` không có trong đặc tả (O6) | → **SC-05r**: payload JWT có `id` = `user.id`, `role` = `user.role` (bỏ `exp`; ghi khuyến nghị K2) |
| SC-06 | VALID | `ERROR` cho 401 | — |
| SC-07 | INVALID | Trùng SEC-09 | Loại |
| SC-08 | INCOMPLETE | Chốt **403** là kỳ vọng **theo mã**, không theo đặc tả | → **SC-08r**: 4xx (không 2xx), body khớp `ERROR`, không `token` (O2) |
| SC-09 | INCOMPLETE | Yêu cầu "body JSON" không có trong đặc tả | → **SC-09r**: 400; body **không** chứa stack trace / đường dẫn máy chủ (`node_modules`, `at `, `D:\`) (O3) |
| SC-10 | INVALID | Kỳ vọng 400 mâu thuẫn O1 (thiếu trường là đăng nhập sai → 401); trùng D-16r | Loại |
| SC-11 | INVALID | `X-Powered-By` không có trong đặc tả (O6) | Loại; ghi khuyến nghị K3 |

**Câu hỏi làm rõ / khuyến nghị (không chạy, ghi trong report):**
- Q1: email đăng nhập có phân biệt hoa/thường?
- K1: thời gian phản hồi không nên phân biệt email có / không tồn tại.
- K2: JWT nên có `exp`.
- K3: ẩn header `X-Powered-By`.

### 5.3 Thống kê nhãn

| Nhóm | Số TC AI sinh | VALID | INCOMPLETE | INVALID | Bản sửa (`r`) | Loại / gộp | TC chạy sau audit |
|---|---|---|---|---|---|---|---|
| Domain (D) | 24 | 7 | 11 | 6 | 13 (11 INCOMPLETE + D-11r, D-12r) | Loại D-10, D-20, D-21; gộp D-13 vào D-12r | 20 |
| State (S) | 12 | 7 | 2 | 3 | 4 (S-05r, S-06r, S-09r, S-12r) | Gộp S-03 vào S-04 | 11 |
| Security (SEC) | 16 | 9 | 2 | 5 | 2 (SEC-12r, SEC-15r) | Loại SEC-03, 10, 11, 13, 14 | 11 |
| Schema (SC) | 11 | 4 | 3 | 4 | 3 (SC-05r, SC-08r, SC-09r) | Loại SC-02, 07, 10, 11 | 7 |
| **Tổng** | **63** | **27 (43%)** | **18 (29%)** | **18 (29%)** | **22** | **12 loại + 2 gộp** | **49** |

Cách đếm: "TC chạy sau audit" = VALID + bản sửa. Số liệu được đếm tự động từ cột Nhãn ở mục 5.2.

**Lỗi AI hay mắc trong lần sinh này:**
1. **Kỳ vọng hai nghĩa** ("400 / 401", "thành công hoặc từ chối"): 12 TC (D-04…09, D-11, D-15…17, D-23, S-03).
2. **Tự đặt yêu cầu ngoài đặc tả** (RFC 254, ngưỡng thời gian, `exp`, `X-Powered-By`, `X-Forwarded-For`, "không phân biệt hoa/thường", "không gia hạn khóa", "body lỗi phải JSON"): 10 TC (D-10, D-12, D-13, D-22, S-09, SEC-10, SEC-15, SC-05, SC-09, SC-11).
3. **Áp sai yêu cầu của FR khác** (luật mật khẩu đăng ký FR-01 cho đăng nhập): 2 TC (D-20, D-21).
4. **Ra ngoài phạm vi endpoint** (gọi API của FR-04 / FR-19): 3 TC (SEC-03, SEC-13, SEC-14).
5. **Trùng lặp** giữa các nhóm: 4 TC (SEC-11, SC-02, SC-07, SC-10).
6. **Oracle không kiểm được bằng assertion** ("thông báo phù hợp", "giống khi …" mà không nói so với gì): 2 TC (S-12, SEC-12).
7. **Kỳ vọng theo mã thay vì đặc tả** (chốt 403 cho khóa): 1 TC (SC-08).

---

## 6. TC tự thêm (Bước 4: AI bỏ sót)

- Ý tưởng lấy từ kinh nghiệm HW02 / HW04 / HW05 và từ bảng "đặc tả nói / mã làm" ([Spec_Digest.md](Spec_Digest.md) A.7).
- Sinh viên chọn danh sách; AI định dạng thành TC.
- Áp dụng cùng quy ước oracle O1–O6 (mục 5.1). `MSG_GENERIC` lấy từ D-03.

**Ứng viên đã cân nhắc nhưng không đưa vào:**

| Ứng viên | Lý do bỏ |
|---|---|
| Hết khóa rồi sai 1 lần bị khóa lại ngay (HW05) | SRS ghi "sai từ 3 lần trở lên **liên tiếp**". Sau khi hết khóa, lần sai kế tiếp là lần thứ 4 liên tiếp, nên khóa lại **có thể đúng** theo đặc tả. Không có oracle rõ ràng, nên ghi thành câu hỏi làm rõ **Q2** |
| JWT giả mạo bằng khóa bí mật viết cứng | Phải gọi API cần xác thực khác để kiểm (vi phạm O5) |
| Email trùng khi đăng ký | Hành vi quan sát được qua login giống nhau dù đặc tả có được tuân thủ hay không, nên không phân biệt được |

| ID | Kỹ thuật | Tiền điều kiện | Request (`POST /api/login`) | Kỳ vọng (đặc tả) | Vì sao AI bỏ sót |
|---|---|---|---|---|---|
| A-FR02-E-01 | Security: leo quyền qua mass assignment | — | `{"email":"test@eshop.com","password":"Test1234!","role":"admin"}` | 200; `user.role` = `"user"`; payload JWT có `role` = `"user"`: trường `role` từ client bị bỏ qua (SEC-03 / SEC-06: quyền không được lấy từ dữ liệu client) | **Prompt** chỉ liệt kê "SQLi, brute force, thông báo lỗi", không nhắc leo quyền. **Model** sinh TC theo đúng các trường có trong spec (`email`, `password`), không thử trường thừa |
| A-FR02-E-02 | State + Security: mass assignment bộ đếm khóa | Tài khoản riêng `fr02.e02@eshop.test` | 1. Sai · 2. Sai · 3. Sai kèm `"login_attempts":0,"locked_until":null` trong body · 4. Đúng (wait 0 s) | 4. **Bị khóa** (O2): client không reset được bộ đếm bằng cách gửi trường nội bộ | **Đặc điểm API:** response login lộ tên trường `login_attempts`, `locked_until` (A6), tạo gợi ý tấn công mà AI không nối với nhóm State. **Model** sinh State và Security tách rời, không kết hợp |
| A-FR02-E-03 | State + Security: vượt khóa bằng biến thể hoa/thường | Tài khoản riêng `fr02.e03@eshop.test`; 3 lần sai → khóa | 4. `{"email":"FR02.E03@ESHOP.TEST","password":"Valid@123"}` | 4. **Không** có token (vẫn khóa, hoặc 401 `MSG_GENERIC`): biến thể email không được mở đường vòng qua khóa | **Model** coi hoa/thường là bài toán Domain (D-10) và State là bài toán đếm, không ghép hai thứ thành kịch bản vượt khóa. **Prompt** không yêu cầu "thử vượt khóa" |
| A-FR02-E-04 | State + Security: vượt khóa bằng khoảng trắng | Tài khoản riêng `fr02.e04@eshop.test`; 3 lần sai → khóa | 4. `{"email":" fr02.e04@eshop.test ","password":"Valid@123"}` | 4. Không có token | Như E-03 |
| A-FR02-E-05 | Security (SEC-01): JWT không chứa dữ liệu nhạy cảm | — | Như D-01; giải mã phần 2 của `token` (base64url) | Payload **không** có `password`, `email`, `reset_token`; chỉ định danh (`id`) và vai trò (`role`) | **Model** chỉ áp SEC-01 lên body response, quên rằng JWT là **dữ liệu đọc được** (chỉ ký, không mã hóa) |
| A-FR02-E-06 | Domain: mật khẩu Unicode có dấu tiếng Việt | Đăng ký tài khoản `fr02.e06@eshop.test` / `Mật@Khẩu1` | `{"email":"fr02.e06@eshop.test","password":"Mật@Khẩu1"}` | **200**, có token (mật khẩu hợp lệ theo FR-01: ≥ 8 ký tự, có hoa, thường, số, ký tự đặc biệt) | **Model** sinh lớp mật khẩu theo ASCII (`Test1234!`), bỏ qua đặc thù hệ thống tiếng Việt và lỗi chuẩn hóa / mã hóa UTF-8 |
| A-FR02-E-07 | Domain: sai `Content-Type` | — | Body `email=test%40eshop.com&password=Test1234%21`, header `Content-Type: application/x-www-form-urlencoded` | 4xx, không có token (API spec: body là JSON) | **Model** luôn dùng JSON như ví dụ trong spec, không xét **header** là một tham số cần phân hoạch |
| A-FR02-E-08 | Security: ký tự điều khiển (null byte) trong email | — | `{"email":"test@eshop.com\u0000","password":"Test1234!"}` | 401 `MSG_GENERIC` (không khớp tài khoản); không 500; không có token | **Model** sinh SQLi dạng chuỗi kinh điển, bỏ qua ký tự điều khiển có thể làm lệch so khớp chuỗi giữa tầng ứng dụng và CSDL |

**Câu hỏi làm rõ thêm:** Q2: sau khi hết khóa, bộ đếm sai có được đặt lại về 0 không?

**Thống kê sau Bước 4:** 49 TC (sau audit) + **8 TC tự thêm** = **57 TC chạy cho FR-02**.
