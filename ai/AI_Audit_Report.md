# AI Audit Report — HW06 API Testing on EShop

> Mẫu AI-02 (FIT@HCMUS – AI Policy Templates 2026 v1.0), chuyển sang Markdown.

## 1. Student Information

| Field | Value |
|---|---|
| Student name | Trần Thanh An |
| Student ID | 23120017 |
| Class / Cohort | CSC13003 – Software Testing 2026 |
| Assignment ID | HW06 (HW06-AI-API) |
| Assignment date | 08/12/2026 – 09/12/2026 |
| AI tool(s) used | Claude Code (VS Code extension), model Claude Opus 5.5 (`claude-opus-5-5`) |
| AI used? | [x] Yes  [ ] No |

**Khai báo:** *I use AI tools for the following tasks,* liệt kê ở các bảng dưới.
- Nhật ký đầy đủ của từng lần tương tác (tên tool, ngày giờ, prompt nguyên văn, output dạng chữ) nằm trong phụ lục `ai/prompt_logs/23120017_HW06_prompt_log.md`. File này được xuất tự động từ transcript bằng skill `ai-audit-log`.
- Phụ lục có trong file zip nộp Moodle nhưng **không đẩy lên repo public**, vì đề cấm chép prompt giữa sinh viên.
- Output dạng file nằm trong repo `Gaaus56/software-testing-2026-HW06`. Mỗi bước có một commit riêng; bản AI sinh được commit nguyên văn (`[gen]`) trước khi sửa (`[audit]`).

### Các lần tương tác

| # | Thời gian | Prompt (tóm tắt, nguyên văn trong log) | AI làm gì |
|---|---|---|---|
| 1 | 20:40 08/12 | Đọc đề và sheet chọn FR; khởi tạo repo; xuất prompt log; lập kế hoạch từng bước | Đề xuất Gói 3 (FR-02, FR-09, FR-16), khung repo `bc2626f`, kế hoạch 32 việc |
| 2 | 20:57 08/12 | Trích đặc tả 3 API, chia nhỏ commit | `testcases/Spec_Digest.md` (4 commit); kiểm chứng từng chênh lệch đặc tả / mã bằng request thật |
| 3–6 | 21:03–21:11 08/12 | Sinh TC FR-02: phân hoạch miền, chuyển trạng thái, bảo mật, schema | 63 TC, 4 commit `[A-FR02][gen]` |
| 7–8 | 21:12–21:15 08/12 | Audit FR-02, dừng cho sinh viên duyệt; duyệt | Đề xuất nhãn và bản sửa; quy ước oracle O1–O6 |
| 9 | 21:17 08/12 | Tự thêm TC FR-02 | 8 TC Extend kèm lý do AI bỏ sót |
| 10–11 | 21:22–21:24 08/12 | Kế hoạch thiếu FR-09, FR-16; bổ sung đủ chi tiết | Viết lại kế hoạch đầy đủ cả 3 API |
| 12–15 | 21:29–21:36 08/12 | Sinh, audit, duyệt, tự thêm FR-09 | 51 TC, audit (O1c), 6 TC Extend |
| 16–19 | 21:37–21:42 08/12 | Sinh, audit, duyệt, tự thêm FR-16 | 48 TC, audit (O1i), 6 TC Extend |
| 20 | 21:43 08/12 | Chuyển TC sau audit thành Postman collection | `scripts/build_collection.py`, collection 157 request, environment local |
| 21 | 21:50 08/12 | Chạy thử Newman, phân loại TC Fail (bug SUT hay script) | Sửa 2 lỗi script (`bd72a78`); 64 Fail còn lại đều do bug SUT |
| 22–25 | 22:19–22:52 08/12 | Hướng dẫn chụp console `X-Student-Id`; chạy Newman chính thức; kiểm tra và commit | Kiểm ảnh, 3 commit `[run]` (JSON FR-16 nén gzip 86 MB → 1,2 MB) |
| 26–29 | 22:59–23:28 08/12 | Tạo CSV data-driven; hướng dẫn Runner; kiểm tra và commit | `fr02_login_data.csv` 9 dòng; Newman `-d` (Runner Free khóa data file) |
| 30–34 | 23:31 08/12 – 08:42 09/12 | Lập Bug Report và nội dung issue; hướng dẫn chụp và đính ảnh | `docs/Bug_Report.md` 17 bug, 17 ảnh bằng chứng, nội dung issue điền sẵn; **sinh viên tự đăng** #133–#137 và bình luận 12 issue cũ |
| 35–50 | 08:46–09:58 09/12 | Tính năng Postman: import, Example, mock server, monitor, runner; xử lý lỗi Import Failed | Chia đôi collection để tìm nguyên nhân import lỗi (Secret Scanner, UUID); 4 commit sửa; `docs/Postman_Features.md` |
| 51–53 | 10:08–10:20 09/12 | CI/CD: pipeline, run xanh, run đỏ đúng 1 TC, xanh lại | Workflow GitHub Actions, folder Regression 30 TC, `docs/CI_CD_Report.md` |
| 54 | 10:24 09/12 | Excel; Agent Skill; vẽ sơ đồ; kịch bản quay video | `HW06_TestCases.xlsx`, skill `api-test-generator`, pseudocode nháp, kịch bản video. **Từ chối vẽ sơ đồ** (đề yêu cầu tự vẽ), chỉ đưa gợi ý khối |
| 55–56 | 10:36–10:39 09/12 | OpenAPI; duyệt 14 mục audit | `spec/openapi.yaml` (`[spec][gen]`), danh sách 14 lỗi, `[spec][audit]` |
| 57–59 | 10:42–11:07 09/12 | Xin code mẫu draw.io; kiểm tra ảnh sơ đồ 2 lần | **Từ chối viết code sơ đồ**, đưa danh sách khối và thao tác draw.io; nhận xét chữ tràn khung, thiếu nhãn nhánh, thiếu nhánh "Không" ở Cổng 2 |
| 60 | 11:21 09/12 | Hoàn thành việc 30–32 | Pseudocode khớp sơ đồ; report chính; tài liệu AI; README; PDF; git log |
| 61 | 09/12 | Đã quay video (link); thêm chữ ký; xuất lại prompt log; kiểm tra bài; tự chấm 100; lệnh zip | Chèn link video, chữ ký AI-04, kiểm tra repo, PDF, git log, lệnh nén zip |

