"""apigen: công cụ của skill api-test-generator.

  python apigen.py check      <tcs.json> [--min-ai 35]   bộ kiểm: cấu trúc, độ phủ, kỳ vọng hai nghĩa, trùng lặp, ngoài phạm vi
  python apigen.py md         <tcs.json> <out.md>        bảng TC (để người duyệt / audit)
  python apigen.py collection <tcs.json> <out.json>      Postman collection v2.1 (header X-Student-Id, pre-request, test)

Định dạng tcs.json: xem references/tcs_format.md và references/example_tcs.json.
Chỉ dùng thư viện chuẩn của Python.
"""
import json
import re
import sys
import uuid
from collections import Counter, defaultdict
from pathlib import Path

GROUP_OF = {"D": "Domain", "S": "State", "SEC": "Security", "SC": "Schema", "E": "Extend"}
LABELS = {"", "VALID", "INCOMPLETE", "INVALID"}
AMBIG_WORDS = re.compile(r"\b(hoặc|or|tùy|có thể|maybe|either)\b", re.I)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def id_parts(tid, prefix):
    m = re.match(rf"^{re.escape(prefix)}-(SEC|SC|D|S|E)-(\d+)(r?)$", tid)
    return (m.group(1), m.group(3) == "r") if m else (None, False)


def canon(step):
    return json.dumps({k: step.get(k) for k in ("method", "path", "auth", "body", "headers")}, sort_keys=True, ensure_ascii=False)


