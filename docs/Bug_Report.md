# Bug Report — HW06 API Testing (23120017)

Người báo: Trần Thanh An (23120017). Repo nhóm: `angquoc/software-testing-2026-HW02-group` (Issues, template Bug report, nền tảng "API (backend)").

## 1. Phạm vi và nguồn

| Mục | Giá trị |
|---|---|
| SUT | EShop backend, commit `85af3ba`, `http://localhost:3000`, khởi động lại trước mỗi lần chạy (DB seed lại) |
| Collection | `postman/HW06_EShop_API.postman_collection.json` (158 request), environment `HW06 local (23120017)` |
| Lần chạy chính thức | Newman 6.2.3, 08/12/2026: `reports/newman_A-FR02.*` (22:42), `reports/newman_B-FR09.*` (22:47), `reports/newman_C-FR16.html` + `.json.gz` (22:50), `reports/newman_DD-FR02.*` (23:25, data file) |
| Oracle | Theo đặc tả: README EShop (FR-02, FR-09, FR-15, FR-16, SEC-01…07) và `api_specification.md` 5.1, 6.3; quy ước O1…O8 trong `testcases/*.md` |
| Tái hiện | Mỗi bug được tái hiện lại bằng `curl` trên backend vừa khởi động (08/12/2026 23:5x) để lấy body response đầy đủ. Riêng FR-16, Newman JSON không giữ response của request import (bị request đếm DB ghi đè), nên cột "Thực tế" lấy từ lần tái hiện |

Quy ước nhóm (README nhóm 8.4): bug **đã có issue** thì **bình luận "HW06"** vào issue cũ; bug **mới** thì tạo issue. Mỗi issue / bình luận có ảnh.

## 2. Tổng hợp

| API | TC chạy | Pass | Fail | Fail do bug SUT | Fail do script |
|---|---|---|---|---|---|
| A-FR02 Login | 57 | 41 | 16 | 16 | 0 |
| B-FR09 Coupon | 50 | 27 | 23 | 23 | 0 |
| C-FR16 Import | 50 | 25 | 25 | 25 | 0 |
| DD-FR02 (data file, 9 iteration) | 9 | 7 | 2 | 2 | 0 |
| **Tổng** | **166** | **100** | **66** | **66** | **0** |

