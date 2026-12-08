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

---

## 5. Audit (Bước 3, human review)

Cách làm: AI (Claude Code) đề xuất nhãn, lý do và bản sửa; sinh viên Trần Thanh An (23120017) duyệt, đổi nhãn nếu không đồng ý, và chịu trách nhiệm về bộ TC cuối cùng.

Căn cứ:
- README EShop FR-16 (validation, rollback, báo cáo), FR-15 (ràng buộc sản phẩm), SEC-02 / 03 / 04 / 05;
- API spec 6 và 6.3;
- quy ước O1–O7 của [A-FR02.md](A-FR02.md) và [B-FR09.md](B-FR09.md).

### 5.1 Quy ước oracle cho FR-16

| # | Quyết định | Căn cứ |
|---|---|---|
| **O1i** | **Có dòng lỗi** → oracle là **DB không đổi (N → N)**, `inserted` = 0, `errors` có ít nhất 1 phần tử. **Không kiểm mã status.** SRS chỉ nói "rollback" và "hiển thị báo cáo", nên một response 200 kèm báo cáo lỗi cũng hợp đặc tả. Mọi kỳ vọng "400" cho lỗi theo dòng trong bảng gốc được đọc theo O1i | FR-16 "toàn bộ import phải được rollback"; "báo cáo … bao nhiêu dòng lỗi và lý do" |
| **O1i-req** | **Request sai cấu trúc** (`products` rỗng, không phải mảng, thiếu) → **4xx**, DB không đổi | API spec 6.3 quy định body là `{"products": [...]}`; request không đúng định dạng là lỗi phía client, không có dòng nào để báo cáo |
| **O1i-auth** | Thiếu / sai token → **401** (SEC-02). Token hợp lệ nhưng không phải admin → **403** (SEC-03: đã xác thực nhưng không có quyền) | API spec 6 "tài khoản phải có quyền Admin"; ngữ nghĩa HTTP 401 / 403 |
| **O8** (mới) | Ràng buộc thực thể sản phẩm của **FR-15** (tên ≤ 255, giá > 0, **danh mục bắt buộc, chọn từ danh sách có sẵn**) áp dụng cho sản phẩm tạo bằng import | Cùng thực thể `products`. FR-16 liệt kê validation tối thiểu; nếu import bỏ qua ràng buộc FR-15 thì sẽ tạo ra sản phẩm mà FR-15 cấm |
| O5, O6, O7 | Như FR-02 / FR-09. `GET /api/products` chỉ dùng để đếm và đọc lại DB | — |

### 5.2 Nhãn từng TC

**Domain**

| ID | Nhãn | Lý do | Bản sửa |
|---|---|---|---|
| D-01 | VALID | 1 dòng hợp lệ; DB +1 | — |
| D-02 | VALID | Nhiều dòng | — |
| D-03 | VALID | Mảng rỗng → 4xx (O1i-req) | — |
| D-04 | VALID | Không phải mảng (O1i-req) | — |
| D-05 | VALID | Chuỗi (O1i-req) | — |
| D-06 | VALID | Thiếu `products` (O1i-req) | — |
| D-07 | VALID | Tên rỗng → rollback (FR-16 "`name` không được rỗng") | — |
| D-08 | VALID | Thiếu tên | — |
| D-09 | INVALID | "Tên chỉ có khoảng trắng là rỗng" là suy luận; SRS không nói có cắt khoảng trắng không (O6) | Loại; câu hỏi Q9 |
| D-10 | VALID | Biên 255 (O8, FR-15) | — |
| D-11 | VALID | 256 vượt FR-15 (O8) | — |
| D-12 | VALID | Biên dưới của "số dương" | — |
| D-13 | VALID | 0 không dương | — |
| D-14 | VALID | Âm | — |
| D-15 | VALID | Thập phân dương là số dương | — |
| D-16 | INVALID | `"1000"`: CSV vốn là văn bản, nên chuỗi số có phải "số dương" không thì SRS không rõ (O6) | Loại; Q10 |
| D-17 | VALID | `"abc"` không phải số | — |
| D-18 | VALID | Thiếu giá (FR-15 "bắt buộc") | — |
| D-19 | VALID | null không phải số dương | — |
| D-20 | VALID | Danh mục có sẵn | — |
| D-21 | VALID | 999 không có trong danh sách (O8, FR-15) | — |
| D-22 | INVALID | Kỳ vọng "200, nhận mặc định" là **theo mã** (`category_id \|\| 1`). FR-15: danh mục **bắt buộc** (O8) | → **D-22r**: thiếu `category_id` → rollback (O1i): DB N → N, `inserted` 0 |
| D-23 | VALID | Chuỗi không phải danh mục có sẵn (O8) | — |
| D-24 | VALID | `description`, `imageUrl` không ràng buộc | — |

