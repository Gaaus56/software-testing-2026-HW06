# Kết quả bộ kiểm — FR-07 Giỏ hàng — POST /api/cart (đọc lại bằng GET /api/cart) (X-FR07)

- TC AI sinh: **55** (Domain 22, State 12, Security 15, Schema 6); TC tự thêm: **5**
- Nhãn: VALID 50, INCOMPLETE 3, INVALID 2
- Độ phủ (lớp tương đương, chuyển trạng thái, SEC, schema): **36/36**
- Lỗi: **0**, cảnh báo: **3**

## Cảnh báo (người duyệt xem khi audit)

- ORACLE_YẾU X-FR07-SEC-14: 2xx nhưng không kiểm body
- TRÙNG_REQUEST X-FR07-SC-02r giống X-FR07-SC-02 (cùng chuỗi request)
- TRÙNG_REQUEST X-FR07-SC-06r giống X-FR07-SC-06 (cùng chuỗi request)

Không có lỗi: bộ TC đạt điều kiện để audit / xuất collection.
