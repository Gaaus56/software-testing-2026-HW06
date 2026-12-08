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