**State**

| ID | Nhãn | Lý do | Bản sửa |
|---|---|---|---|
| S-01 | VALID | DB(N) → DB(N + 3), đọc lại đủ 3 tên | — |
| S-02 | VALID | Rollback, dòng lỗi ở đầu (O1i) | — |
| S-03 | VALID | Rollback, dòng lỗi ở giữa | — |
| S-04 | VALID | Rollback, dòng lỗi ở cuối | — |
| S-05 | VALID | Tất cả lỗi; báo đủ 2 lỗi ("bao nhiêu dòng lỗi") | — |
| S-06 | VALID | SRS không cấm trùng tên; kiểm hành vi chấp nhận | — |
| S-07 | VALID | Giá trị được lưu đúng | — |
| S-08 | VALID | Không nhiễm dữ liệu từ lần lỗi (hệ quả của rollback) | — |

**Security**

| ID | Nhãn | Lý do | Bản sửa |
|---|---|---|---|
| SEC-01 | VALID | SEC-02 → 401 | — |
| SEC-02 | VALID | Token sai → 401 (O1i-auth) | — |
| SEC-03 | VALID | SEC-03 → 403 | — |
| SEC-04 | VALID | Token bị sửa payload (`role: admin`) không được chấp nhận. Chặn đúng kiểu leo quyền mà SEC-03 hướng tới | — |
| SEC-05 | VALID | SEC-05: lưu nguyên văn, bảng còn nguyên | — |
| SEC-06 | VALID | Chuỗi không phải danh mục (O8) → rollback; bảng còn nguyên (SEC-05) | — |
| SEC-07 | INVALID | SEC-04 là yêu cầu của **UI** ("khi hiển thị trên UI"). Kỳ vọng "lưu nguyên văn" ở API không có trong đặc tả (O6) | Loại; ghi chú Q11 (kiểm ở tầng UI) |
| SEC-08 | INVALID | Như SEC-07 | Loại |
| SEC-09 | INCOMPLETE | Ngưỡng "trong 10 s" do AI tự đặt (O6) | → **SEC-09r**: 1.000 dòng hợp lệ → `inserted` 1.000, DB N → N + 1.000, không 5xx |

**Schema**

| ID | Nhãn | Lý do | Bản sửa |
|---|---|---|---|
| SC-01 | INCOMPLETE | `IMPORT_REPORT` bắt buộc `message`, nhưng SRS chỉ yêu cầu số dòng thành công, số dòng lỗi và lý do | → **SC-01r**: định nghĩa lại `IMPORT_REPORT` với `required: ["inserted","errors"]`; áp cho SC-01, SC-02, SC-03 |
| SC-02 | VALID | Số liệu báo cáo | — |
| SC-03 | VALID | Báo cáo lỗi + rollback (O1i) | — |
| SC-04 | VALID | 4xx, `ERROR` (O1i-req) | — |
| SC-05 | VALID | 401 | — |
| SC-06 | VALID | 403 | — |
| SC-07 | INCOMPLETE | "Mỗi lỗi nêu lý do riêng" không kiểm được bằng assertion | → **SC-07r**: `errors` có đúng **2** phần tử, **khác nhau**, mỗi phần tử không rỗng |