66 lần Fail quy về **17 bug**: **5 bug mới** (issue #133–#137, tạo 09/12/2026) và **12 bug đã có issue** (bình luận HW06 kèm ảnh vào #90, #91, #96–#99, #102, #103, #107–#109, #121).

| Bug | API | Tóm tắt | Severity | Issue | Số TC Fail |
|---|---|---|---|---|---|
| BUG-01 | FR-02 | Response đăng nhập trả `password` dạng rõ và trường nội bộ (`reset_token`, `login_attempts`, `locked_until`) | High | #121 (bình luận) | 10 |
| BUG-02 | FR-02 | Mỗi lần sai cộng 2: khóa từ lần sai thứ 2, lần 3 đúng vẫn 403 | High | #90 (bình luận) | 3 |
| BUG-03 | FR-02 | Khóa 180 s thay vì 30 s | Medium | #91 (bình luận) | 2 |
| **BUG-04** | FR-02 | **Mới.** Lộ tài khoản có thật qua thông báo khóa (403) trong khi email không tồn tại luôn 401 | Medium | **#133** (mới) | 1 |
| **BUG-05** | FR-02 | **Mới.** JSON hỏng / `form-urlencoded` trả trang HTML có stack trace, đường dẫn tệp (`form-urlencoded` → 500) | Medium | **#134** (mới) | 2 |
| BUG-06 | FR-09 | Công thức `percent` sai: tiền giảm âm, thành tiền gấp 10 lần | High | #96 (bình luận) | 9 |
| BUG-07 | FR-09 | C3 dùng `>` thay `>=`: tổng đúng bằng ngưỡng bị từ chối | Medium | #97 (bình luận) | 4 |
| BUG-08 | FR-09 | `apply-coupon` không kiểm JWT (không token, token sai, token của user đã xóa vẫn 200) | Critical | #98 (bình luận) | 3 |
| BUG-09 | FR-09 | C5 lấy `user_id` từ body (IDOR) | Critical | #99 (bình luận) | 2 |
| **BUG-10** | FR-09 | **Mới.** `coupon-usage` ghi lượt cho mã không tồn tại, mã đã xóa, thiếu `coupon_id`, đã hết lượt | High | **#135** (mới) | 4 |
| BUG-11 | FR-16 | Không rollback | High | #102 (bình luận) | 6 |
| BUG-12 | FR-16 | Không kiểm `price` (0, âm, chữ, thiếu, null); `errors` không nêu lý do | High | #103 (bình luận) | 7 |
| BUG-13 | FR-16 | User thường import được (không kiểm `role`) | Critical | #107 (bình luận) | 2 |
| BUG-14 | FR-16 | `category_id` không kiểm (999, thiếu, chuỗi, 0, đã xóa): `category_id \|\| 1` | Medium | #108 (bình luận) | 6 |
| BUG-15 | FR-16 | Tên 256 ký tự được nhận | Low | #109 (bình luận) | 1 |
| **BUG-16** | FR-16 | **Mới.** Phần tử `null` trong `products` → 500 có stack trace, dòng trước vẫn được thêm | Medium | **#136** (mới) | 1 |
| **BUG-17** | FR-16, FR-09 | **Mới.** Token sai / bị sửa trả 403 `Forbidden` thay vì 401 | Low | **#137** (mới) | 3 |

Severity của bug cũ giữ theo issue gốc. Severity bug mới chọn theo cây câu hỏi ở README nhóm 4.3.

## 3. Bug mới (tạo issue)

### BUG-04 (#133) — Lộ tài khoản có thật qua thông báo khóa

| Mục | Nội dung |
|---|---|
| TC | `A-FR02-SEC-12r` (request "A-FR02-SEC-12r Dò email qua cơ chế khóa: email ma và email thật trả giống nhau") |
| Kỹ thuật | Security + State (sửa từ TC AI sinh) |
| Các bước | Với email ma `nobody.<ts>@eshop.test` và email thật (tài khoản riêng `fr02.<ts>@eshop.test`), gửi 4 lần `POST /api/login` mật khẩu `Wrong@123`; so sánh từng lần |
| Mong đợi | FR-02: "Hệ thống trả về thông báo lỗi phù hợp; **không để lộ chi tiết nguyên nhân**." Hai email phải nhận cùng status, cùng thông báo ở mọi lần |
| Thực tế | Email ma: 4 lần đều `401 {"error":"Invalid email or password"}`. Email thật: lần 1, 2 là 401, **lần 3 và 4 là `403 {"error":"Tài khoản đã bị khóa. Vui lòng thử lại sau."}`**. Kẻ tấn công biết email nào đã đăng ký bằng 3 lần đoán sai |
| Severity | Medium (vi phạm quy tắc nghiệp vụ của FR-02, lộ thông tin tồn tại tài khoản) |
| Label | `severity: medium`, `pool: A`, `platform: api`, `technique: security`, `technique: state`, `hw: HW06` |

### BUG-05 (#134) — Body sai dạng trả trang lỗi HTML có stack trace

| Mục | Nội dung |
|---|---|
| TC | `A-FR02-SC-09r` (JSON hỏng); `A-FR02-E-07` (Content-Type `application/x-www-form-urlencoded`, TC tự thêm) |
| Mong đợi | Request sai định dạng bị từ chối có kiểm soát (4xx), không lộ stack trace / đường dẫn tệp (quy ước O3; API spec: body là JSON) |
| Thực tế | `{bad` → **400** `text/html`, `<pre>SyntaxError: Expected property name or '}' in JSON at position 1 … at parse (D:\…\backend\node_modules\body-parser\lib\types\json.js:72:19)`. Body `email=test%40eshop.com&password=Test1234%21` (form) → **500** `TypeError: Cannot destructure property 'email' of 'req.body' as it is undefined. at D:\…\backend\server.js:33:11` |
| Severity | Medium |
| Label | `severity: medium`, `pool: A`, `platform: api`, `technique: security`, `technique: EP`, `hw: HW06`, `ai: missed` (E-07 do sinh viên thêm) |
| Liên quan | #124 (FR-01), #126 (FR-07), #132 (FR-18): cùng dạng, khác endpoint |

### BUG-10 (#135) — `coupon-usage` ghi lượt dùng không hợp lệ

| Mục | Nội dung |
|---|---|
| TC | `B-FR09-SEC-09r` (`coupon_id` 9999), `B-FR09-SEC-12` (`{}`), `B-FR09-SEC-11` (đã dùng SAVE10 1/1 rồi ghi thêm), `B-FR09-E-05` (mã admin vừa xóa, TC tự thêm) |
| Mong đợi | C5 / O7: lượt dùng chỉ có nghĩa với mã tồn tại và còn lượt; request không hợp lệ bị từ chối 4xx và không ghi |
| Thực tế | Cả 4 trường hợp `200 {"message":"Usage recorded"}`. Mã 9999, mã đã xóa, `coupon_id` NULL đều được ghi vào `coupon_usage`; SEC-11 ghi lượt thứ 2 cho mã giới hạn 1 lượt |
| Severity | High (hệ thống nhận dữ liệu sai; bảng lượt dùng bị làm bẩn, ảnh hưởng C5) |
| Label | `severity: high`, `pool: B`, `platform: api`, `technique: security`, `technique: state`, `hw: HW06`, `ai: missed` |

### BUG-16 (#136) — Phần tử `null` trong mảng làm sập import

| Mục | Nội dung |
|---|---|
| TC | `C-FR16-E-05` (TC tự thêm) |
| Request | `POST /api/admin/import-products`, token admin, `{"products":[{"name":"E05ok","price":1000,"category_id":1}, null]}` |
| Mong đợi | FR-16: lỗi ở bất kỳ dòng nào → **rollback** toàn bộ, báo dòng lỗi và lý do; không 5xx |
| Thực tế | **500** `text/html`: `TypeError: Cannot read properties of null (reading 'name') at D:\…\backend\server.js:214:14`. Số sản phẩm 15 → **16**: dòng hợp lệ trước `null` đã được thêm |
| Severity | Medium |
| Label | `severity: medium`, `pool: C`, `platform: api`, `technique: EP`, `technique: security`, `hw: HW06`, `ai: missed` |
| Liên quan | #102 (không rollback) |

### BUG-17 (#137) — Token sai trả 403 thay vì 401

| Mục | Nội dung |
|---|---|
| TC | `C-FR16-SEC-02` (`Bearer abc.def.ghi`), `C-FR16-SEC-04` (token sửa payload `role: admin`), `B-FR09-SEC-08` (`coupon-usage`, token sai) |
| Mong đợi | SEC-02: API bảo mật yêu cầu JWT hợp lệ. Token không hợp lệ là **chưa xác thực** → 401; 403 dành cho đã xác thực nhưng không có quyền (quy ước O1i-auth, O1c-auth) |
| Thực tế | `403 {"error":"Forbidden"}` ở cả 2 endpoint (middleware `authenticateToken` dùng chung). Request bị chặn đúng, chỉ sai mã |
| Severity | Low |
| Label | `severity: low`, `pool: C`, `platform: api`, `technique: security`, `hw: HW06` |

## 4. Bug đã có issue (bình luận HW06)

| Bug | Issue | TC Fail (request trong collection) | Thực tế (Newman) | Kỹ thuật |
|---|---|---|---|---|
| BUG-01 | #121 | A-FR02-D-01, D-02, S-10, SEC-01, SEC-02, SC-01, SC-04, E-06; DD-FR02 iteration 1, 2 | 200, `user.password` = mật khẩu gốc (`Test1234!`, `Admin123!`, `Mật@Khẩu1`); `user` có `reset_token`, `login_attempts`, `locked_until`; schema `LOGIN_200` báo "additional properties" | security, schema |
| BUG-02 | #90 | A-FR02-S-02, S-08, S-11 | Sai 2 lần rồi đúng → **403** "Tài khoản đã bị khóa" | state, BVA |
| BUG-03 | #91 | A-FR02-S-06r, S-07 | Sai 3 lần, chờ 31 s, đúng → vẫn **403** | state, BVA |
| BUG-06 | #96 | B-FR09-D-01, D-11, D-17r, D-19, S-04, S-05, SC-01, E-01, E-04 | SAVE10, 500.000 → `discount_amount` **-4.500.000**, `final_amount` **5.000.000**; mã 100% → -19.800.000; schema `COUPON_200`: `discount_amount should be >= 0` | EP, BVA, schema |
| BUG-07 | #97 | B-FR09-D-10, D-12, D-14, E-03 | Tổng = min (300.000, 500.000; mã min 0 với tổng 0) → **400** "chưa đủ giá trị tối thiểu" | BVA |
| BUG-08 | #98 | B-FR09-SEC-01, SEC-02, E-06 | Không token / `Bearer abc.def.ghi` / token của user đã bị admin xóa → **200** | security |
| BUG-09 | #99 | B-FR09-SEC-03, SEC-04 | Token A + `user_id` của B: A đã hết lượt vẫn 200; A chưa dùng bị 400 vì B hết lượt | security |
| BUG-11 | #102 | C-FR16-S-02, S-03, S-04, S-08, SC-03, E-04 | 3 dòng (lỗi ở giữa) → `inserted: 2`, DB +2; 501 dòng (lỗi ở cuối) → `inserted: 500` | state |
| BUG-12 | #103 | C-FR16-D-13, D-14, D-17, D-18, D-19, S-05, SC-07r | Giá 0, -1, `"abc"`, thiếu, null → `inserted: 1`, `errors: []`; SC-07r: 2 dòng lỗi chỉ báo 1 | EP, BVA, schema |
| BUG-13 | #107 | C-FR16-SEC-03, SC-06 | Token `test@eshop.com` → **200** `inserted: 1` | security |
| BUG-14 | #108 | C-FR16-D-21, D-22r, D-23, SEC-06, E-01, E-06 | `category_id` 999 / thiếu / `"abc"` / `"1 OR 1=1"` / 0 / id danh mục đã xóa → `inserted: 1` | EP, BVA, state |
| BUG-15 | #109 | C-FR16-D-11 | Tên 256 ký tự → `inserted: 1` | BVA |

Bug mà **chỉ TC tự thêm** tìm ra (`ai: missed`): BUG-05 (E-07), BUG-10 (E-05), BUG-16 (E-05). Với bug cũ, TC tự thêm tìm thêm biến thể mới: BUG-07 (E-03: min 0), BUG-08 (E-06: token của user đã xóa), BUG-14 (E-01: danh mục đã xóa; E-06: `category_id` 0), BUG-11 (E-04: lô 501 dòng), BUG-06 (E-01: mã 100%).

## 5. Ánh xạ đầy đủ TC Fail → Bug

| API | TC | Bug |
|---|---|---|
| FR-02 | D-01, D-02, S-10, SEC-01, SEC-02, SC-01, SC-04, E-06, DD-01, DD-02 | BUG-01 |
| FR-02 | S-02, S-08, S-11 | BUG-02 |
| FR-02 | S-06r, S-07 | BUG-03 |
| FR-02 | SEC-12r | BUG-04 |
| FR-02 | SC-09r, E-07 | BUG-05 |
| FR-09 | D-01, D-11, D-17r, D-19, S-04, S-05, SC-01, E-01, E-04 | BUG-06 |
| FR-09 | D-10, D-12, D-14, E-03 | BUG-07 |
| FR-09 | SEC-01, SEC-02, E-06 | BUG-08 |
| FR-09 | SEC-03, SEC-04 | BUG-09 |
| FR-09 | SEC-09r, SEC-11, SEC-12, E-05 | BUG-10 |
| FR-09 | SEC-08 | BUG-17 |
| FR-16 | S-02, S-03, S-04, S-08, SC-03, E-04 | BUG-11 |
| FR-16 | D-13, D-14, D-17, D-18, D-19, S-05, SC-07r | BUG-12 |
| FR-16 | SEC-03, SC-06 | BUG-13 |
| FR-16 | D-21, D-22r, D-23, SEC-06, E-01, E-06 | BUG-14 |
| FR-16 | D-11 | BUG-15 |
| FR-16 | E-05 | BUG-16 |
| FR-16 | SEC-02, SEC-04 | BUG-17 |

Một số TC State của FR-02 (S-02, S-06r, S-08, S-11) cũng Fail assertion SEC-01 ở bước đăng nhập cuối. Assertion đó thuộc BUG-01, còn nguyên nhân chính của TC là BUG-02 / BUG-03.

## 6. Bằng chứng

Ảnh cho từng issue / bình luận: `evidence/bugs/BUG-xx_<TC>.png` (17 ảnh), chụp khối request của TC trong Newman HTML report (tab Total Requests, đã mở hết các phần, ẩn bảng header cho gọn):

- FR-02, FR-09 (BUG-01…10): request, response và bảng test / test failures đúng như trong `reports/newman_A-FR02.html`, `reports/newman_B-FR09.html`.
- FR-16 (BUG-11…17): trong `reports/newman_C-FR16.html`, phần request / response của mỗi TC bị ghi đè bằng request đếm DB `GET /api/products` (gọi trong test script). Ảnh giữ phần Test information / Test failures của Newman, và thêm khối viền cam **"TÁI HIỆN"**: request import gửi lại vào backend vừa khởi động (09/12/2026 08:20), kèm status, body và số sản phẩm trước / sau.

Ảnh trang Issues lọc `label:"hw: HW06"` của người báo: `evidence/bugs/issues_hw06.png`.
