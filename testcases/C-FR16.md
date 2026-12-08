# C-FR16 — Test case `POST /api/admin/import-products` (Import sản phẩm)

- **Nguồn:** [Spec_Digest.md](Spec_Digest.md) mục C (API spec 6 và 6.3, SRS FR-16; FR-15 cho giới hạn tên ≤ 255; SEC-02, SEC-03, SEC-04, SEC-05).
- **Oracle:** theo **đặc tả**, không theo mã hiện tại.
- **Trạng thái file:** bản do AI (Claude Code) sinh, chưa audit.

**Quy ước chung:**

| Mục | Giá trị |
|---|---|
| Request | `POST {{baseUrl}}/api/admin/import-products`, `Content-Type: application/json`, `Authorization: Bearer {{adminToken}}` (đăng nhập `admin@eshop.com` ở bước chuẩn bị), `X-Student-Id: 23120017` |
| Đếm DB | `N` = số phần tử của `GET /api/products` **ngay trước** request; "sau" = đếm lại ngay sau (chỉ để kiểm kết quả) |
| Tên sản phẩm | Có hậu tố duy nhất `{{$timestamp}}` để tìm lại được trong `GET /api/products` |
| "Thành công" | 200; `inserted` = số dòng gửi; `errors` = `[]`; sau = N + số dòng |
| "Từ chối có rollback" | **400**; `inserted` = 0; `errors` nêu dòng lỗi và lý do; sau = **N** (SRS: "có lỗi ở bất kỳ dòng nào → rollback toàn bộ") |

## 1. Phân hoạch miền (Domain: EP + BVA)

| Tham số | Lớp hợp lệ | Lớp không hợp lệ |
|---|---|---|
| `products` | V1: mảng 1 dòng · V2: mảng nhiều dòng | I1: mảng rỗng · I2: object · I3: chuỗi · I4: thiếu |
| `name` | V3: chuỗi không rỗng · V4: 255 ký tự | I5: rỗng · I6: thiếu · I7: chỉ khoảng trắng · I8: 256 ký tự |
| `price` | V5: số dương nguyên (1, 10000) · V6: số dương thập phân | I9: 0 · I10: âm · I11: chuỗi số · I12: chuỗi chữ · I13: thiếu · I14: null |
| `category_id` | V7: 1–3 (tồn tại) · V8: thiếu (mặc định) | I15: 999 (không tồn tại) · I16: chuỗi |
| `description`, `imageUrl` | V9: có / rỗng | — |

| ID | Kỹ thuật | Lớp / biên | Body `products` | Kỳ vọng (đặc tả) | DB trước → sau |
|---|---|---|---|---|---|
| C-FR16-D-01 | EP | V1 + V3 + V5 + V7 | `[{"name":"D01-{{ts}}","price":10000,"description":"Mô tả","imageUrl":"","category_id":1}]` | 200; `inserted` 1; `errors` `[]` | N → N + 1 |
| C-FR16-D-02 | EP | V2 | 3 dòng hợp lệ `D02a/b/c-{{ts}}` | 200; `inserted` 3 | N → N + 3 |
| C-FR16-D-03 | EP | I1 | `[]` | 400 | N → N |
| C-FR16-D-04 | EP | I2 | `{"name":"x","price":1}` (object, không phải mảng) | 400 | N → N |
| C-FR16-D-05 | EP | I3 | `"abc"` | 400 | N → N |
| C-FR16-D-06 | EP | I4 | Body `{}` (không có `products`) | 400 | N → N |
| C-FR16-D-07 | EP | I5 | `[{"name":"","price":10000}]` | 400 (rollback) | N → N |
| C-FR16-D-08 | EP | I6 | `[{"price":10000}]` | 400 | N → N |
| C-FR16-D-09 | EP | I7 | `[{"name":"   ","price":10000}]` | 400 (tên chỉ có khoảng trắng là rỗng) | N → N |
| C-FR16-D-10 | BVA | V4 = 255 ký tự | `[{"name":"<255 ký tự>","price":10000}]` | 200; `inserted` 1 | N → N + 1 |
| C-FR16-D-11 | BVA | I8 = 256 ký tự | `[{"name":"<256 ký tự>","price":10000}]` | 400 | N → N |
| C-FR16-D-12 | BVA | price = 1 (số dương nhỏ nhất) | `[{"name":"D12-{{ts}}","price":1}]` | 200 | N → N + 1 |
| C-FR16-D-13 | BVA | I9: price = 0 | `[{"name":"D13-{{ts}}","price":0}]` | 400 | N → N |
| C-FR16-D-14 | BVA | I10: price = −1 | `[{"name":"D14-{{ts}}","price":-1}]` | 400 | N → N |
| C-FR16-D-15 | EP | V6: thập phân | `[{"name":"D15-{{ts}}","price":0.5}]` | 200 | N → N + 1 |
| C-FR16-D-16 | EP | I11: chuỗi số | `[{"name":"D16-{{ts}}","price":"1000"}]` | 400 | N → N |
| C-FR16-D-17 | EP | I12: chuỗi chữ | `[{"name":"D17-{{ts}}","price":"abc"}]` | 400 | N → N |
| C-FR16-D-18 | EP | I13 | `[{"name":"D18-{{ts}}"}]` | 400 | N → N |
| C-FR16-D-19 | EP | I14 | `[{"name":"D19-{{ts}}","price":null}]` | 400 | N → N |
| C-FR16-D-20 | EP | V7 (category 2) | `[{"name":"D20-{{ts}}","price":10000,"category_id":2}]` | 200; sản phẩm có `category_id` 2 | N → N + 1 |
| C-FR16-D-21 | EP | I15 | `[{"name":"D21-{{ts}}","price":10000,"category_id":999}]` | 400 | N → N |
| C-FR16-D-22 | EP | V8 | `[{"name":"D22-{{ts}}","price":10000}]` | 200 | N → N + 1 |
| C-FR16-D-23 | EP | I16 | `[{"name":"D23-{{ts}}","price":10000,"category_id":"abc"}]` | 400 | N → N |
| C-FR16-D-24 | EP | V9 | `[{"name":"D24-{{ts}}","price":10000,"description":"","imageUrl":""}]` | 200 | N → N + 1 |

