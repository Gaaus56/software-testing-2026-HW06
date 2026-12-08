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

---

## 5. Audit (Bước 3, human review)

Cách làm: AI (Claude Code) đề xuất nhãn, lý do và bản sửa; sinh viên Trần Thanh An (23120017) duyệt, đổi nhãn nếu không đồng ý, và chịu trách nhiệm về bộ TC cuối cùng.

Căn cứ:
- README EShop FR-09 (C1–C5, công thức), SEC-02, SEC-05;
- API spec 5.1;
- quy ước O1–O6 của [A-FR02.md](A-FR02.md) mục 5.1, chỉnh cho coupon như dưới.

### 5.1 Quy ước oracle cho FR-09

| # | Quyết định | Căn cứ |
|---|---|---|
| **O1c** | **Từ chối do C1, C2, C3, C5 hoặc đầu vào sai** → mã **4xx**, body có `error`, **không** có `discount_amount` / `final_amount`. **Không chốt 400 hay 404**: bảng "quy ước mã status" ở đầu file là đề xuất của AI, không có trong đặc tả (O6). Khi chạy, mọi kỳ vọng "400" / "404" của C1, C2, C3, C5 được kiểm là **4xx** | FR-09 chỉ nói "tất cả phải thỏa mãn"; API spec 5.1 không liệt kê mã lỗi |
| **O1c-auth** | **Thiếu / sai token (C4)** → **401** | SEC-02 "yêu cầu JWT Token hợp lệ". Theo ngữ nghĩa HTTP, thiếu xác thực là 401 Unauthorized. Đây là ngữ nghĩa chuẩn của giao thức, không phải mã do mã nguồn quyết định |
| O2 | Thành công → 200, `discount_amount` và `final_amount` đúng công thức SRS | FR-09 "Công thức tính giảm giá" |
| O5 | Chỉ kiểm qua `apply-coupon` / `coupon-usage`. `register`, `login`, `admin/coupons`, `cart` chỉ để chuẩn bị | README nhóm 8.1 |
| O6 | Không dùng yêu cầu ngoài đặc tả làm oracle; ghi thành câu hỏi làm rõ | Như FR-02 |
| O7 (mới) | `coupon-usage` **không có trong API spec**. Chỉ được kỳ vọng những gì **suy trực tiếp từ C5** ("số lần đã dùng < `max_uses_per_user`"). Hình dạng response của endpoint này không có oracle | Spec_Digest B.1, B11 |

### 5.2 Nhãn từng TC

`→` là bản sửa (hậu tố `r`). TC INVALID không có bản sửa thì bị loại.

**Domain**

| ID | Nhãn | Lý do | Bản sửa |
|---|---|---|---|
| D-01 | VALID | C1–C5 thỏa; công thức percent: 500.000 × 10 / 100 = 50.000 | — |
| D-02 | VALID | Công thức fixed | — |
| D-03 | VALID | Công thức fixed (VIP100) | — |
| D-04 | VALID | C1 sai → 4xx (O1c) | — |
| D-05 | VALID | Thiếu mã → không thỏa C1 → 4xx | — |
| D-06 | VALID | Như D-05 | — |
| D-07 | INVALID | "So khớp chính xác hoa/thường" là giả định: SRS không nói mã có phân biệt hoa/thường (O6) | Loại; câu hỏi Q3 |
| D-08 | INVALID | Như D-07 (khoảng trắng có được cắt không) | Loại; Q3 |
| D-09 | VALID | BVA C3: min − 1 → 4xx | — |
| D-10 | VALID | BVA C3: **= min thỏa** (SRS `>=`) | — |
| D-11 | VALID | min + 10; số chia hết nên không phụ thuộc cách làm tròn | — |
| D-12 | VALID | BIGBUY = min | — |
| D-13 | VALID | BIGBUY min − 1 | — |
| D-14 | VALID | VIP100 = min | — |
| D-15 | VALID | Tổng 0 < min → không thỏa C3 → 4xx | — |
| D-16 | VALID | Tổng âm < min → 4xx | — |
| D-17 | INCOMPLETE | "Chuỗi số phải bị từ chối" không có căn cứ: SRS không quy định kiểu (O6) | → **D-17r**: `total_amount: "500000"` → **không 5xx**; nếu 200 thì `discount_amount` = 50.000 (đúng công thức) |
| D-18 | VALID | Thiếu tổng → không xác định được C3 → 4xx | — |
| D-19 | VALID | Giá trị rất lớn, công thức chính xác | — |
| D-20 | VALID | C2 hết hạn → 4xx | — |
| D-21 | VALID | Thiếu `user_id`; C4 + C5 xác định user qua token; user chưa dùng VIP100 nên 200 | — |
| D-22 | INVALID | `user_id` không tồn tại: đặc tả không nói server làm gì; kỳ vọng "tính theo token" là suy luận | Loại; Q4 |