# ------------------------------------------------------------------ check
def check(spec, min_ai=35):
    meta, tcs = spec["meta"], spec["tcs"]
    prefix = meta["prefix"]
    scope = {(e["method"], e["path"]) for e in meta["endpoints"]}
    setup_scope = {(e["method"], e["path"]) for e in meta.get("setup_endpoints", [])}
    errors, warns = [], []
    ids = Counter(t.get("id") for t in tcs)
    for tid, n in ids.items():
        if n > 1:
            errors.append(f"TRÙNG_ID {tid} xuất hiện {n} lần")
    seen = {}
    covered = Counter()
    for t in tcs:
        tid = t.get("id", "?")
        g, is_fix = id_parts(tid, prefix)
        if not g:
            errors.append(f"SAI_ID {tid}: phải dạng {prefix}-(D|S|SEC|SC|E)-NN[r]")
            continue
        if t.get("group") != GROUP_OF[g]:
            errors.append(f"SAI_NHÓM {tid}: group = {t.get('group')}, theo ID phải là {GROUP_OF[g]}")
        for f in ("title", "basis", "steps", "expect"):
            if not t.get(f):
                errors.append(f"THIẾU_TRƯỜNG {tid}: '{f}'")
        if t.get("label", "") not in LABELS:
            errors.append(f"SAI_NHÃN {tid}: {t.get('label')}")
        if t.get("label") == "INCOMPLETE" and not t.get("fix_id"):
            errors.append(f"THIẾU_BẢN_SỬA {tid}: INCOMPLETE phải có fix_id (bản sửa hậu tố r)")
        if t.get("label") in ("INCOMPLETE", "INVALID") and not t.get("audit_reason"):
            errors.append(f"THIẾU_LÝ_DO {tid}: nhãn {t['label']} phải có audit_reason")
        if g == "E" and not t.get("why_missed"):
            errors.append(f"THIẾU_LÝ_DO_BỎ_SÓT {tid}: TC tự thêm phải có why_missed")
        steps = t.get("steps") or []
        for i, s in enumerate(steps):
            key = (s.get("method"), s.get("path"))
            last = i == len(steps) - 1
            if last and key not in scope:
                errors.append(f"NGOÀI_PHẠM_VI {tid}: bước cuối {key[0]} {key[1]} không thuộc endpoint của API")
            if not last and key not in scope and key not in setup_scope:
                errors.append(f"NGOÀI_PHẠM_VI {tid}: bước {i + 1} {key[0]} {key[1]} không thuộc endpoint / setup_endpoints")
        exp = t.get("expect") or {}
        st = exp.get("status")
        settled = t.get("label") in ("INCOMPLETE", "INVALID")  # đã audit, có bản sửa / bị loại
        if not settled and (isinstance(st, list) or (isinstance(st, str) and not re.fullmatch(r"[2345]xx", st))):
            errors.append(f"KỲ_VỌNG_HAI_NGHĨA {tid}: status = {st!r} (chỉ được 1 số hoặc 'Nxx' có căn cứ)")
        if st is None:
            errors.append(f"THIẾU_STATUS {tid}")
        if not settled and AMBIG_WORDS.search(t.get("expect_text", "")):
            warns.append(f"KỲ_VỌNG_HAI_NGHĨA? {tid}: expect_text có từ '{AMBIG_WORDS.search(t['expect_text']).group(0)}'")
        if isinstance(st, int) and 200 <= st < 300 and not any(exp.get(k) for k in ("has", "not_has", "equals", "schema", "types")):
            warns.append(f"ORACLE_YẾU {tid}: 2xx nhưng không kiểm body")
        if steps and t.get("label") != "INVALID":
            k = (canon(steps[-1]), json.dumps([canon(s) for s in steps[:-1]]))
            if k in seen:
                warns.append(f"TRÙNG_REQUEST {tid} giống {seen[k]} (cùng chuỗi request)")
            else:
                seen[k] = tid
        if t.get("label") != "INVALID":
            covered.update(t.get("covers", []))
    # độ phủ
    need = []
    for p in meta.get("params", []):
        need += [(f"lớp {c} của {p['name']}", c) for c in p.get("classes", [])]
    need += [(f"chuyển trạng thái {x['id']} ({x['desc']})", x["id"]) for x in meta.get("transitions", [])]
    need += [(f"{s}", s) for s in meta.get("sec_applicable", [])]
    need += [(f"schema {s}", s) for s in meta.get("schemas", [])]
    missing = [label for label, c in need if covered[c] == 0]
    for m in missing:
        errors.append(f"CHƯA_PHỦ {m}")
    ai = [t for t in tcs if id_parts(t.get("id", ""), prefix)[0] in ("D", "S", "SEC", "SC") and not id_parts(t["id"], prefix)[1]]
    per = Counter(t["group"] for t in ai)
    if len(ai) < min_ai:
        errors.append(f"THIẾU_SỐ_LƯỢNG: {len(ai)} TC AI sinh < {min_ai}")
    for g in ("Domain", "State", "Security", "Schema"):
        if per[g] == 0:
            errors.append(f"THIẾU_NHÓM {g}")
    own = sum(1 for t in tcs if t.get("group") == "Extend")
    labels = Counter(t.get("label", "") or "(chưa audit)" for t in ai)
    return {"errors": errors, "warns": warns, "ai": len(ai), "per_group": dict(per), "own": own,
            "labels": dict(labels), "covered": len(need) - len(missing), "need": len(need)}


def report_md(spec, r):
    lines = [f"# Kết quả bộ kiểm — {spec['meta']['api']} ({spec['meta']['prefix']})", "",
             f"- TC AI sinh: **{r['ai']}** ({', '.join(f'{k} {v}' for k, v in r['per_group'].items())}); TC tự thêm: **{r['own']}**",
             f"- Nhãn: {', '.join(f'{k} {v}' for k, v in r['labels'].items())}",
             f"- Độ phủ (lớp tương đương, chuyển trạng thái, SEC, schema): **{r['covered']}/{r['need']}**",
             f"- Lỗi: **{len(r['errors'])}**, cảnh báo: **{len(r['warns'])}**", ""]
    if r["errors"]:
        lines += ["## Lỗi (phải sửa, quay lại bước sinh)", ""] + [f"- {e}" for e in r["errors"]] + [""]
    if r["warns"]:
        lines += ["## Cảnh báo (người duyệt xem khi audit)", ""] + [f"- {w}" for w in r["warns"]] + [""]
    if not r["errors"]:
        lines += ["Không có lỗi: bộ TC đạt điều kiện để audit / xuất collection.", ""]
    return "\n".join(lines)