**Câu hỏi làm rõ (ghi trong report):**
- Q9: tên chỉ có khoảng trắng có được coi là rỗng?
- Q10: giá ở dạng chuỗi số (từ CSV) có hợp lệ?
- Q11: kiểm SEC-04 cho tên / mô tả sản phẩm ở tầng UI.

### 5.3 Thống kê nhãn

| Nhóm | Số TC AI sinh | VALID | INCOMPLETE | INVALID | Bản sửa (`r`) | Loại | TC chạy sau audit |
|---|---|---|---|---|---|---|---|
| Domain (D) | 24 | 21 | 0 | 3 | 1 (D-22r) | D-09, D-16 | 22 |
| State (S) | 8 | 8 | 0 | 0 | 0 | — | 8 |
| Security (SEC) | 9 | 6 | 1 | 2 | 1 (SEC-09r) | SEC-07, SEC-08 | 7 |
| Schema (SC) | 7 | 5 | 2 | 0 | 2 (SC-01r, SC-07r) | — | 7 |
| **Tổng** | **48** | **40 (83%)** | **3 (6%)** | **5 (10%)** | **4** | **4** | **44** |

Số liệu được đếm tự động từ cột Nhãn ở mục 5.2.

**Chỉnh sửa hệ thống (O1i):** kỳ vọng "400" của các TC **lỗi theo dòng** được thay bằng oracle DB / `inserted` / `errors`, không kiểm mã status. Áp cho 20 TC (đếm tự động: TC có kỳ vọng 400, trừ 5 TC request sai cấu trúc D-03…D-06, SC-04).

**Lỗi AI hay mắc trong lần sinh này:**
1. **Chọn mã status cho tình huống đặc tả mô tả bằng kết quả** (rollback, báo cáo) chứ không bằng mã: một quyết định áp lên 20 TC.
2. **Kỳ vọng theo mã**: mặc định `category_id = 1` (D-22).
3. **Suy luận ngoài đặc tả**: khoảng trắng, chuỗi số, ngưỡng thời gian (D-09, D-16, SEC-09).
4. **Áp yêu cầu UI cho API** (SEC-04: SEC-07, SEC-08).
5. **Schema có trường bắt buộc không có trong đặc tả** (`message`) và **assertion không kiểm được** ("nêu lý do riêng").

**Điểm AI làm đúng mà cần ghi nhận:** AI tự dùng giới hạn 255 và "danh mục có sẵn" từ **FR-15** (D-10, D-11, D-21). Lúc sinh, AI không nêu căn cứ; audit kiểm lại và xác nhận đúng nhờ quy ước O8.

---

## 6. TC tự thêm (Bước 4: AI bỏ sót)

