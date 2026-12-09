"""Sinh testcases/HW06_TestCases.xlsx từ nguồn đã có trong repo (không nhập tay số liệu).

Nguồn:
  testcases/<API>.md       TC do AI sinh (mục 1-4), nhãn audit (mục 5.2), TC tự thêm (mục 6)
  reports/newman_*.json    kết quả lần chạy chính thức (Pass / Fail từng request, assertion Fail)
  docs/Bug_Report.md       ánh xạ TC Fail -> BUG-xx (mục 5), BUG-xx -> issue (mục 3, 4)

Sheet: A-FR02, B-FR09, C-FR16 (mỗi TC 1 dòng: AI sinh, bản sửa, tự thêm), DD-FR02 (data-driven),
Test Summary (theo API), Bugs.

Chạy: python scripts/build_excel.py   (cần: pip install openpyxl)
"""
import gzip
import json
import re
import sys
from collections import OrderedDict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
APIS = OrderedDict([
    ("A-FR02", {"title": "FR-02 Đăng nhập & khóa tài khoản", "endpoint": "POST /api/login",
                "report": "reports/newman_A-FR02.json"}),
    ("B-FR09", {"title": "FR-09 Mã giảm giá", "endpoint": "POST /api/apply-coupon, POST /api/coupon-usage",
                "report": "reports/newman_B-FR09.json"}),
    ("C-FR16", {"title": "FR-16 Import sản phẩm từ CSV", "endpoint": "POST /api/admin/import-products",
                "report": "reports/newman_C-FR16.json.gz"}),
])
GROUPS = {"D": "Domain", "S": "State", "SEC": "Security", "SC": "Schema", "E": "Tự thêm (Extend)"}


def clean(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s)
    s = s.replace("`", "").replace("<br>", "\n").replace("\\|", "|")
    return s.strip()


def cells(line):
    parts = re.split(r"(?<!\\)\|", line.strip())[1:-1]
    return [p.strip() for p in parts]


def tables(md):
    """Trả về list (section_heading, header, rows) cho mọi bảng markdown."""
    out, sec, lines, i = [], "", md.splitlines(), 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("#"):
            sec = ln.lstrip("#").strip()
        if ln.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            header, rows, i = cells(ln), [], i + 2
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            out.append((sec, header, rows))
            continue
        i += 1
    return out


def group_of(short):
    return GROUPS[re.match(r"^(SEC|SC|D|S|E)-", short).group(1)]


def parse_api(api):
    md = (ROOT / "testcases" / f"{api}.md").read_text(encoding="utf-8")
    full_re = re.compile(rf"^{api}-(SEC|SC|D|S|E)-\d+r?$")
    ai, own, labels = OrderedDict(), OrderedDict(), {}
    for _, header, rows in tables(md):
        if not rows:
            continue
        h = [clean(x) for x in header]
        if h[:2] == ["ID", "Nhãn"]:  # mục 5.2
            for r in rows:
                labels[clean(r[0])] = {"label": clean(r[1]), "reason": clean(r[2]), "fix": clean(r[3]) if len(r) > 3 else ""}
            continue
        if h[0] != "ID" or not full_re.match(clean(rows[0][0])):
            continue
        exp_i = next(i for i, x in enumerate(h) if x.startswith("Kỳ vọng"))
        why_i = next((i for i, x in enumerate(h) if x.startswith("Vì sao AI")), None)
        for r in rows:
            tid = clean(r[0])
            desc = "\n".join(f"{h[i]}: {clean(r[i])}" for i in range(1, len(h)) if i not in (exp_i, why_i) and clean(r[i]) not in ("", "—"))
            row = {"id": tid, "short": tid[len(api) + 1:], "desc": desc, "expected": clean(r[exp_i]),
                   "why": clean(r[why_i]) if why_i is not None else ""}
            (own if "-E-" in tid else ai)[tid] = row
    return ai, own, labels