**State**

| ID | Nhãn | Lý do | Bản sửa |
|---|---|---|---|
| S-01 | VALID | C5: SAVE10 1 lượt → lần 2 bị từ chối | — |
| S-02 | VALID | C5: VIP100 2 lượt | — |
| S-03 | VALID | C5: 1 < 2 vẫn được | — |
| S-04 | VALID | API spec 5.1: apply là "**tính toán** tổng tiền sau khi giảm", chưa phải "dùng"; nên apply nhiều lần không tiêu lượt | — |
| S-05 | VALID | C5 tính "của user" | — |
| S-06 | VALID | C1: mã bị xóa → 4xx; có đủ bước chuẩn bị (tạo, lấy id, xóa) | — |
| S-07 | VALID | C2 biên: hạn hôm qua | — |
| S-08 | VALID | C2 biên: hạn ngày mai | — |
| S-09 | INVALID | Trùng D-20 (EXPIRED với user chưa dùng) | Loại |

**Security**

| ID | Nhãn | Lý do | Bản sửa |
|---|---|---|---|
| SEC-01 | VALID | C4 / SEC-02: không token → 401 | — |
| SEC-02 | VALID | Token sai → 401 | — |
| SEC-03 | VALID | IDOR: C5 phải tính cho user **đăng nhập**, không cho `user_id` client gửi | — |
| SEC-04 | VALID | IDOR chiều ngược | — |
| SEC-05 | VALID | SEC-05 | — |
| SEC-06 | VALID | SEC-05 | — |
| SEC-07 | VALID | SEC-02 cho coupon-usage | — |
| SEC-08 | VALID | SEC-02 | — |
| SEC-09 | INCOMPLETE | "Không ghi lượt" không quan sát được với mã không tồn tại | → **SEC-09r**: `coupon_id: 9999` → 4xx (O7: không thể "đã dùng" một mã không tồn tại) |
| SEC-10 | INVALID | "Chưa apply thì không được ghi lượt" là giả định về quy trình mà đặc tả không mô tả (O7) | Loại; Q5 |
| SEC-11 | VALID | C5: ghi lượt vượt `max_uses_per_user` tức là dùng vượt giới hạn; kiểm được qua apply sau đó | — |
| SEC-12 | VALID | Thiếu `coupon_id` → 4xx | — |
| SEC-13 | INVALID | **Mâu thuẫn giữa hai đặc tả**: SRS C3 dùng "tổng đơn hàng", API spec 5.1 cho client gửi `total_amount`. Giỏ hàng (FR-07) không gắn với apply-coupon trong thiết kế API; ra ngoài phạm vi (O5) | Loại; Q6 (đã có #100 ở mức Web) |

**Schema**

| ID | Nhãn | Lý do | Bản sửa |
|---|---|---|---|
| SC-01 | VALID | API spec 5.1 chỉ bắt buộc `discount_amount`, `final_amount`; không cấm trường khác nên không cần `additionalProperties: false` | — |
| SC-02 | VALID | Quan hệ trong công thức SRS | — |
| SC-03 | VALID | Fixed | — |
| SC-04 | VALID | Lỗi C1 → `ERROR`, không có số tiền (O1c) | — |
| SC-05 | VALID | Lỗi C3 | — |
| SC-06 | INVALID | `USAGE_200` lấy từ **mã**: endpoint không có trong đặc tả (O7) | Loại; Q7 |
| SC-07 | VALID | 401 của coupon-usage, theo SEC-02 | — |

**Câu hỏi làm rõ (ghi trong report):**
- Q3: mã giảm giá có phân biệt hoa/thường và có cắt khoảng trắng không?
- Q4: `user_id` trong body dùng để làm gì khi đã có token?
- Q5: `coupon-usage` có bắt buộc phải gắn với một lần apply / checkout?
- Q6: C3 dùng tổng giỏ thật hay `total_amount` client gửi?
- Q7: đặc tả cho `coupon-usage`.

### 5.3 Thống kê nhãn

| Nhóm | Số TC AI sinh | VALID | INCOMPLETE | INVALID | Bản sửa (`r`) | Loại | TC chạy sau audit |
|---|---|---|---|---|---|---|---|
| Domain (D) | 22 | 18 | 1 | 3 | 1 (D-17r) | D-07, D-08, D-22 | 19 |
| State (S) | 9 | 8 | 0 | 1 | 0 | S-09 | 8 |
| Security (SEC) | 13 | 10 | 1 | 2 | 1 (SEC-09r) | SEC-10, SEC-13 | 11 |
| Schema (SC) | 7 | 6 | 0 | 1 | 0 | SC-06 | 6 |
| **Tổng** | **51** | **42 (82%)** | **2 (4%)** | **7 (14%)** | **2** | **7** | **44** |

Số liệu được đếm tự động từ cột Nhãn ở mục 5.2.

**Ngoài nhãn, có 1 chỉnh sửa hệ thống (O1c):** đọc kỳ vọng "400" / "404" của C1, C2, C3, C5 là **4xx**. Chỉnh sửa này áp cho 26 TC (đếm tự động: TC có kỳ vọng 400 hoặc 404). Không tính là lỗi riêng của từng TC, vì đây là một quyết định duy nhất của AI ở bảng "quy ước mã status".

**So với FR-02:** tỷ lệ VALID tăng từ **43% → 82%**. Lý do: prompt FR-09 đã đưa vào các bài học từ audit FR-02 ("mỗi kỳ vọng một mã", "không thêm yêu cầu ngoài đặc tả", "chỉ nhắm endpoint này"). Lỗi còn lại tập trung ở **giả định ngầm**:
1. AI tự lập **bảng mã status** khi bị buộc chọn đúng 1 mã mà đặc tả không cho: một quyết định áp lên 26 TC.
2. **Giả định ngoài đặc tả**: hoa/thường, khoảng trắng, kiểu chuỗi, `user_id` không tồn tại, quy trình apply → usage: 5 TC (D-07, D-08, D-17, D-22, SEC-10).
3. **Không nhận ra mâu thuẫn giữa hai tài liệu đặc tả** (SRS C3 và API spec 5.1): 1 TC (SEC-13).
4. **Lấy schema từ mã** cho endpoint không có đặc tả: 1 TC (SC-06).
5. **Trùng lặp**: 1 TC (S-09).

---

## 6. TC tự thêm (Bước 4: AI bỏ sót)

Các TC dưới đây do sinh viên chọn từ danh sách ứng viên trong kế hoạch HW06; AI định dạng. Áp dụng quy ước O1c / O1c-auth / O5–O7 (mục 5.1).

Mã do admin tạo qua `POST /api/admin/coupons` (chỉ để chuẩn bị, O5) phải thỏa SRS **FR-17**:
- `discount_value` dương;
- `min_order_amount` ≥ 0;
- `max_uses_per_user` ≥ 1;
- `code` duy nhất (dùng hậu tố `{{$timestamp}}`).

### 6.1 Ứng viên đã bỏ (không có oracle rõ trong đặc tả)

| Ứng viên | Lý do bỏ |
|---|---|
| Thiếu `total_amount` thì thông báo lỗi nói sai nguyên nhân (B6) | Đặc tả không quy định nội dung thông báo lỗi. Kiểm "4xx" thì đã có D-18 (O6) |
| Mã hết hạn và tổng < min: thông báo nêu C3 thay vì C2 (B7) | Đặc tả chỉ nói "tất cả phải thỏa", không quy định thứ tự kiểm hay thông báo nào ưu tiên (O6) |
| Mã fixed lớn hơn tổng đơn làm thành tiền âm (#101 ở HW02) | Công thức SRS `final = total − discount` **không có chặn dưới**. Tạo mã fixed 100.000 với min 0 rồi áp cho tổng 50.000 thì kết quả −50.000 **đúng nguyên văn công thức**. Ghi câu hỏi **Q8**: thành tiền có được âm không? |
| Mã có `discount_value` = 0, mã có `max_uses_per_user` = 0 | Vi phạm FR-17 ngay khi tạo, tức là thuộc phạm vi FR-17 (của Ngọc ở HW02), không phải tiền điều kiện hợp lệ cho FR-09 (O5) |
| Hai user cùng dùng một mã (C5 theo từng user) | Đã có S-05 |

### 6.2 TC tự thêm

| ID | Kỹ thuật | Tiền điều kiện | Chuỗi request | Kỳ vọng (đặc tả) | Vì sao AI bỏ sót |
|---|---|---|---|---|---|
| B-FR09-E-01 | Domain / BVA: percent ở biên trên 100% | Admin tạo mã `E01-…`: `percent`, `discount_value` 100, min 100.000, hạn 2099-12-31, 1 lượt | apply `{"code":"E01-…","total_amount":200000}` + token | **200**; `discount_amount` = 200.000; `final_amount` = 0 (200.000 × 100 / 100) | **Prompt** chỉ yêu cầu phân hoạch trên **mã seed** (10%, 20%), nên giá trị `discount_value` không được coi là tham số cần BVA. **Model** không tự nghĩ đến dữ liệu do admin tạo |
| B-FR09-E-02 | State / BVA: C2 đúng ngày hết hạn | Admin tạo mã `E02-…` với `expired_at` = **hôm nay** (`YYYY-MM-DD`) | apply 200.000 | **4xx**: C2 yêu cầu "ngày hiện tại phải **trước** `expired_at`"; đúng ngày hết hạn thì không còn trước | **Model** sinh biên "hôm qua / ngày mai" (S-07, S-08) nhưng bỏ chính điểm biên. Lỗi kinh điển của BVA khi AI chọn giá trị "an toàn" hai bên biên |
| B-FR09-E-03 | Domain / BVA: C3 với `min_order_amount` = 0 và tổng 0 | Admin tạo mã `E03-…`: `percent` 10, **min 0**, 1 lượt | apply `{"code":"E03-…","total_amount":0}` | **200**; `discount_amount` = 0; `final_amount` = 0 (C3: 0 ≥ 0 thỏa) | **Model** gắn cứng "tổng 0 là không hợp lệ" (D-15) vì chỉ xét mã seed có min > 0. Đặc điểm API: ngưỡng là **tham số của từng mã**, nên lớp tương đương của `total_amount` phụ thuộc vào mã |
| B-FR09-E-04 | State: C5 tính **theo từng mã** | Tài khoản riêng | 1. apply `VIP100` 400.000 → 2. coupon-usage(3) → 3. apply + usage `VIP100` lần 2 (hết lượt VIP100) → 4. apply `SAVE10` 500.000 | 4. **200**: hết lượt VIP100 không ảnh hưởng SAVE10 (C5: "số lần đã dùng **mã này**") | **Model** sinh State theo từng mã độc lập, không thử **tương tác giữa hai mã**, tức là hai máy trạng thái trên cùng một user |
| B-FR09-E-05 | Security / State: ghi lượt cho mã **đã bị xóa** | Admin tạo mã `E05-…` rồi xóa | coupon-usage `{"coupon_id":<id E05>}` + token user | **4xx** (O7: không thể dùng mã không còn tồn tại, tương tự SEC-09r) | **Model** chỉ thử `coupon_id` không bao giờ tồn tại (9999). Không nghĩ đến mã **từng** tồn tại; đây là chuyển trạng thái Exists → Deleted áp lên endpoint thứ hai |
| B-FR09-E-06 | Security (C4 / SEC-02): token của user **đã bị xóa** | Đăng ký `fr09.e06@eshop.test`, đăng nhập lấy token, admin `DELETE /api/admin/users/:id` (chuẩn bị) | apply `{"code":"SAVE10","total_amount":500000}` với token cũ | **401**: C4 yêu cầu "người dùng phải có JWT Token hợp lệ". Người dùng không còn tồn tại thì không còn là người dùng đã đăng nhập | **Model** chỉ thử token rỗng / sai chữ ký (SEC-01, SEC-02). Bỏ qua token **đúng chữ ký nhưng không còn hợp lệ về nghiệp vụ**. Đặc điểm API: JWT không có `exp` và không kiểm user tồn tại (Spec_Digest A9) |

**Câu hỏi làm rõ thêm:** Q8: `final_amount` có được âm khi mã fixed lớn hơn tổng đơn (min 0)?

**Thống kê sau Bước 4:** 44 TC (sau audit) + **6 TC tự thêm** = **50 TC chạy cho FR-09**.