# ------------------------------------------------------------------ md
def cell(v):
    if v is None or v == "":
        return "—"
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    return s.replace("|", "\\|").replace("\n", "<br>")


def steps_text(t):
    out = []
    for i, s in enumerate(t["steps"], 1):
        body = f" `{json.dumps(s['body'], ensure_ascii=False)}`" if "body" in s else ""
        se = f" → {s['expect_status']}" if "expect_status" in s else ""
        out.append(f"{i}. {s['method']} {s['path']} (auth: {s.get('auth', 'none')}){body}{se}")
    return "<br>".join(out)


def expect_text(t):
    e = t["expect"]
    parts = [f"status {e['status']}"]
    for k in ("has", "not_has"):
        if e.get(k):
            parts.append(("có " if k == "has" else "không có ") + ", ".join(f"`{x}`" for x in e[k]))
    for p, v in (e.get("equals") or {}).items():
        parts.append(f"`{p}` = {json.dumps(v, ensure_ascii=False)}")
    for p, v in (e.get("types") or {}).items():
        parts.append(f"`{p}` kiểu {v}")
    if e.get("schema"):
        parts.append(f"khớp schema `{e['schema']}`")
    if e.get("not_contains_text"):
        parts.append("body không chứa " + ", ".join(f"`{x}`" for x in e["not_contains_text"]))
    return "; ".join(parts) + (f"<br>_{t['expect_text']}_" if t.get("expect_text") else "")