## 2. Chuyển trạng thái (State: bảng `products` quanh một lần import)

**Trạng thái** ([Spec_Digest.md](Spec_Digest.md) C.5): `DB(N)` → import toàn bộ đúng → `DB(N + k)`; import có ≥ 1 dòng lỗi → `DB(N)` (rollback, all-or-nothing).

| ID | Chuyển trạng thái | Chuỗi request | Kỳ vọng (đặc tả) | DB trước → sau |
|---|---|---|---|---|
| C-FR16-S-01 | DB(N) → DB(N + 3) | 1. `GET /api/products` · 2. import 3 dòng hợp lệ · 3. `GET /api/products` | 2. 200, `inserted` 3 · 3. có đủ 3 tên mới | N → N + 3 |
| C-FR16-S-02 | Rollback: dòng lỗi ở **đầu** | import `[ {name:"S02a",price:-5}, {name:"S02b",price:1000}, {name:"S02c",price:2000} ]` | 400; `inserted` 0; `errors` nêu dòng 1; **không** tên nào trong 3 tên xuất hiện | N → N |
| C-FR16-S-03 | Rollback: dòng lỗi ở **giữa** | `[ hợp lệ, {name:""…}, hợp lệ ]` | 400; `inserted` 0; không có dòng 1 và 3 | N → N |
| C-FR16-S-04 | Rollback: dòng lỗi ở **cuối** | `[ hợp lệ, hợp lệ, {name:"S04c",price:"abc"} ]` | 400; `inserted` 0 | N → N |
| C-FR16-S-05 | Tất cả dòng lỗi | `[ {name:"",price:1}, {name:"S05",price:0} ]` | 400; `inserted` 0; `errors` có 2 phần tử | N → N |
| C-FR16-S-06 | Import trùng dữ liệu | 1. import `[{name:"S06-{{ts}}",price:1000}]` · 2. import lại đúng body đó | 1. 200 · 2. 200 (SRS không cấm trùng tên) | N → N + 1 → N + 2 |
| C-FR16-S-07 | Giá trị được lưu đúng | 1. import `[{name:"S07-{{ts}}",price:12345,description:"Mô tả S07",imageUrl:"http://x/y.png",category_id:3}]` · 2. `GET /api/products` | 2. sản phẩm mới có đúng `name`, `price` 12345, `description`, `imageUrl`, `category_id` 3 | N → N + 1 |
| C-FR16-S-08 | Lỗi rồi sửa: DB không bị nhiễm dữ liệu từ lần lỗi | 1. import `[hợp lệ A, lỗi]` · 2. import `[hợp lệ A, hợp lệ B]` | 1. 400 · 2. 200 `inserted` 2; tên A xuất hiện **đúng 1 lần** | N → N → N + 2 |