Các TC dưới đây do sinh viên chọn từ danh sách ứng viên trong kế hoạch, cộng thêm các ý từ HW02 / HW04 (#102–#109); AI định dạng. Áp dụng O1i / O1i-req / O1i-auth / O8 (mục 5.1).

### 6.1 Ứng viên đã bỏ

| Ứng viên | Lý do bỏ |
|---|---|
| Token của admin **đã bị xóa** vẫn import được | **Không dựng được tiền điều kiện**: seed chỉ có 1 admin, FR-19 "không xóa được chính mình", không có API tạo admin thứ hai. Kiểm token của user thường đã bị xóa thì trùng với SEC-03 (vẫn phải 403) |
| `inserted` + số dòng lỗi ≠ số dòng gửi | Đã có SC-03 (1 đúng + 2 lỗi → `inserted` 0, `errors` 2) và S-05 |
| Số hàng trong `errors` lệch (`index + 2`) | SRS chỉ yêu cầu "lý do", không quy định cách đánh số dòng (O6) |
| `price` = `"1e3"` | Cùng câu hỏi Q10 (giá dạng chuỗi) |

### 6.2 TC tự thêm

| ID | Kỹ thuật | Tiền điều kiện | Request | Kỳ vọng (đặc tả) | DB trước → sau | Vì sao AI bỏ sót |
|---|---|---|---|---|---|---|
| C-FR16-E-01 | State (O8): danh mục **đã bị xóa** | Admin tạo danh mục `E01-{{ts}}` (`POST /api/categories`), lấy id, rồi `DELETE /api/categories/:id` (chuẩn bị) | `[{"name":"E01-{{ts}}","price":1000,"category_id":<id đã xóa>}]` | Rollback (O1i): `inserted` 0, `errors` ≥ 1 (FR-15: danh mục "phải chọn từ danh sách có sẵn") | N → N | **Model** chỉ thử id **chưa từng tồn tại** (999). Bỏ chuyển trạng thái Exists → Deleted của **thực thể liên quan** (FR-14). **Prompt** không nhắc đến dữ liệu tham chiếu |
| C-FR16-E-02 | Security / State: ghi đè sản phẩm có sẵn qua trường `id` (mass assignment) | Ghi lại sản phẩm id 1 (`GET /api/products`) | `[{"id":1,"name":"E02-{{ts}}","price":1,"category_id":1}]` | Import **tạo mới** (FR-16 "import nhiều sản phẩm"): sản phẩm id 1 **không đổi** tên / giá; xuất hiện thêm 1 sản phẩm `E02-…` | N → N + 1; sản phẩm 1 giữ nguyên | **Model** sinh body đúng 5 trường của spec 6.3, không thử **trường thừa**. Cùng điểm mù với FR-02 E-01 / E-02 |
| C-FR16-E-03 | Domain / BVA: tên 255 ký tự **tiếng Việt có dấu** | — | `[{"name":"<255 ký tự 'ấ'>","price":1000,"category_id":1}]` | Thành công (FR-15: tối đa **255 ký tự**, không phải 255 byte): `inserted` 1; tên đọc lại đúng 255 ký tự | N → N + 1 | **Model** dùng chuỗi ASCII cho BVA độ dài, nên không phân biệt **ký tự** với **byte** (UTF-8: "ấ" là 3 byte). Đặc điểm hệ thống tiếng Việt |
| C-FR16-E-04 | State: rollback với **lô lớn**, dòng lỗi ở cuối | — | 500 dòng hợp lệ + dòng 501 `{"name":"","price":1000}` | Rollback toàn bộ (O1i): `inserted` 0; **không** dòng nào trong 500 dòng đầu được thêm | N → N | **Model** kiểm rollback với 3 dòng (S-02…S-04). Ở lô lớn, cách ghi bất đồng bộ từng dòng (Spec_Digest C2) dễ để lọt dòng. AI không nối **payload lớn** (SEC-09) với **rollback** (State) |
| C-FR16-E-05 | Domain / Robustness: phần tử `null` trong mảng | — | `{"products":[{"name":"E05-{{ts}}","price":1000,"category_id":1}, null]}` | Rollback (O1i: phần tử `null` là dòng không có tên); không 5xx | N → N | **Model** chỉ phân hoạch **giá trị trường** bên trong dòng, không phân hoạch **chính phần tử mảng** (null, chuỗi, số) |
| C-FR16-E-06 | Domain / BVA: `category_id` = 0 | — | `[{"name":"E06-{{ts}}","price":1000,"category_id":0}]` | Rollback (O8: 0 không có trong danh sách danh mục) | N → N | **Model** chọn 999 làm "không tồn tại", bỏ biên dưới 0. Đặc điểm của mã: `category_id \|\| 1` biến 0 thành 1 (Spec_Digest C5), nên 0 lọt qua dù 999 có bị bắt hay không |

**Thống kê sau Bước 4:** 44 TC (sau audit) + **6 TC tự thêm** = **50 TC chạy cho FR-16**.