def to_md(spec):
    meta = spec["meta"]
    lines = [f"# {meta['api']} — Test case ({meta['prefix']})", "",
             f"- Endpoint: {', '.join(e['method'] + ' ' + e['path'] for e in meta['endpoints'])}",
             f"- Nguồn đặc tả: {meta.get('source', '')}", "- Oracle: theo **đặc tả**; quy ước oracle ở `spec_digest.md`.",
             "- Sinh bởi `apigen.py md` từ `tcs.json`.", ""]
    for g in ("Domain", "State", "Security", "Schema", "Extend"):
        rows = [t for t in spec["tcs"] if t.get("group") == g]
        if not rows:
            continue
        lines += [f"## {g} ({len(rows)} TC)", "",
                  "| ID | Kỹ thuật | Phủ | Tiêu đề | Các bước | Kỳ vọng | Căn cứ | Nhãn | Lý do audit / vì sao AI bỏ sót |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for t in rows:
            why = t.get("audit_reason") or t.get("why_missed") or ""
            if t.get("fix_id"):
                why += f" → {t['fix_id']}"
            lines.append("| " + " | ".join(cell(x) for x in (
                t["id"], t.get("technique"), ", ".join(t.get("covers", [])), t["title"], steps_text(t), expect_text(t),
                t.get("basis"), t.get("label"), why)) + " |")
        lines.append("")
    return "\n".join(lines)


# ------------------------------------------------------------------ collection
LIB = r"""
var APIGEN = {
  get: function (o, p) { return String(p).split('.').reduce(function (a, k) { return (a === undefined || a === null) ? undefined : a[k]; }, o); },
  token: function (auth) {
    if (!auth || auth === 'none') return null;
    if (auth === 'bad') return ['abc', 'def', 'ghi'].join('.');
    return pm.variables.get('tok_' + auth) || '';
  },
  send: function (st, cb) {
    var hdr = [{ key: 'Content-Type', value: 'application/json' }, { key: 'X-Student-Id', value: pm.variables.get('studentId') }];
    var tok = APIGEN.token(st.auth);
    if (tok !== null) hdr.push({ key: 'Authorization', value: 'Bearer ' + tok });
    var req = { url: pm.variables.replaceIn('{{baseUrl}}' + st.path), method: st.method, header: hdr };
    if (st.body !== undefined) req.body = { mode: 'raw', raw: pm.variables.replaceIn(typeof st.body === 'string' ? st.body : JSON.stringify(st.body)) };
    pm.sendRequest(req, cb);
  },
  pre: function (roles, steps) {
    pm.variables.set('ts', String(Date.now()));
    pm.variables.set('badToken', ['abc', 'def', 'ghi'].join('.'));
    var R = JSON.parse(pm.collectionVariables.get('apigenRoles'));
    var queue = [];
    roles.forEach(function (r) {
      var d = R[r];
      if (d.register) queue.push({ kind: 'reg', st: { method: 'POST', path: d.register.path, body: d.register.body, auth: 'none' } });
      queue.push({ kind: 'login', role: r, field: d.login.token_field || 'token', st: { method: 'POST', path: d.login.path, body: d.login.body, auth: 'none' } });
    });
    steps.forEach(function (s) { queue.push({ kind: 'step', st: s }); });
    var out = [];
    (function next() {
      var q = queue.shift();
      if (!q) { pm.variables.set('apigen_steps', JSON.stringify(out)); return; }
      APIGEN.send(q.st, function (err, res) {
        var j = null;
        try { j = res.json(); } catch (e) { }
        if (q.kind === 'login') pm.variables.set('tok_' + q.role, (j && j[q.field]) || '');
        if (q.kind === 'step') out.push({ status: err ? 0 : res.code, body: j });
        next();
      });
    })();
  },
  test: function (exp, stepExp) {
    var prior = JSON.parse(pm.variables.get('apigen_steps') || '[]');
    stepExp.forEach(function (s) {
      pm.test('Bước ' + (s.i + 1) + ': status ' + s.status, function () { pm.expect((prior[s.i] || {}).status).to.eql(s.status); });
    });
    var code = pm.response.code, j = null;
    try { j = pm.response.json(); } catch (e) { }
    if (typeof exp.status === 'number') pm.test('Status ' + exp.status, function () { pm.response.to.have.status(exp.status); });
    else pm.test('Status ' + exp.status, function () { pm.expect(Math.floor(code / 100)).to.eql(Number(String(exp.status)[0])); });
    (exp.has || []).forEach(function (p) { pm.test('Có ' + p, function () { pm.expect(APIGEN.get(j, p)).to.not.be.undefined; }); });
    (exp.not_has || []).forEach(function (p) { pm.test('Không có ' + p, function () { pm.expect(APIGEN.get(j, p)).to.be.undefined; }); });
    Object.keys(exp.equals || {}).forEach(function (p) {
      pm.test(p + ' = ' + JSON.stringify(exp.equals[p]), function () { pm.expect(APIGEN.get(j, p)).to.eql(exp.equals[p]); });
    });
    Object.keys(exp.types || {}).forEach(function (p) {
      pm.test(p + ' kiểu ' + exp.types[p], function () { pm.expect(APIGEN.get(j, p)).to.be.a(exp.types[p]); });
    });
    if (exp.schema) pm.test('Schema ' + exp.schema, function () {
      pm.response.to.have.jsonSchema(JSON.parse(pm.collectionVariables.get('schema_' + exp.schema)));
    });
    (exp.not_contains_text || []).forEach(function (s) { pm.test('Body không chứa ' + s, function () { pm.expect(pm.response.text()).to.not.include(s); }); });
  }
};
"""

COLL_PRE = """// Mọi request mang header X-Student-Id (yêu cầu HW06)
var sid = pm.environment.get('studentId') || pm.collectionVariables.get('studentId');
pm.request.headers.upsert({ key: 'X-Student-Id', value: sid });
console.log('X-Student-Id: ' + sid + '  →  ' + pm.request.method + ' ' + pm.request.url.toString());"""


def runnable(spec):
    """TC đưa vào collection: bỏ INVALID và INCOMPLETE (đã có bản sửa r); TC chưa audit vẫn chạy thử được."""
    return [t for t in spec["tcs"] if t.get("label", "") not in ("INVALID", "INCOMPLETE")]


def to_collection(spec):
    meta = spec["meta"]
    groups = {}
    for t in runnable(spec):
        steps = t["steps"]
        main, prior = steps[-1], steps[:-1]
        roles = sorted(({s.get("auth") for s in steps} | set(t.get("needs", []))) - {None, "none", "bad"})
        hdr = [{"key": "Content-Type", "value": "application/json"}]
        if main.get("auth") == "bad":
            hdr.append({"key": "Authorization", "value": "Bearer {{badToken}}"})
        elif main.get("auth") not in (None, "none"):
            hdr.append({"key": "Authorization", "value": "Bearer {{tok_" + main["auth"] + "}}"})
        for k, v in (main.get("headers") or {}).items():
            hdr = [h for h in hdr if h["key"].lower() != k.lower()] + [{"key": k, "value": v}]
        req = {"method": main["method"], "header": hdr,
               "url": {"raw": "{{baseUrl}}" + main["path"], "host": ["{{baseUrl}}"], "path": [p for p in main["path"].split("/") if p]}}
        if "body" in main:
            raw = main["body"] if isinstance(main["body"], str) else json.dumps(main["body"], ensure_ascii=False, indent=2)
            req["body"] = {"mode": "raw", "raw": raw, "options": {"raw": {"language": "json"}}}
        step_exp = [{"i": i, "status": s["expect_status"]} for i, s in enumerate(prior) if "expect_status" in s]
        pre = ["eval(pm.collectionVariables.get('apigenLib'));",
               f"APIGEN.pre({json.dumps(roles)}, {json.dumps(prior, ensure_ascii=False)});"]
        test = ["eval(pm.collectionVariables.get('apigenLib'));",
                f"APIGEN.test({json.dumps(t['expect'], ensure_ascii=False)}, {json.dumps(step_exp)});"]
        item = {"name": f"{t['id']} {t['title']}", "request": req,
                "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": pre}},
                          {"listen": "test", "script": {"type": "text/javascript", "exec": test}}]}
        if t.get("basis") or t.get("expect_text"):
            item["request"]["description"] = f"Căn cứ: {t.get('basis', '')}. {t.get('expect_text', '')}".strip()
        groups.setdefault(t["group"], []).append(item)
    variables = [{"key": "studentId", "value": meta["student_id"]}, {"key": "baseUrl", "value": meta.get("base_url", "http://localhost:3000")},
                 {"key": "apigenLib", "value": LIB.strip()}, {"key": "apigenRoles", "value": json.dumps(meta.get("roles", {}), ensure_ascii=False)}]
    variables += [{"key": "schema_" + k, "value": json.dumps(v, ensure_ascii=False)} for k, v in (meta.get("schema_defs") or {}).items()]
    return {"info": {"_postman_id": str(uuid.uuid5(uuid.NAMESPACE_URL, "apigen/" + meta["prefix"])),
                     "name": f"{meta['api']} — apigen ({meta['student_id']})",
                     "description": "Sinh bởi skill api-test-generator (apigen.py collection) từ tcs.json.",
                     "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
            "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": COLL_PRE.splitlines()}}],
            "variable": variables,
            "item": [{"name": g, "item": groups[g]} for g in ("Domain", "State", "Security", "Schema", "Extend") if g in groups]}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3 or sys.argv[1] not in ("check", "md", "collection"):
        print(__doc__)
        sys.exit(2)
    cmd, src = sys.argv[1], sys.argv[2]
    spec = load(src)
    if cmd == "check":
        mi = int(sys.argv[sys.argv.index("--min-ai") + 1]) if "--min-ai" in sys.argv else 35
        r = check(spec, mi)
        md = report_md(spec, r)
        print(md)
        out = Path(src).with_name("check_report.md")
        out.write_text(md, encoding="utf-8")
        sys.exit(1 if r["errors"] else 0)
    out = Path(sys.argv[3])
    if cmd == "md":
        out.write_text(to_md(spec), encoding="utf-8")
    else:
        out.write_text(json.dumps(to_collection(spec), ensure_ascii=False, indent=2), encoding="utf-8")
    print("Đã ghi", out)


if __name__ == "__main__":
    main()