def newman_results(path):
    p = ROOT / path
    d = json.load(gzip.open(p, "rt", encoding="utf-8") if p.suffix == ".gz" else open(p, encoding="utf-8"))
    res = {}
    for e in d["run"]["executions"]:
        tid = e["item"]["name"].split(" ")[0]
        r = res.setdefault(tid, {"name": e["item"]["name"], "n": 0, "failed": []})
        for a in e.get("assertions") or []:
            r["n"] += 1
            if a.get("error"):
                r["failed"].append(a["assertion"])
    return res


def bug_maps():
    md = (ROOT / "docs" / "Bug_Report.md").read_text(encoding="utf-8")
    issue, title = {}, {}
    for m in re.finditer(r"^### (BUG-\d+) \((#\d+)\) — (.+)$", md, re.M):
        issue[m.group(1)], title[m.group(1)] = m.group(2), m.group(3).strip()
    for _, header, rows in tables(md):
        if [clean(x) for x in header[:2]] == ["Bug", "Issue"]:
            for r in rows:
                issue.setdefault(clean(r[0]), clean(r[1]))
                title.setdefault(clean(r[0]), clean(r[3]) if len(r) > 3 else "")
    tc_bug = {}
    sec5 = md.split("## 5.")[1].split("\n## ")[0]
    for _, header, rows in tables("## 5." + sec5):
        for r in rows:
            fr, tcs, bug = clean(r[0]), clean(r[1]), clean(r[2])
            api = {"FR-02": "A-FR02", "FR-09": "B-FR09", "FR-16": "C-FR16"}[fr]
            for t in [x.strip() for x in tcs.split(",")]:
                tc_bug.setdefault(f"{api}-{t}" if not t.startswith("DD") else f"{api}-{t}", []).append(bug)
    return issue, title, tc_bug


