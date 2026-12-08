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