## 2. Instructions (read before filling)

- Mỗi dòng ở mục 3 ứng với **một artifact** do AI tạo.
- Verdict gồm 3 mức:
  - **VALID:** dùng nguyên;
  - **INCOMPLETE:** dùng được sau khi sửa;
  - **INVALID:** sai, phải bỏ hoặc làm lại.
- Cột Reasoning dẫn ISTQB FL v4.0:
  - §4.2 kỹ thuật hộp đen: EP, BVA, chuyển trạng thái;
  - §1.4 test oracle;
  - §5.5 quản lý lỗi;
  - §6 công cụ.

  Một số dòng dẫn đặc tả EShop (FR, SEC).

## 3. Audit Table — one row per artifact

| # | (1) Prompt + Tool | (2) AI Output | (3) Verdict | (4) Reasoning | (5) Student Fix |
|---|---|---|---|---|---|
| 1 | Claude Code, Prompt 1 | Đề xuất Gói 3, khung repo, kế hoạch | INCOMPLETE | Gói 3 khớp FR đã làm ở HW02 / HW04; kế hoạch bản đầu chỉ chi tiết FR-02 | Yêu cầu bổ sung FR-09, FR-16 (Prompt 10–11); tự chốt với nhóm, tự commit repo nhóm |
| 2 | Prompt 2 | `testcases/Spec_Digest.md` | VALID | Mỗi dòng "đặc tả nói / mã làm" được kiểm bằng request thật trên backend; dẫn đúng issue cũ | Duyệt |
| 3 | Prompt 3–6 | 63 TC FR-02 (4 lượt) | INCOMPLETE | Phủ đủ 4 kỹ thuật (§4.2), nhưng chỉ 43% VALID: 12 kỳ vọng hai nghĩa, 10 yêu cầu ngoài đặc tả, 3 ngoài phạm vi, 4 trùng (§1.4 oracle phải kiểm được) | Audit: 22 bản sửa, 12 loại, 2 gộp → 49 TC |
| 4 | Prompt 7 | Đề xuất nhãn audit FR-02, quy ước O1–O6 | VALID | Mỗi nhãn dẫn FR-02 / SEC; quy ước chốt chỗ đặc tả bỏ ngỏ | **Sinh viên duyệt** từng nhãn (Prompt 8) |
| 5 | Prompt 12 | 51 TC FR-09 | INCOMPLETE | 82% VALID; AI tự lập bảng mã status khi đặc tả không cho mã, áp lên 26 TC | Đổi thành lớp `4xx` (O1c); loại 7 TC |
| 6 | Prompt 16 | 48 TC FR-16 | INCOMPLETE | 83% VALID; AI chọn 400 cho tình huống đặc tả mô tả bằng kết quả (rollback), áp lên 20 TC | Thay bằng oracle DB / `inserted` / `errors` (O1i); loại 4 TC |
| 7 | Prompt 9, 15, 19 | 20 TC tự thêm (8 / 6 / 6) | VALID | Mỗi TC có căn cứ đặc tả và lý do AI bỏ sót; tìm ra 3 bug chỉ TC tự thêm phát hiện (BUG-05, BUG-10, BUG-16) | Chọn ứng viên, bỏ ứng viên không có căn cứ |
| 8 | Prompt 20 | `scripts/build_collection.py` + collection | INCOMPLETE | Chạy thử lộ 2 lỗi script (`user_id` của tài khoản dùng chung; helper không chịu body HTML); Postman từ chối import (UUID sai, chuỗi giống JWT bị Secret Scanner chặn, `mockUrl` chỉ đọc ở environment) | Sửa ở 5 commit `bd72a78`, `738835c`, `b582f7d`, `bb99f61`, `53e9377`; Newman kiểm lại cho kết quả giống hệt |
| 9 | Prompt 21 | Phân loại 64 TC Fail khi chạy thử | VALID | Mỗi Fail được đối chiếu mã `server.js` và issue cũ; 0 Fail do script sau khi sửa (§5.5) | **Sinh viên tự chạy** lần chính thức (Prompt 24–25), kết quả khớp |
| 10 | Prompt 26 | `postman/data/fr02_login_data.csv` + folder DD | VALID | 9 dòng phủ đủ lớp đã phân hoạch; 7 Pass, 2 Fail đúng BUG-01 | Sinh viên chạy Newman `-d` |
| 11 | Prompt 30 | `docs/Bug_Report.md` + nội dung issue | VALID | Mỗi bug có bước tái hiện, response thật, nguyên nhân trong mã, severity theo cây câu hỏi của nhóm (§5.5) | **Sinh viên tự đăng** 5 issue mới và 12 bình luận, đính ảnh |
| 12 | Prompt 35–50 | Hướng dẫn Example, mock, monitor, runner; `docs/Postman_Features.md` | INCOMPLETE | Hướng dẫn sai 3 lần với Postman Desktop thật: bảo bấm ô nhãn màu tưởng là "set active"; không biết Monitor chỉ đọc biến đã sync lên cloud; Runner bản này không có ô chọn environment | Sinh viên chụp màn hình để AI sửa hướng dẫn; dùng biến collection (cách C); sync biến lên cloud → monitor 15/15 |
| 13 | Prompt 51–53 | Workflow CI, folder Regression, `docs/CI_CD_Report.md` | VALID | Run xanh 92/92; run đỏ đúng 1 assertion (A-FR02-D-01); xanh trở lại sau khi bỏ TC minh họa (§6 công cụ CI) | Sinh viên chụp ảnh Actions; nâng action `@v7` khi có cảnh báo Node 20 |
| 14 | Prompt 54 | `scripts/build_excel.py`, `HW06_TestCases.xlsx` | INCOMPLETE | Bản đầu đếm DD-FR02 thành 18 lượt (Newman ghi trùng execution khi dùng `pm.sendRequest`) | Gom theo `cursor.iteration`, đối chiếu lại với README trước khi commit |
| 15 | Prompt 54 | Skill `api-test-generator` (`SKILL.md`, `apigen.py`, references) | INCOMPLETE | `check` báo nhầm TC INCOMPLETE đã xử lý là "hai nghĩa"; `oracle_rules.md` ghi sai "5 bug" chỉ TC tự thêm tìm ra (đúng là 3) | Sửa trước khi commit; **sinh viên quay video demo** trên FR-07 giỏ hàng: tự duyệt 3 cổng (sửa đề xuất 404 → 400 của AI ở cổng 1), 58 TC, 6 bug (`generator/runs/X-FR07/`) |
| 16 | Prompt 54, 57 | Yêu cầu vẽ sơ đồ / code mẫu draw.io | (không tạo) | AI từ chối vì đề yêu cầu sơ đồ **tự vẽ** (§7, §11) | **Sinh viên tự vẽ** trên draw.io; AI chỉ nhận xét ảnh (Prompt 58–59), sinh viên tự sửa |
| 17 | Prompt 60 | `generator/pseudocode.md` | VALID | Từng khối và nhánh quay lại khớp sơ đồ (Cổng 1 → B1, vòng check → B2, Cổng 2 → B5, Cổng 3 → B6, TC sai → B5) | Đối chiếu với sơ đồ |
| 18 | Prompt 55 | `spec/openapi.yaml` bản AI | INCOMPLETE | Hợp lệ cú pháp nhưng chỉ có 200; tiền là `integer`; thiếu `coupon-usage`, bảo mật `apply-coupon`, ràng buộc | Duyệt 14 phát hiện (`docs/OpenAPI_Audit.md`), commit `[spec][audit]` |
| 19 | Prompt 60 | `docs/HW06_Report.md`, AI Critique, form AI-03 / AI-04, README tự chấm | VALID | Số liệu lấy từ Excel / Newman / Bug Report; mỗi con số đối chiếu với file nguồn | Sinh viên đọc lại, chốt điểm tự chấm, **tự ký AI-04** |

