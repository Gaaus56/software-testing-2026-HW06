# Reflective AI Use Statement — HW06

> Mẫu AI-04 (FIT@HCMUS – AI Policy Templates 2026 v1.0), chuyển sang Markdown. Nộp kèm vì bài khai **AI Category 4**.

## 1. Project & Author Info

| Field | Value |
|---|---|
| Course | CS423 / CSC13003 – Software Testing |
| Project / Capstone title | HW06 – API Testing on EShop |
| Team members (if group) | Bài cá nhân (Gói 3: FR-02, FR-09, FR-16, chốt với nhóm 3 người) |
| Student name | Trần Thanh An |
| Student ID | 23120017 |
| Submission date | 09/12/2026 |

## 2. Reflection Questions

**1. How did AI support your work?**
Tôi dùng Claude Code cho từng bước của pipeline kiểm thử API, mỗi bước một prompt và một commit:
- trích đặc tả;
- sinh test case 4 lượt cho mỗi API;
- đề xuất nhãn audit;
- gợi ý TC bị bỏ sót;
- sinh Postman collection từ bảng TC;
- chạy thử và phân loại kết quả;
- soạn bug report;
- dựng CI;
- đóng gói quy trình thành Agent Skill.

**2. What did you accept, reject, or revise from AI outputs?**
- **Giữ:** spec digest, phần lớn TC FR-09 / FR-16, script sinh collection, workflow CI, bug report (sau khi tự tái hiện).
- **Sửa:** 23 TC INCOMPLETE thành bản `…r` có một kỳ vọng kiểm được. Hai quyết định mã status hệ thống (O1c cho 26 TC, O1i cho 20 TC). 14 điểm của OpenAPI.
- **Loại:** 30 TC INVALID (yêu cầu ngoài đặc tả, ngoài phạm vi endpoint, trùng lặp).
- **Không cho AI làm:** sơ đồ generator, các lần chạy chính thức, đăng issue.

**3. What errors, biases, or limitations did you notice in the AI outputs?**
- Kỳ vọng hai nghĩa không bao giờ Fail.
- Thiên hướng lấp chỗ trống của đặc tả bằng giả định "trông hợp lý" (RFC, ngưỡng thời gian, mã status), rồi áp một giả định lên hàng chục TC.
- Có lúc lấy hành vi của mã làm oracle.
- Mỗi lượt sinh chỉ một kỹ thuật nên bỏ sót các ca kết hợp State × Security.
- Hướng dẫn thao tác Postman Desktop theo trí nhớ, sai với phiên bản thật.
- Đôi khi ghi sai số liệu tổng hợp (ví dụ "5 bug" thay vì 3) nếu không đối chiếu.

**4. How did you verify information, sources, or claims provided by AI?**
- Mỗi nhãn audit được tôi đọc lại cùng đoạn đặc tả được dẫn.
- Mỗi chênh lệch "đặc tả nói / mã làm" và mỗi bug được tái hiện bằng request thật trên backend vừa khởi động.
- Tôi tự chạy Newman chính thức và so với lần chạy thử.
- Mọi số liệu trong report được sinh tự động từ `testcases/*.md` và `reports/newman_*.json` bằng `build_excel.py`, không gõ tay.
- CI phải cho thấy cả run xanh lẫn run đỏ đúng 1 assertion.

**5. What did you learn through this project that you could not have learned by simply accepting AI output?**
- Một test case chỉ có giá trị khi kỳ vọng của nó có thể Fail và truy được về câu chữ của đặc tả.
- Chỗ đặc tả bỏ ngỏ phải được chốt thành quy ước **trước** khi sinh, nếu không AI sẽ chốt thay mình và chốt hàng loạt.
- Bug nghiêm trọng nhất thường nằm ở chỗ giao giữa các kỹ thuật, nơi AI không tự nhìn tới.
- Tôi đã đưa các bài học này vào Agent Skill `api-test-generator`: cổng chốt oracle, bộ kiểm tất định, bước bổ sung TC có danh sách gợi ý.

## 3. AI Categories Used

[ ] Cat. 1 – No AI
[ ] Cat. 2 – AI for preparation only
[x] Cat. 3 – AI for feedback / revision
[x] Cat. 4 – AI-assisted production
[ ] Cat. 5 – AI-integrated work

## 4. Author Signature

By signing below, I confirm that this reflective statement is honest and accurately represents how AI was used in this project. I take full intellectual responsibility for the final submission.

| Field | Value |
|---|---|
| Student name (printed) | Trần Thanh An |
| Student ID | 23120017 |
| Class / Cohort | CSC13003 – Software Testing 2026 |
| Course | CS423 / CSC13003 – Software Testing |
| Instructor | Dr. Lam Quang Vu / Dr. Tran Duy Hoang / MSc. Tran Thi Bich Hanh / MSc. Truong Phuoc Loc / MSc. Ho Tuan Thanh |
| Date | 09/12/2026 |
| Signature | <img src="signature.png" alt="Chữ ký: An" height="60"> |
