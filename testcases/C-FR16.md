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
