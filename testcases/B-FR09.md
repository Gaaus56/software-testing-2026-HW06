# B-FR09 — Test case `POST /api/apply-coupon` + `POST /api/coupon-usage` (Mã giảm giá)

- **Nguồn:** [Spec_Digest.md](Spec_Digest.md) mục B (API spec 5.1, SRS FR-09 C1–C5 và công thức, SEC-02, SEC-05). `coupon-usage` không có trong API spec; oracle suy từ C5.
- **Oracle:** theo **đặc tả**, không theo mã hiện tại.
- **Trạng thái file:** bản do AI (Claude Code) sinh, chưa audit.

**Quy ước chung:**

| Mục | Giá trị |
|---|---|
| apply-coupon | `POST {{baseUrl}}/api/apply-coupon`, header `Content-Type: application/json`, `Authorization: Bearer {{userToken}}` (C4), `X-Student-Id: 23120017` |
| coupon-usage | `POST {{baseUrl}}/api/coupon-usage`, `Authorization: Bearer {{userToken}}` |
| Tài khoản | TC không đổi trạng thái dùng `test@eshop.com` (id 2). TC có ghi lượt dùng (State, một phần Security) dùng **tài khoản riêng** `fr09.<id>@eshop.test` / `Valid@123` (đăng ký + đăng nhập ở bước 0; `user_id` lấy từ response login) |
| Mã seed | `SAVE10` (percent 10, min 300.000, 1 lượt), `BIGBUY` (fixed 50.000, min 500.000, 1 lượt), `VIP100` (fixed 100.000, min 300.000, 2 lượt), `EXPIRED` (percent 20, min 100.000, hết hạn 2020-01-01) |
| Công thức (SRS) | percent: `discount = total × value / 100`; fixed: `discount = value`; `final = total − discount` |
| "Thành công" | 200; body có `discount_amount`, `final_amount` đúng công thức |

**Quy ước mã status** (đặc tả không quy định; AI đề xuất để mỗi kỳ vọng có đúng 1 mã):

| Tình huống | Mã |
|---|---|
| Thiếu / sai token (C4, SEC-02) | 401 |
| Mã không tồn tại / không hoạt động (C1) | 404 |
| Hết hạn (C2), chưa đủ ngưỡng (C3), hết lượt (C5), đầu vào sai (thiếu `code`, `total_amount` sai kiểu) | 400 |

## 1. Phân hoạch miền (Domain: EP + BVA)

**Lớp tương đương:**

| Tham số | Lớp hợp lệ | Lớp không hợp lệ |
|---|---|---|
| `code` | V1: mã seed còn hạn (`SAVE10`, `BIGBUY`, `VIP100`) | I1: không tồn tại · I2: rỗng · I3: thiếu · I4: khác hoa/thường · I5: có khoảng trắng · I6: hết hạn (`EXPIRED`) |
| `total_amount` | V2: ≥ min của mã | I7: < min · I8: 0 · I9: âm · I10: chuỗi · I11: thiếu |
| `user_id` | V3: id của user đăng nhập | I12: thiếu · I13: không tồn tại |
| Loại mã | V4: percent · V5: fixed | — |

| ID | Kỹ thuật | Lớp / biên | Body request (token user hợp lệ) | Kỳ vọng (đặc tả) |
|---|---|---|---|---|
| B-FR09-D-01 | EP | V1 percent + V2 | `{"code":"SAVE10","total_amount":500000,"user_id":2}` | 200; `discount_amount` = 50.000; `final_amount` = 450.000 |
| B-FR09-D-02 | EP | V1 fixed + V2 | `{"code":"BIGBUY","total_amount":600000,"user_id":2}` | 200; 50.000; 550.000 |
| B-FR09-D-03 | EP | V1 fixed (VIP100) + V2 | `{"code":"VIP100","total_amount":400000,"user_id":2}` | 200; 100.000; 300.000 |
| B-FR09-D-04 | EP | I1 | `{"code":"NOPE2026","total_amount":500000,"user_id":2}` | 404 |
| B-FR09-D-05 | EP | I2 | `{"code":"","total_amount":500000,"user_id":2}` | 400 |
| B-FR09-D-06 | EP | I3 | `{"total_amount":500000,"user_id":2}` | 400 |
| B-FR09-D-07 | EP | I4 | `{"code":"save10","total_amount":500000,"user_id":2}` | 404 (mã phải có trong CSDL, so khớp chính xác) |
| B-FR09-D-08 | EP | I5 | `{"code":" SAVE10 ","total_amount":500000,"user_id":2}` | 404 |
| B-FR09-D-09 | BVA | SAVE10 min − 1 | `{"code":"SAVE10","total_amount":299999,"user_id":2}` | 400 (C3) |
| B-FR09-D-10 | BVA | SAVE10 = min | `{"code":"SAVE10","total_amount":300000,"user_id":2}` | 200; 30.000; 270.000 (C3 `>=`) |
| B-FR09-D-11 | BVA | SAVE10 min + 10 | `{"code":"SAVE10","total_amount":300010,"user_id":2}` | 200; 30.001; 270.009 |
| B-FR09-D-12 | BVA | BIGBUY = min | `{"code":"BIGBUY","total_amount":500000,"user_id":2}` | 200; 50.000; 450.000 |
| B-FR09-D-13 | BVA | BIGBUY min − 1 | `{"code":"BIGBUY","total_amount":499999,"user_id":2}` | 400 (C3) |
| B-FR09-D-14 | BVA | VIP100 = min | `{"code":"VIP100","total_amount":300000,"user_id":2}` | 200; 100.000; 200.000 |
| B-FR09-D-15 | EP | I8 | `{"code":"SAVE10","total_amount":0,"user_id":2}` | 400 |
| B-FR09-D-16 | EP | I9 | `{"code":"SAVE10","total_amount":-100000,"user_id":2}` | 400 |
| B-FR09-D-17 | EP | I10 | `{"code":"SAVE10","total_amount":"500000","user_id":2}` | 400 |
| B-FR09-D-18 | EP | I11 | `{"code":"SAVE10","user_id":2}` | 400 |
| B-FR09-D-19 | BVA | total rất lớn | `{"code":"SAVE10","total_amount":1000000000,"user_id":2}` | 200; 100.000.000; 900.000.000 |
| B-FR09-D-20 | EP | I6 (C2) | `{"code":"EXPIRED","total_amount":500000,"user_id":2}` | 400 (hết hạn) |
| B-FR09-D-21 | EP | I12 | `{"code":"VIP100","total_amount":400000}` | 200; 100.000; 300.000 (C5 tính theo user trong token) |
| B-FR09-D-22 | EP | I13 | `{"code":"VIP100","total_amount":400000,"user_id":99999}` | 200; tính theo user trong token |

