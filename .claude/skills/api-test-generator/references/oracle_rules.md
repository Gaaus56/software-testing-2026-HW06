# Quy tắc oracle và lỗi AI hay mắc

Rút ra từ audit 162 TC AI sinh cho 3 API của HW06 (`testcases/A-FR02.md`, `B-FR09.md`, `C-FR16.md`, mục 5). Đưa nguyên văn mục 1 và 2 vào **mọi** prompt sinh TC; mục 3 dùng khi audit.

## 1. Quy ước oracle mặc định (điều chỉnh theo spec digest của từng API)

| # | Quy ước |
|---|---|
| O1 | Kỳ vọng theo **đặc tả** (API spec, SRS FR, SEC), không theo hành vi của mã. Mã chỉ để hiểu cách chuẩn bị dữ liệu |
| O2 | Mỗi TC **một** kỳ vọng kiểm được bằng assertion. Đặc tả bỏ ngỏ mã lỗi thì chốt **một** quy ước trong spec digest (ví dụ "đầu vào sai → 400", "không token → 401") rồi dùng thống nhất, hoặc dùng lớp `4xx` có ghi lý do |
| O3 | Lỗi không được lộ stack trace, đường dẫn máy chủ, câu SQL; không trả 500 cho đầu vào sai |
| O4 | Yêu cầu **không có** trong đặc tả (RFC, ngưỡng thời gian, header bảo mật, `exp` của JWT…) không làm oracle; ghi thành câu hỏi làm rõ / khuyến nghị |
| O5 | Chỉ kiểm qua endpoint của API đang test. Endpoint khác chỉ dùng để **chuẩn bị** dữ liệu (đăng ký, đăng nhập, tạo dữ liệu), khai báo ở `setup_endpoints` |
| O6 | Mỗi TC tự tạo trạng thái của mình (tài khoản riêng qua `{{ts}}`, mã riêng…), không phụ thuộc thứ tự chạy |

## 2. Checklist theo nhóm

| Nhóm | Phải có |
|---|---|
| Domain | Mỗi tham số: lớp hợp lệ, từng lớp không hợp lệ (thiếu trường, rỗng, sai kiểu, null, sai định dạng), biên dưới / trên (min−1, min, max, max+1), giá trị đặc biệt (0, âm, rất lớn, Unicode tiếng Việt), JSON hỏng, sai `Content-Type` |
| State | Mọi chuyển trạng thái trong SRS (cả chuyển hợp lệ và bị cấm), trạng thái sau khi thao tác được **đọc lại** để kiểm, thao tác lặp lại (idempotency), biên thời gian nếu có |
| Security | Áp từng SEC-01…07 nếu liên quan; không token / token sai (SEC-02); user thường gọi API admin (SEC-03); IDOR (thao tác dữ liệu của người khác); SQL injection (SEC-05); mass assignment (gửi trường `role`, `id`, `user_id`, trường nội bộ); không lộ dữ liệu nhạy cảm trong response và JWT |
| Schema | Mỗi status đặc tả nêu: trường bắt buộc, kiểu, không có trường thừa nhạy cảm; body lỗi có dạng thống nhất |

## 3. Lỗi AI hay mắc (dùng khi audit, kèm số lần gặp ở HW06)

| Lỗi | Ví dụ ở HW06 | Nhãn thường gắn |
|---|---|---|
| Kỳ vọng hai nghĩa ("400 / 401", "thành công hoặc từ chối") | 12 TC FR-02 | INCOMPLETE → sửa |
| Tự đặt yêu cầu ngoài đặc tả (RFC 254, ngưỡng ms, `exp`, `X-Powered-By`) | 10 TC FR-02 | INVALID hoặc INCOMPLETE |
| Áp yêu cầu của FR khác (luật mật khẩu đăng ký cho đăng nhập) | 2 TC | INVALID |
| Ra ngoài phạm vi endpoint (gọi API của FR khác để kiểm) | 3 TC | INVALID |
| Trùng lặp giữa các nhóm | 4 TC | INVALID (gộp) |
| Oracle không kiểm được ("thông báo phù hợp") | 2 TC | INCOMPLETE → nêu rõ so với gì |
| Kỳ vọng theo mã thay vì đặc tả (chốt 403 vì mã trả 403) | 1 TC | INCOMPLETE |
| **Bỏ sót**: kết hợp State × Security (vượt khóa bằng biến thể email, reset bộ đếm qua mass assignment), trường thừa, Unicode, `Content-Type`, ký tự điều khiển, dữ liệu nhạy cảm trong JWT | 20 TC tự thêm: 3 bug chỉ TC tự thêm tìm ra (BUG-05, BUG-10, BUG-16), thêm biến thể mới cho 5 bug cũ | Gợi ý ở bước Extend |