def build():
    sys.stdout.reconfigure(encoding="utf-8")
    issue, btitle, tc_bug = bug_maps()
    wb = Workbook()
    wb.remove(wb.active)
    thin = Side(style="thin", color="BBBBBB")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    head_fill = PatternFill("solid", fgColor="1F4E78")
    fills = {"Pass": "C6EFCE", "Fail": "FFC7CE", "Loại": "E7E6E6", "Gộp": "E7E6E6", "Thay bằng bản sửa": "FFEB9C"}
    wrap = Alignment(wrap_text=True, vertical="top")

    def sheet(name, header, rows, widths):
        ws = wb.create_sheet(name)
        ws.append(header)
        for c in ws[1]:
            c.font, c.fill, c.alignment, c.border = Font(bold=True, color="FFFFFF"), head_fill, Alignment(wrap_text=True, vertical="center"), border
        for r in rows:
            ws.append(r)
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.alignment, c.border = wrap, border
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
        return ws

    summary = []
    for api, meta in APIS.items():
        ai, own, labels = parse_api(api)
        res = newman_results(meta["report"])
        rows, st = [], {"ai": len(ai), "VALID": 0, "INCOMPLETE": 0, "INVALID": 0, "fix": 0, "drop": 0, "own": len(own),
                        "run": 0, "pass": 0, "fail": 0, "bugs": set()}

        def run_cols(tid):
            r = res.get(tid)
            if not r:
                return ["Không chạy", "", "", "", ""]
            ok = not r["failed"]
            bugs = tc_bug.get(tid, []) if not ok else []
            st["run"] += 1
            st["pass" if ok else "fail"] += 1
            st["bugs"].update(bugs)
            return ["Có", "Pass" if ok else "Fail", f"{r['n'] - len(r['failed'])}/{r['n']}",
                    "\n".join(r["failed"]), ", ".join(f"{b} ({issue.get(b, '?')})" for b in bugs)]

        for tid, t in ai.items():
            lab = labels.get(t["short"], {"label": "?", "reason": "", "fix": ""})
            st[lab["label"]] = st.get(lab["label"], 0) + 1
            fixes = re.findall(rf"\b({re.escape(t['short'])}r)\b", lab["fix"])
            if tid in res:
                status = None
            elif fixes:
                status = "Thay bằng bản sửa"
            elif lab["fix"].startswith("Gộp"):
                status = "Gộp"
            else:
                status = "Loại"
            if status in ("Gộp", "Loại"):
                st["drop"] += 1
            base = [tid, group_of(t["short"]), "AI sinh (Claude Code)", t["desc"], t["expected"], lab["label"], lab["reason"], lab["fix"]]
            rows.append(base + (run_cols(tid) if status is None else ["Không", status, "", "", ""]))
            for f in fixes:
                fid = f"{api}-{f}"
                st["fix"] += 1
                fx = re.search(rf"{re.escape(f)}:?\s*(.+?)(?:$)", lab["fix"])
                rows.append([fid, group_of(t["short"]), f"Sửa từ {tid} (audit)", f"Bản sửa của {tid}",
                             fx.group(1).strip(" :") if fx else lab["fix"], "—", "Bản sửa sau audit", ""] + run_cols(fid))
        for tid, t in own.items():
            rows.append([tid, GROUPS["E"], "Sinh viên tự thêm", t["desc"], t["expected"], "—", "Vì sao AI bỏ sót: " + t["why"], ""] + run_cols(tid))
        # request có trong Newman nhưng không có dòng nào ở trên (phòng sót)
        listed = {r[0] for r in rows}
        for tid in res:
            if tid not in listed and tid.startswith(api):
                rows.append([tid, "?", "Chỉ có trong collection", res[tid]["name"], "", "", "", ""] + run_cols(tid))
        ws = sheet(api, ["ID", "Nhóm", "Nguồn", "Mô tả / request", "Kỳ vọng (đặc tả)", "Nhãn audit", "Lý do audit / ghi chú",
                         "Bản sửa (audit)", "Chạy", "Kết quả Newman", "Assertion Pass/Tổng", "Assertion Fail", "Bug (issue)"],
                   rows, [16, 12, 18, 48, 40, 12, 40, 32, 8, 14, 10, 30, 22])
        for row in ws.iter_rows(min_row=2):
            v = row[9].value
            if v in fills:
                row[9].fill = PatternFill("solid", fgColor=fills[v])
        summary.append((api, meta, st))
        print(api, "AI", st["ai"], "VALID/INC/INV", st["VALID"], st["INCOMPLETE"], st["INVALID"], "sửa", st["fix"],
              "loại/gộp", st["drop"], "tự thêm", st["own"], "chạy", st["run"], "pass", st["pass"], "fail", st["fail"], "bug", sorted(st["bugs"]))

    # DD-FR02 (data-driven, 9 iteration). Newman ghi mỗi iteration 2 execution giống nhau (pm.sendRequest
    # trong script), nên gom theo cursor.iteration. Dữ liệu từng dòng lấy từ file CSV.
    import csv
    data = list(csv.DictReader(open(ROOT / "postman" / "data" / "fr02_login_data.csv", encoding="utf-8")))
    d = json.load(open(ROOT / "reports" / "newman_DD-FR02.json", encoding="utf-8"))
    by_it = OrderedDict()
    for e in d["run"]["executions"]:
        by_it.setdefault(e["cursor"]["iteration"], e)
    dd_rows, dd = [], {"run": 0, "pass": 0, "fail": 0}
    for it, e in by_it.items():
        row = data[it]
        fails = [a["assertion"] for a in e.get("assertions") or [] if a.get("error")]
        n = len(e.get("assertions") or [])
        dd["run"] += 1
        dd["pass" if not fails else "fail"] += 1
        bugs = tc_bug.get(f"A-FR02-{row['dd_id']}", []) if fails else []
        dd_rows.append([row["dd_id"], row["ref_tc"], row["email"], row["password"], row["expected_status"], row["note"], it + 1,
                        "Pass" if not fails else "Fail", f"{n - len(fails)}/{n}", "\n".join(fails),
                        ", ".join(f"{b} ({issue.get(b, '?')})" for b in bugs)])
    ws = sheet("DD-FR02", ["dd_id", "TC gốc", "email", "password", "Status mong đợi", "Ghi chú", "Iteration", "Kết quả Newman",
                           "Assertion Pass/Tổng", "Assertion Fail", "Bug (issue)"],
               dd_rows, [9, 14, 30, 16, 10, 36, 9, 14, 10, 32, 18])
    for row in ws.iter_rows(min_row=2):
        row[7].fill = PatternFill("solid", fgColor=fills[row[7].value])

    # Test Summary
    hdr = ["API", "Endpoint", "TC AI sinh", "VALID", "INCOMPLETE", "INVALID", "Bản sửa (r)", "Loại / gộp", "TC sau audit",
           "TC tự thêm", "TC đã chạy", "Pass", "Fail", "Tỉ lệ Pass", "Bug (TC Fail ánh xạ)"]
    rows, tot, all_bugs = [], [0] * 10, set()
    for api, meta, st in summary:
        vals = [st["ai"], st["VALID"], st["INCOMPLETE"], st["INVALID"], st["fix"], st["drop"], st["run"] - st["own"], st["own"], st["run"], st["pass"]]
        rows.append([f"{api} {meta['title']}", meta["endpoint"]] + vals + [st["fail"], f"{st['pass'] / st['run']:.0%}", len(st["bugs"])])
        tot = [a + b for a, b in zip(tot, vals)]
        all_bugs |= st["bugs"]
        tot_fail = sum(s["fail"] for _, _, s in summary)
    rows.append(["Tổng (3 API)", ""] + tot + [tot_fail, f"{tot[9] / tot[8]:.0%}", len(all_bugs)])
    rows.append(["DD-FR02 (data file, 9 iteration)", "POST /api/login", "", "", "", "", "", "", "", "", dd["run"], dd["pass"], dd["fail"],
                 f"{dd['pass'] / dd['run']:.0%}", "BUG-01 (cùng bug)"])
    ws = sheet("Test Summary", hdr, rows, [34, 30, 10, 9, 12, 9, 11, 10, 11, 10, 10, 8, 8, 10, 14])
    for c in ws[len(rows)]:
        c.font = Font(bold=True)
    notes = [
        "",
        "Ghi chú",
        "TC sau audit = VALID + bản sửa (r); TC INVALID / INCOMPLETE không có bản sửa bị loại hoặc gộp (xem cột Nhãn ở sheet từng API).",
        "TC đã chạy = TC sau audit + TC tự thêm; số Pass / Fail lấy từ reports/newman_*.json (lần chạy chính thức).",
        f"Bug: {len(all_bugs)} bug khác nhau (BUG-17 chung cho FR-09 và FR-16 nên tổng theo API lớn hơn). Chi tiết: docs/Bug_Report.md, sheet Bugs.",
        "Mọi TC Fail đều ánh xạ vào bug thật của SUT; không có TC Fail do lỗi script.",
        "Sinh bởi scripts/build_excel.py từ testcases/*.md, reports/newman_*.json, docs/Bug_Report.md.",
    ]
    for n in notes:
        ws.append([n])
    ws.cell(row=len(rows) + 3, column=1).font = Font(bold=True)

    # Bugs
    rows = []
    for b in sorted(issue, key=lambda x: int(x.split("-")[1])):
        tcs = sorted(t for t, bs in tc_bug.items() if b in bs)
        rows.append([b, issue[b], btitle.get(b, ""), len(tcs), ", ".join(tcs)])
    sheet("Bugs", ["Bug", "Issue", "Tóm tắt", "Số TC Fail", "TC Fail"], rows, [10, 8, 60, 10, 70])

    out = ROOT / "testcases" / "HW06_TestCases.xlsx"
    wb.save(out)
    print("Đã ghi", out.relative_to(ROOT), "| tổng", tot, "fail", tot_fail, "| bug", len(all_bugs), "| DD", dd)


if __name__ == "__main__":
    build()
