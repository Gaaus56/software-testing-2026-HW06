---
name: ai-audit-log
description: Xuất log phiên Claude Code (file .jsonl) thành prompt log Markdown (tool, ngày giờ VN, prompt nguyên văn, phần trả lời bằng chữ) để làm phụ lục AI Audit Report của HW06. Dùng cuối mỗi phiên làm bài, hoặc khi được yêu cầu "xuất log", "audit log", "prompt log".
---

# Xuất log AI cho AI Audit Report (HW06)

1. Transcript của phiên nằm ở `~/.claude/projects/<tên-thư-mục-làm-việc>/*.jsonl`. Chọn file của phiên hiện tại.
2. Chạy:
   ```
   python -I .claude/skills/ai-audit-log/export_log.py <file.jsonl> ai/prompt_logs/23120017_HW06_prompt_log.md "Prompt Log — Trần Thanh An (23120017) — HW06" --since 2026-12-08T13:40:00Z
   ```
   - `--since` là mốc bắt đầu HW06 (UTC), tức 20:40 08/12/2026 giờ VN. Prompt của các bài trước trong cùng transcript bị bỏ qua.
   - Script chỉ giữ prompt do sinh viên gõ và phần trả lời bằng chữ. Nó bỏ message hệ thống, ngữ cảnh IDE, lời gọi tool và bản tóm tắt tự sinh khi phiên bị nén ngữ cảnh.
3. Mở file vừa tạo, kiểm tra không có dữ liệu nhạy cảm. Không sửa nội dung prompt.
4. Prompt log **không** được đẩy lên GitHub (đã có trong `.gitignore`), vì đề cấm chép prompt giữa sinh viên. File vẫn nằm trong thư mục repo để đưa vào file zip nộp Moodle.
