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
