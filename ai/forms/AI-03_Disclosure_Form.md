# AI Use Disclosure Form — HW06

> Mẫu AI-03 (FIT@HCMUS – AI Policy Templates 2026 v1.0), chuyển sang Markdown.

## 1. Course & Student Info

| Field | Value |
|---|---|
| Course | CS423 / CSC13003 – Software Testing |
| Assignment ID | HW06 |
| Assignment Title | API Testing on EShop |
| AI Use Category (1–5) | Category 4 — AI-assisted production (kèm AI-04 Reflective Statement) |
| Date | 09/12/2026 |
| Student name | Trần Thanh An |
| Student ID | 23120017 |

## 2. Disclosure Questions

**1. AI tool(s) used:**
Claude Code (VS Code extension), model Claude Opus 5.5. Không dùng công cụ AI nào khác.

**2. Stage(s) of the assignment where AI was used:**
[x] brainstorming  [x] outlining  [x] drafting  [x] feedback  [x] revision  [x] coding  [x] data analysis  [ ] visual design  [x] other: sinh test case (đề yêu cầu), chạy thử Newman (`reports-trial/`, không nộp), chuyển đặc tả sang OpenAPI.

**3. Main prompts or tasks given to the AI** (nguyên văn; toàn bộ ở `ai/prompt_logs/`):
- "Tiếp: sinh TC CHUYỂN TRẠNG THÁI cho khóa tài khoản theo SRS FR-02 (0→1→2→3 lần sai, khóa 30 s, hết hạn, đúng thì bộ đếm về 0) …"
- "Audit testcases/A-FR02.md: với từng TC gắn VALID / INVALID / INCOMPLETE, lý do dẫn đặc tả (README FR-02, SEC) và sửa TC …"
- "Chạy thử collection bằng Newman với backend vừa khởi động, vào reports-trial/. Phân loại từng TC Fail: do bug SUT (đối chiếu …) …"
- "Làm việc 29 OpenAPI trong lúc tôi vẽ sơ đồ"

**4. Specific parts of the work AI contributed to:**
- **AI sinh:**
  - spec digest;
  - 162 TC cho 3 API (commit nguyên văn `[gen]`);
  - đề xuất nhãn audit;
  - ứng viên TC tự thêm;
  - script sinh Postman collection và Excel;
  - workflow CI;
  - Agent Skill `api-test-generator` và pseudocode;
  - OpenAPI bản gốc;
  - bản nháp các tài liệu: Bug Report, Postman Features, CI/CD Report, report chính, AI Audit, AI Critique.
- **Sinh viên làm:**
  - chọn FR với nhóm, tự commit repo nhóm;
  - gõ prompt từng bước, **duyệt từng nhãn audit** và chọn TC tự thêm;
  - duyệt 14 phát hiện của OpenAPI;
  - **tự chạy Newman chính thức** và data-driven;
  - tự chụp ảnh console `X-Student-Id`, Postman, CI;
  - **tự đăng 5 issue mới, 12 bình luận** kèm ảnh;
  - tạo workspace, mock server, monitor trên Postman;
  - **tự vẽ sơ đồ generator** (AI từ chối vẽ);
  - quay video demo skill;
  - đọc lại tài liệu, chốt AI Critique và tự chấm điểm.

## Student Signature

| Field | Value |
|---|---|
| Student name | Trần Thanh An (23120017) |
| Date | 09/12/2026 |
| Signature | <img src="signature.png" alt="Chữ ký: An" height="60"> |