## 3. Bảo mật (Security: SEC-02, SEC-03, SEC-04, SEC-05, payload lớn)

| ID | Mục tiêu | Request | Kỳ vọng (đặc tả) | DB trước → sau |
|---|---|---|---|---|
| C-FR16-SEC-01 | SEC-02: không token | Không header `Authorization`, `products` 1 dòng hợp lệ | **401** | N → N |
| C-FR16-SEC-02 | SEC-02: token sai | `Authorization: Bearer abc.def.ghi` | **401** | N → N |
| C-FR16-SEC-03 | SEC-03: token user thường | Token của `test@eshop.com` (role `user`), 1 dòng hợp lệ `SEC03-{{ts}}` | **403** | N → N |
| C-FR16-SEC-04 | SEC-03: token có chữ ký bị sửa (đổi `role` trong payload thành `admin`, giữ chữ ký cũ) | Token user đã sửa payload | **401** | N → N |
| C-FR16-SEC-05 | SEC-05: SQLi trong `name` | `[{"name":"SEC05'); DROP TABLE products; --{{ts}}","price":1000}]` | 200; `inserted` 1; tên được lưu **nguyên văn**; `GET /api/products` vẫn hoạt động (bảng còn nguyên) | N → N + 1 |
| C-FR16-SEC-06 | SEC-05: SQLi trong `category_id` | `[{"name":"SEC06-{{ts}}","price":1000,"category_id":"1; DROP TABLE products"}]` | 400 (danh mục không hợp lệ); bảng còn nguyên | N → N |
| C-FR16-SEC-07 | SEC-04 (ghi chú cho UI): HTML trong `name` | `[{"name":"<script>alert('SEC07')</script>","price":1000}]` | 200; lưu nguyên văn; UI phải escape khi hiển thị (ngoài phạm vi API) | N → N + 1 |
| C-FR16-SEC-08 | SEC-04 (ghi chú): HTML trong `description` | `[{"name":"SEC08-{{ts}}","price":1000,"description":"<img src=x onerror=alert(1)>"}]` | 200; lưu nguyên văn | N → N + 1 |
| C-FR16-SEC-09 | Payload lớn: 1.000 dòng hợp lệ | `products` 1.000 dòng `SEC09-{{ts}}-<i>` | 200; `inserted` 1.000; phản hồi trong 10 s | N → N + 1.000 |

## 4. Schema response (Schema)

**JSON Schema** (API spec 6.3 không mô tả response; SRS FR-16: "báo cáo rõ ràng: bao nhiêu dòng thành công, bao nhiêu dòng lỗi và lý do"):

`IMPORT_REPORT`:
```json
{
  "type": "object",
  "required": ["message", "inserted", "errors"],
  "properties": {
    "message":  { "type": "string" },
    "inserted": { "type": "integer", "minimum": 0 },
    "errors":   { "type": "array", "items": { "type": "string", "minLength": 1 } }
  }
}
```

`ERROR`:
```json
{ "type": "object", "required": ["error"], "properties": { "error": { "type": "string", "minLength": 1 } } }
```

| ID | Response được kiểm | Request | Kỳ vọng (đặc tả) |
|---|---|---|---|
| C-FR16-SC-01 | 200 thành công | 2 dòng hợp lệ | 200; `Content-Type` JSON; khớp `IMPORT_REPORT` |
| C-FR16-SC-02 | 200: số liệu báo cáo | Như SC-01 | `inserted` = 2; `errors` = `[]` |
| C-FR16-SC-03 | Có dòng lỗi: báo cáo + rollback | `[hợp lệ, {name:"",price:1000}, {name:"SC03c",price:-1}]` | 400; khớp `IMPORT_REPORT`; `inserted` = **0**; `errors` có **2** phần tử (dòng 2 và dòng 3) |
| C-FR16-SC-04 | 400 `products` rỗng | `{"products":[]}` | 400; khớp `ERROR` |
| C-FR16-SC-05 | 401 không token | Không `Authorization` | 401; khớp `ERROR` |
| C-FR16-SC-06 | 403 token user | Token `test@eshop.com` | 403; khớp `ERROR` |
| C-FR16-SC-07 | Mỗi lỗi nêu **lý do** | `[{name:"",price:1000},{name:"SC07",price:0}]` | 400; mỗi phần tử `errors` nêu được lý do riêng (tên rỗng / giá không dương) |
