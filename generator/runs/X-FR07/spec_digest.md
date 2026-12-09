# Spec digest — FR-07 Giỏ hàng: `POST /api/cart` (đọc lại bằng `GET /api/cart`)

Nguồn: `../eshop-sut/api_specification.md` mục 4 (đầu mục 4, 4.1, 4.2); `../eshop-sut/README.md` FR-07 (và FR-06, FR-08 chỉ ở chỗ trích dẫn), bảng SEC-01…07.
Mã sinh viên: `23120017` (header `X-Student-Id`). Tiền tố ID: `X-FR07`. Ngưỡng: 35 TC AI sinh.

## 1. Endpoint

| Endpoint | Vai trò | Đặc tả nêu |
|---|---|---|
| `POST /api/cart` | API được test | Header `Authorization: Bearer <token>` (mục 4). Body JSON `{id, name, price, quantity}` (4.2). **Không nêu response, status, mã lỗi.** |
| `GET /api/cart` | API được test (đọc lại trạng thái) | Header Bearer. **Không nêu dạng response.** |
| `POST /api/register`, `POST /api/login` | Chỉ để chuẩn bị dữ liệu (O5) | 1.1, 1.2: 200, login trả `token` |

SRS FR-07 (chỉ phần áp vào API): *"Thêm cùng một sản phẩm vào giỏ sẽ tăng số lượng, không tạo dòng mới."* Các ý khác của FR-07 (cột hiển thị, dialog, nút, nhãn "Tổng cộng", ảnh minh họa) là UI → ngoài phạm vi API.
SRS FR-06: ô số lượng *"chỉ nhận số nguyên dương, tối thiểu là 1"*.

## 2. Tham số → lớp tương đương / biên (`meta.params`)

| Tham số | Lớp hợp lệ | Lớp không hợp lệ |
|---|---|---|
| `id` (mã sản phẩm) | `V-id-exist` (sản phẩm có trong catalog, ví dụ 1) | `I-id-missing`, `I-id-notexist` (99999), `I-id-zero`, `I-id-negative`, `I-id-string` ("abc"), `I-id-null`, `I-id-decimal` (1.5) |
| `quantity` | `V-qty-min` (1, biên dưới), `V-qty-typical` (2), `V-qty-large` (1000000, không có biên trên trong đặc tả) | `I-qty-zero` (0 = min−1), `I-qty-negative` (−1), `I-qty-decimal` (1.5), `I-qty-string` ("2"/"abc"), `I-qty-null`, `I-qty-missing` |
| `price`, `name` (client gửi) | `V-client-price-match` (đúng giá catalog) | `I-client-price-tamper` (giá sai, ví dụ 1), `I-client-price-negative` |
| Body | `V-body-json` | `I-body-malformed` (JSON hỏng), `I-body-empty` (`{}`), `I-ctype-wrong` (`text/plain`) |
| Giá trị đặc biệt | `V-name-unicode` (tên tiếng Việt có dấu) | — |

## 3. Máy trạng thái của giỏ (một user) (`meta.transitions`)

| ID | Chuyển | Căn cứ |
|---|---|---|
| `T-init-empty` | User mới → giỏ rỗng | Ngầm định |
| `T-add-new` | Rỗng → 1 dòng (id, quantity đúng như gửi) | 4.2 |
| `T-add-same-merge` | Thêm lại cùng `id` → vẫn 1 dòng, quantity cộng dồn | FR-07 |
| `T-add-other` | Thêm `id` khác → 2 dòng | 4.2 + FR-07 |
| `T-reject-unchanged` | Request bị từ chối (đầu vào sai / không token) → giỏ không đổi | O2/O3 |
| `T-merge-repeat` | Thêm cùng `id` 3 lần → 1 dòng, quantity = tổng | FR-07 (idempotency của việc gộp) |

Ngoài phạm vi: "checkout xóa giỏ" (FR-08) cần `POST /api/checkout`, không thuộc endpoint được phép chuẩn bị → ghi câu hỏi, không sinh TC.

## 4. SEC áp dụng (`meta.sec_applicable`)

| SEC | Áp dụng? | Lý do |
|---|---|---|
| SEC-02 | ✔ | Mục 4 yêu cầu Bearer: không token / token sai / token hỏng chữ ký → từ chối |
| SEC-05 | ✔ | `id`, `name` có thể đi vào truy vấn CSDL (tra sản phẩm) → payload SQLi không gây lỗi SQL / 500 |
| SEC-03 | ✔ (dạng mở rộng) | Quyền / chủ sở hữu lấy từ token, không từ client: gửi `user_id` của người khác (mass assignment / IDOR) không ghi vào giỏ người khác |
| SEC-04 | ✘ | Yêu cầu escape ở UI, không kiểm được ở API |
| SEC-01, SEC-06, SEC-07 | ✘ | Mật khẩu / hồ sơ / OTP — không liên quan giỏ hàng |

