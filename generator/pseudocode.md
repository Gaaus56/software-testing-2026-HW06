# AI-driven API test generator — pseudocode

Sơ đồ (tự vẽ): [diagram.png](diagram.png). Hiện thực: Agent Skill [`.claude/skills/api-test-generator/`](../.claude/skills/api-test-generator/SKILL.md), công cụ [`apigen.py`](../.claude/skills/api-test-generator/scripts/apigen.py). Video demo: [YouTube](https://youtu.be/6XLXPMBWsFI), kết quả [`runs/X-FR07/`](runs/X-FR07/summary.md).

Ký hiệu: `LLM(...)` = gọi mô hình (Claude Code), `HUMAN(...)` = cổng người duyệt (chặn đến khi có quyết định), `TOOL(...)` = chương trình tất định (không dùng LLM).

## Cấu trúc dữ liệu

```text
SpecDigest  = { endpoints, setup_endpoints, params[{name, classes[]}], transitions[{id, desc}],
                sec_applicable[], schemas{name: JSONSchema}, open_points[{point, proposed_rule}], oracle_rules[] }
TestCase    = { id, group ∈ {Domain, State, Security, Schema, Extend}, technique, covers[], title, basis,
                steps[{method, path, auth, body, expect_status?}], expect{status, has, not_has, equals, types, schema},
                label ∈ {∅, VALID, INCOMPLETE, INVALID}, audit_reason, fix_id, why_missed }
CheckReport = { errors[], warnings[], coverage = covered / required, counts }
RunResult   = { tc_id, passed, failed_assertions[] }
```

## Chương trình chính

Mỗi nhãn `[...]` trong chú thích là tên khối trên sơ đồ. Thứ tự và các nhánh quay lại giữ đúng như sơ đồ.

```text
function GENERATE_API_TESTS(spec_file, srs_file, api, student_id, prefix, min_ai = 35):
    # [Bắt đầu] → [Input: đặc tả API, SRS, tên API, MSSV, mã prefix]
    text ← EXTRACT_SECTIONS(spec_file, srs_file, api)                     # API spec + SRS FR + SEC
    out_dir ← "generator/runs/" + prefix

    # [B1. Đọc đặc tả → tạo spec digest] ⇄ [Cổng 1: người duyệt quy ước oracle?]
    feedback ← ∅
    repeat:
        digest ← LLM("Trích endpoint, tham số → lớp EP/BVA, máy trạng thái, SEC áp dụng, schema,
                      các điểm đặc tả bỏ ngỏ kèm quy ước oracle đề xuất", text, feedback)
        ok, feedback ← HUMAN_REVIEW(digest.open_points, digest.oracle_rules)   # ⛔ cổng 1
    until ok                                                              # Không → quay về B1
    # Có → B2

    round ← 0
    repeat:
        # [B2. Sinh test case qua 4 lượt riêng: phân hoạch/biên, trạng thái, bảo mật, schema/lỗi]
        if round = 0:
            tcs ← []
            for group in [Domain, State, Security, Schema]:
                tcs += GENERATE_GROUP(group, digest)
        else:                                                             # chỉ sinh lại nhóm có lỗi
            for group in GROUPS_WITH_ERRORS(report):
                tcs ← REPLACE_GROUP(tcs, group, GENERATE_GROUP(group, digest, feedback = report.errors[group]))
        WRITE(out_dir + "/tcs.json", tcs)                                 # [tcs.json]

        # [B3. apigen check (kiểm ID, trường, độ phủ)]
        report ← TOOL_CHECK(tcs, digest, min_ai)
        round ← round + 1
    until not (report.errors ≠ ∅ and round < 3)                           # [Còn lỗi và chưa quá 3 vòng?] Có → B2
    # Không → B4 (lỗi còn lại sau 3 vòng được chuyển sang audit ở B5)

    # [B4. Chạy thử trên SUT]
    trial ← TOOL_RUN(TOOL_EXPORT_COLLECTION(tcs, student_id))
    tcs   ← FIX_SCRIPT_ERRORS(tcs, trial)                                 # chỉ sửa chuẩn bị dữ liệu / đường dẫn, không sửa kỳ vọng

    tc_errors ← ∅
    loop:
        # [B5. Audit: gán nhãn VALID / INCOMPLETE / INVALID] ⇄ [Cổng 2: người duyệt nhãn?]
        repeat:
            proposals ← [ PROPOSE_LABEL(tc, digest, tc_errors, report) for tc in tcs ]
            ok, decisions ← HUMAN_REVIEW(proposals)                       # ⛔ cổng 2
        until ok                                                          # Không → quay về B5
        tcs ← APPLY_AUDIT(tcs, decisions)                                 # INCOMPLETE → thêm bản sửa "r"; INVALID → loại
        # Có → B6

        # [B6. Bổ sung test case AI bỏ sót] ⇄ [Cổng 3: đủ ít nhất 5 test case bổ sung?]
        extend ← EXISTING_EXTEND(tcs)
        repeat:
            candidates ← LLM("Liệt kê TC 4 lượt chưa có: State×Security, mass assignment, trường thừa,
                              Unicode, Content-Type, ký tự điều khiển, dữ liệu nhạy cảm, IDOR;
                              nêu oracle + căn cứ", digest, tcs)
            extend += [ AS_EXTEND_TC(c, why_missed = EXPLAIN_MISS(c)) for c in HUMAN_SELECT(candidates) ]
        until count(extend) ≥ 5                                           # ⛔ cổng 3; Chưa → quay về B6
        tcs ← tcs ∪ extend                                                # Đủ → B7

        # [B7. apigen collection → Newman]
        collection ← TOOL_EXPORT_COLLECTION(RUNNABLE(tcs), student_id)    # X-Student-Id, pre-request, test
        results    ← TOOL_RUN(collection)
        WRITE(out_dir, collection, results.html)                          # [Collection .json, báo cáo HTML]

        # [B8. Phân loại kết quả fail: bug SUT hay test case sai]
        bugs, tc_errors ← TRIAGE(results, tcs, digest)
        if tc_errors = ∅: break                                           # Bug SUT / Pass → kết thúc
        # Test case sai → quay về B5 với tc_errors

    WRITE(out_dir + "/summary.md", SUMMARY(tcs, results, bugs))           # [summary.md, Bug Report]
    return bugs                                                           # [Kết thúc]
```

## Các hàm con

```text
function GENERATE_GROUP(group, digest, feedback = ∅):
    prompt ← TEMPLATE[group]                                              # checklist nhóm (oracle_rules.md §2)
           + digest.slice(group)                                          # Domain: params; State: transitions; Security: SEC; Schema: schemas
           + digest.oracle_rules + FORMAT(tcs_format.md) + feedback
    out ← LLM(prompt)
    return [ tc for tc in out if tc.basis ≠ ∅ ]                           # không căn cứ thì không có kỳ vọng

function TOOL_CHECK(tcs, digest, min_ai):                                 # apigen.py check (tất định)
    errors ← []
    for tc in tcs:
        STRUCTURE(tc)                                                     # ID, nhóm khớp ID, trường bắt buộc, nhãn hợp lệ
        if LAST(tc.steps) ∉ digest.endpoints:                       errors += NGOÀI_PHẠM_VI
        if tc.label ∉ {INCOMPLETE, INVALID} and AMBIGUOUS(tc.expect.status): errors += KỲ_VỌNG_HAI_NGHĨA
        if tc.label = INCOMPLETE and tc.fix_id = ∅:                  errors += THIẾU_BẢN_SỬA
        if tc.group = Extend and tc.why_missed = ∅:                  errors += THIẾU_LÝ_DO_BỎ_SÓT
    required ← classes(digest.params) ∪ digest.transitions ∪ digest.sec_applicable ∪ digest.schemas
    for item in required − ⋃{tc.covers | tc.label ≠ INVALID}:       errors += CHƯA_PHỦ(item)
    if count(AI tcs) < min_ai or some group empty:                   errors += THIẾU_SỐ_LƯỢNG / THIẾU_NHÓM
    warnings ← DUPLICATE_REQUESTS(tcs) ∪ WEAK_ORACLE(2xx without body check)
    return CheckReport(errors, warnings, coverage)

function PROPOSE_LABEL(tc, digest, tc_errors, report):
    if tc ∈ tc_errors:                                    return INCOMPLETE + FIX(tc, tc_errors[tc])   # quay về từ B8
    if tc has errors in report (sau 3 vòng B3):           return INCOMPLETE + FIX(tc, report[tc])
    if tc.expect is ambiguous or not assertable:          return INCOMPLETE + FIX(tc)
    if tc.basis ∉ digest (RFC, threshold, behaviour from code): return INVALID   # O4, kỳ vọng theo mã
    if tc calls endpoints of another FR to verify:        return INVALID         # O5
    if DUPLICATE(tc, tcs):                                return INVALID (merge)
    return VALID

function TOOL_EXPORT_COLLECTION(tcs, student_id):                         # apigen.py collection
    collection.prerequest ← "set header X-Student-Id = student_id; console.log"
    for tc in tcs grouped by group:
        item.request    ← LAST(tc.steps) with auth header (role token | bad token | none)
        item.prerequest ← "register/login roles with {{ts}}; run earlier steps via pm.sendRequest; store statuses"
        item.test       ← assertions from tc.expect + earlier expect_status
    return collection

function TRIAGE(results, tcs, digest):
    for r in results where not r.passed:
        if tc.expect has basis in digest and request was sent as designed: bugs[ROOT_CAUSE(r)] += r
        else: tc_errors += r
    return bugs, tc_errors
```

## Ánh xạ khối ↔ hiện thực

| Khối trên sơ đồ | LLM / Người / Công cụ | Hiện thực |
|---|---|---|
| Input | — | Tham số của skill: spec, SRS, API, MSSV, prefix |
| B1. Đọc đặc tả → tạo spec digest | LLM | SKILL.md bước 1 → `spec_digest.md` |
| Cổng 1: người duyệt quy ước oracle? (Không → B1) | Người | SKILL.md bước 1 ⛔ |
| B2. Sinh test case qua 4 lượt riêng | LLM | SKILL.md bước 2 |
| tcs.json | Dữ liệu | `generator/runs/<prefix>/tcs.json` |
| B3. apigen check | Công cụ | `apigen.py check` → `check_report.md` |
| Còn lỗi và chưa quá 3 vòng? (Có → B2) | Công cụ | SKILL.md bước 3 (exit code 1 = còn lỗi) |
| B4. Chạy thử trên SUT | Công cụ | `apigen.py collection` + Newman |
| B5. Audit: gán nhãn | LLM đề xuất | SKILL.md bước 5, `apigen.py md` → `tcs.md` |
| Cổng 2: người duyệt nhãn? (Không → B5) | Người | SKILL.md bước 5 ⛔ |
| B6. Bổ sung test case AI bỏ sót | LLM đề xuất, người chọn | SKILL.md bước 6 |
| Cổng 3: đủ ít nhất 5 TC bổ sung? (Chưa → B6) | Người + công cụ | SKILL.md bước 6 ⛔; `apigen.py check` đếm nhóm Extend |
| B7. apigen collection → Newman | Công cụ | `apigen.py collection`, Newman htmlextra |
| Collection .json, báo cáo HTML | Dữ liệu | `generator/runs/<prefix>/collection.json`, `newman.html` |
| B8. Phân loại kết quả fail (Test case sai → B5) | LLM + người | SKILL.md bước 8 |
| summary.md, Bug Report | Dữ liệu | `generator/runs/<prefix>/summary.md` |