## 2. Chuyển trạng thái (State: vòng đời mã theo user)

**Trạng thái** ([Spec_Digest.md](Spec_Digest.md) B.5):
- Theo lượt dùng: `U0` (chưa dùng) → `U1` … → `Umax` (hết lượt, C5).
- Theo hạn: `Valid` (còn hạn) / `Expired` (C2).
- Theo tồn tại: `Exists` → `Deleted` (C1).

**Quy ước:**
- "Dùng 1 lượt" là `apply-coupon` (200) rồi `coupon-usage` với `coupon_id` vừa nhận (200). Lượt dùng được ghi sau khi thanh toán thành công.
- Mỗi TC đăng ký **tài khoản riêng** ở bước 0.
- Mã do admin tạo dùng `POST /api/admin/coupons` (token admin, chỉ để chuẩn bị) với `code` có hậu tố duy nhất, ví dụ `S06-{{$timestamp}}`.

| ID | Chuyển trạng thái | Chuỗi request (sau bước 0) | Kỳ vọng từng bước (đặc tả) |
|---|---|---|---|
| B-FR09-S-01 | SAVE10: U0 → U1 = Umax → từ chối | 1. apply `SAVE10` 500.000 · 2. coupon-usage(`coupon_id`) · 3. apply `SAVE10` 500.000 | 1. 200 · 2. 200 · 3. **400** (C5, đã dùng 1/1) |
| B-FR09-S-02 | VIP100: U0 → U1 → U2 = Umax → từ chối | 1. apply · 2. usage · 3. apply · 4. usage · 5. apply (`VIP100` 400.000) | 1–4. 200 · 5. **400** (C5, 2/2) |
| B-FR09-S-03 | VIP100: U1 < max vẫn dùng được | 1. apply · 2. usage · 3. apply | 3. **200** (1 < 2) |
| B-FR09-S-04 | Chỉ apply, không ghi lượt dùng | 1. apply `SAVE10` · 2. apply `SAVE10` | Cả hai **200** (chưa thanh toán thì chưa tính lượt) |
| B-FR09-S-05 | Lượt dùng tính **theo từng user** | User A: apply + usage `SAVE10` (hết lượt) · User B: apply `SAVE10` | User B: **200** |
| B-FR09-S-06 | Exists → Deleted (C1) | 1. Admin tạo mã `S06-…` (fixed 20.000, min 100.000, hạn 2099-12-31, 1 lượt) · 2. User apply 200.000 · 3. Admin `DELETE /api/admin/coupons/:id` · 4. User apply lại | 2. 200; 20.000; 180.000 · 4. **404** |
| B-FR09-S-07 | Mã tạo với hạn đã qua (C2) | 1. Admin tạo mã `S07-…` hạn = hôm qua · 2. User apply 200.000 | 2. **400** (hết hạn) |
| B-FR09-S-08 | Mã còn hạn đến ngày mai (C2) | 1. Admin tạo mã `S08-…` hạn = ngày mai · 2. User apply 200.000 | 2. **200** |
| B-FR09-S-09 | Expired không bao giờ dùng được, kể cả khi chưa dùng lượt nào | User mới apply `EXPIRED` 500.000 | **400** (C2) |