## 4. Summary of AI Accuracy

| Metric | Count | Percentage |
|---|---|---|
| Total AI-generated artifacts audited (không tính dòng 16) | 18 | 100 % |
| VALID (correct, accepted as-is) | 9 | 50 % |
| INVALID (wrong; rejected) | 0 | 0 % |
| INCOMPLETE (acceptable after edits) | 9 | 50 % |

**Ở mức test case:**
- 162 TC AI sinh: 109 VALID (67%), 23 INCOMPLETE (14%), 30 INVALID (19%).
- Sau audit còn 137 TC. Sinh viên tự thêm 20 TC, trong đó 3 bug chỉ TC tự thêm tìm ra.

**Tỷ lệ VALID tăng dần qua 3 API:** 43% (FR-02) → 82% (FR-09) → 83% (FR-16), nhờ đưa bài học audit FR-02 vào prompt của FR-09 và FR-16. Bài học này được đóng gói thành `references/oracle_rules.md` của Agent Skill.

## 5. Conclusion — When should AI be used (or not)?

**AI làm nhanh và đúng phần có khuôn mẫu:**
- phân hoạch miền và biên cho từng tham số;
- liệt kê chuyển trạng thái;
- sinh collection Postman / pre-request / test script từ bảng TC;
- workflow CI;
- khung tài liệu.

**AI sai ở ba chỗ:**
1. **Đặc tả bỏ ngỏ:** AI tự chọn mã status, rồi áp một lựa chọn lên hàng chục TC.
2. **Thêm yêu cầu không có trong đặc tả** (RFC, ngưỡng thời gian, header bảo mật) và dùng làm oracle.
3. **Thao tác trên công cụ có giao diện** (Postman Desktop, cloud sync). AI hướng dẫn theo trí nhớ, không theo phiên bản thật.

**Khuyến nghị:**
- Commit bản AI nguyên văn trước khi audit.
- Chốt quy ước oracle trước khi sinh.
- Mỗi TC Fail phải quy được về một dòng mã hoặc một bug.
- Phần cần sáng tạo kiểm thử (kết hợp State × Security, mass assignment) do người làm bài tự nghĩ.
- Bằng chứng (lần chạy chính thức, ảnh, issue, sơ đồ) do người làm bài tự tạo.

## Student Signature

| Field | Value |
|---|---|
| Student name | Trần Thanh An (23120017) |
| Date | 09/12/2026 |
| Signature | <img src="forms/signature.png" alt="Chữ ký: An" height="60"> |