IDOR: giỏ của user A không xuất hiện khi user B gọi `GET /api/cart`.

## 5. Schema (`meta.schemas`)

| Tên | Dùng cho | Đề xuất |
|---|---|---|
| `CART` | `GET /api/cart` 200 | mảng; mỗi phần tử có `id` (number), `quantity` (integer ≥ 1) |
| `ADD_OK` | `POST /api/cart` thành công | object (đặc tả không nêu trường → chỉ kiểm là object) |
| `ERROR` | mọi lỗi 4xx | `{ "error": string }` |

## 6. Đặc tả bỏ ngỏ → quy ước oracle đề xuất (⛔ Cổng 1)

| # | Điểm bỏ ngỏ | Đề xuất quy ước oracle | Căn cứ |
|---|---|---|---|
| G1 | Status thành công của `POST /api/cart` | **200** | Thống nhất với 1.1/1.2 (spec dùng 200 OK cho thành công) |
| G2 | Đầu vào sai (thiếu/sai kiểu/null/0/âm/thập phân/JSON hỏng/`{}`) | **400** | O2 |
| G3 | Không token / token sai | **401** | SEC-02, O2 |
| G4 | `id` đúng kiểu nhưng không tồn tại | **404** | O2 (tài nguyên tham chiếu không có) |
| G5 | `quantity` hợp lệ | Số nguyên ≥ 1; không có biên trên → 1000000 **được nhận (200)**; ghi câu hỏi làm rõ về giới hạn tồn kho | FR-06 |
| G6 | `quantity` thiếu | **400** (không tự mặc định 1) | Body 4.2 liệt kê `quantity`; O2 |
| G7 | `price`/`name` do client gửi | Server **không tin** giá client: `GET /api/cart` trả `price` = giá catalog (id 1 → 30000000) hoặc không lưu giá client. Oracle: `items[i].price` ≠ giá sai đã gửi, = giá catalog | FR-08 "backend tự tính lại tổng tiền, không chấp nhận giá client" |
| G8 | `Content-Type` sai | **400** (hoặc 415). Đề xuất **4xx** có ghi lý do | O2 |
| G9 | Dạng `GET /api/cart` | Mảng các dòng, mỗi dòng có `id`, `quantity` (dùng để đọc lại) | Body 4.2 |
| G10 | Body lỗi | `{ "error": string }`, không lộ stack/SQL, không 500 | O3 |
| G11 | Trường thừa (`user_id`, `role`) | Bị bỏ qua: request 200, dòng ghi vào giỏ của **chủ token** | SEC-03 tinh thần, O1 |

**Câu hỏi làm rõ (không làm oracle):** giới hạn trên của `quantity`/tồn kho; có giới hạn số dòng giỏ không; giỏ có xóa sau checkout (FR-08) — ngoài phạm vi endpoint được phép.

## 7. Quyết định của người duyệt

Cổng 1 — người duyệt chốt (2026-12-09):

| Quy ước | Quyết định | Ai quyết |
|---|---|---|
| G3 | Không token / token sai → **401** (SEC-02) | Người duyệt |
| G2 + G4 | Đầu vào sai (thiếu trường, sai kiểu, `quantity ≤ 0`, **sản phẩm không tồn tại**) → **400**, giỏ không đổi. *(Sửa đề xuất 404 của AI thành 400.)* | Người duyệt |
| G1 | Thêm thành công → **200**; kiểm lại bằng `GET /api/cart`: cùng sản phẩm thì tăng `quantity`, không tạo dòng mới (FR-07) | Người duyệt |
| G7 | Giá trong giỏ = giá sản phẩm trong hệ thống, không lấy từ client | Người duyệt |
| IDOR | Giỏ của user này không thấy được từ user khác | Người duyệt |
| G5 | Giới hạn trên `quantity`: đặc tả không nêu → **không làm oracle**, chỉ ghi câu hỏi làm rõ. Lớp `V-qty-large` bị bỏ khỏi `meta.params` | Người duyệt |
| G6, G9, G10, G11 | Giữ đề xuất của AI (thiếu `quantity` → 400; `GET` trả mảng dòng `{id, quantity}`; lỗi `{error: string}`, không 500/stack; `user_id`/`role` thừa bị bỏ qua) | AI đề xuất, người duyệt không phản đối |
| G8 | `Content-Type` sai → **4xx**: AI đề xuất, người duyệt không nêu riêng; áp quy tắc "đầu vào sai" ở mức lớp 4xx | AI đề xuất |

Câu hỏi làm rõ: giới hạn trên `quantity`/tồn kho; giới hạn số dòng; giỏ có bị xóa sau checkout (FR-08).
