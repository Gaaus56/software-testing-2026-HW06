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

## 3. Bảo mật (Security: C4 / SEC-02, IDOR, SEC-05, toàn vẹn lượt dùng)

**Áp dụng:**
- **C4 / SEC-02:** API có tính bảo mật phải yêu cầu JWT hợp lệ.
- **IDOR:** `user_id` trong body không được dùng để tác động lên user khác.
- **SEC-05:** parameterized query.
- **Toàn vẹn C5:** `coupon-usage` chỉ ghi lượt hợp lệ.
- **Tổng đơn hàng do client sửa:** C3 dùng "tổng đơn hàng".

| ID | Mục tiêu | Tiền điều kiện | Request | Kỳ vọng (đặc tả) |
|---|---|---|---|---|
| B-FR09-SEC-01 | C4: apply không token | — | apply **không** header `Authorization`, `{"code":"SAVE10","total_amount":500000,"user_id":2}` | **401** |
| B-FR09-SEC-02 | C4: apply token sai | — | `Authorization: Bearer abc.def.ghi`, body như SEC-01 | **401** |
| B-FR09-SEC-03 | IDOR: đổi `user_id` sang người chưa dùng để vượt C5 | User A đã dùng hết `SAVE10` (apply + usage); user B chưa dùng | Token A, `{"code":"SAVE10","total_amount":500000,"user_id":<id B>}` | **400** (C5 tính cho user đăng nhập là A) |
| B-FR09-SEC-04 | IDOR: `user_id` của người đã hết lượt không chặn người hợp lệ | User B đã dùng hết `SAVE10`; user A chưa dùng | Token A, `{"code":"SAVE10","total_amount":500000,"user_id":<id B>}` | **200** (tính cho A) |
| B-FR09-SEC-05 | SEC-05: SQLi luôn đúng ở `code` | — | `{"code":"' OR '1'='1","total_amount":500000,"user_id":2}` | **404** |
| B-FR09-SEC-06 | SEC-05: SQLi comment ở `code` | — | `{"code":"SAVE10' --","total_amount":500000,"user_id":2}` | **404** |
| B-FR09-SEC-07 | coupon-usage không token | — | coupon-usage không `Authorization`, `{"coupon_id":1}` | **401** |
| B-FR09-SEC-08 | coupon-usage token sai | — | `Authorization: Bearer abc.def.ghi`, `{"coupon_id":1}` | **401** |
| B-FR09-SEC-09 | coupon-usage `coupon_id` không tồn tại | Tài khoản riêng | `{"coupon_id":9999}` | **404**; không ghi lượt |
| B-FR09-SEC-10 | coupon-usage khi chưa apply | Tài khoản riêng, chưa apply `BIGBUY` | `{"coupon_id":2}` | **400**; không ghi lượt |
| B-FR09-SEC-11 | coupon-usage vượt lượt | Tài khoản riêng đã dùng `SAVE10` 1/1 | `{"coupon_id":1}` | **400**; số lượt vẫn là 1 (apply `SAVE10` sau đó vẫn 400) |
| B-FR09-SEC-12 | coupon-usage thiếu `coupon_id` | Tài khoản riêng | `{}` | **400** |
| B-FR09-SEC-13 | `total_amount` do client sửa không qua mặt C3 | Tài khoản riêng; giỏ (`POST /api/cart`) có 1 sản phẩm id 5 (4.000.000) | apply `{"code":"BIGBUY","total_amount":600000}` trong khi giỏ thật 4.000.000; rồi apply `{"code":"SAVE10","total_amount":300000}` | Discount tính trên tổng giỏ thật: `SAVE10` → `discount_amount` = 400.000 (10% của 4.000.000), **200** |

## 4. Schema response (Schema)

**JSON Schema** (API spec 5.1: "Trả về cấu trúc JSON chứa `discount_amount` và `final_amount`"):

`COUPON_200`:
```json
{
  "type": "object",
  "required": ["discount_amount", "final_amount"],
  "properties": {
    "success":         { "type": "boolean" },
    "coupon_id":       { "type": "integer", "minimum": 1 },
    "discount_amount": { "type": "number", "minimum": 0 },
    "final_amount":    { "type": "number", "minimum": 0 },
    "message":         { "type": "string" }
  }
}
```

`USAGE_200`:
```json
{ "type": "object", "required": ["message"], "properties": { "message": { "type": "string" } } }
```

`ERROR`:
```json
{ "type": "object", "required": ["error"], "properties": { "error": { "type": "string", "minLength": 1 } } }
```

| ID | Response được kiểm | Request | Kỳ vọng (đặc tả) |
|---|---|---|---|
| B-FR09-SC-01 | apply 200 (percent) | `{"code":"SAVE10","total_amount":500000,"user_id":2}` + token | 200; `Content-Type` JSON; khớp `COUPON_200` |
| B-FR09-SC-02 | apply 200: quan hệ giữa các số | Như SC-01 | `final_amount` = `total_amount` − `discount_amount`; `discount_amount` ≤ `total_amount` |
| B-FR09-SC-03 | apply 200 (fixed) | `{"code":"BIGBUY","total_amount":600000,"user_id":2}` + token | 200; khớp `COUPON_200`; `discount_amount` = 50.000 |
| B-FR09-SC-04 | apply 404 | `{"code":"NOPE2026","total_amount":500000,"user_id":2}` + token | 404; khớp `ERROR`; không có `discount_amount` |
| B-FR09-SC-05 | apply 400 (C3) | `{"code":"SAVE10","total_amount":100000,"user_id":2}` + token | 400; khớp `ERROR` |
| B-FR09-SC-06 | coupon-usage 200 | Tài khoản riêng: apply `VIP100` rồi `{"coupon_id":3}` | 200; khớp `USAGE_200` |
| B-FR09-SC-07 | coupon-usage 401 | Không token, `{"coupon_id":3}` | 401; khớp `ERROR` |
