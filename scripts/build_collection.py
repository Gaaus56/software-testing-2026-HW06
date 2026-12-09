"""Sinh Postman collection (v2.1) và environment cho HW06 từ các TC đã chốt (sau audit + tự thêm).

Chạy:  python -I scripts/build_collection.py
Ra:    postman/HW06_EShop_API.postman_collection.json
       postman/local.postman_environment.json

Thiết kế:
- Pre-request cấp collection: gắn header X-Student-Id và console.log (đề §6.4, §11).
- Thư viện JS dùng chung đặt trong collection variable `libPre` (chạy chuỗi bước chuẩn bị bằng pm.sendRequest)
  và `libTest` (assertion theo quy ước oracle O1…O8 của từng API). Mỗi request `eval` thư viện rồi gọi.
- Mỗi TC tự chuẩn bị trạng thái (tài khoản riêng, mã riêng, đếm DB) nên chạy độc lập, chạy lại không trùng.
- Kỳ vọng theo ĐẶC TẢ (file testcases/*.md mục 5–6). TC trúng bug sẽ Fail: không sửa test cho Pass.
"""
import copy
import json
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "postman"

# ----------------------------------------------------------------------------------------------
# Thư viện JS dùng chung
# ----------------------------------------------------------------------------------------------
LIB_PRE = r"""
var SID = pm.environment.get('studentId') || pm.collectionVariables.get('studentId');
var BASE = pm.environment.get('baseUrl');
var TS = Date.now() + '' + Math.floor(Math.random() * 1000);
pm.variables.set('ts', TS);
function V(k) { return pm.variables.get(k); }
function day(offset) { var d = new Date(); d.setUTCDate(d.getUTCDate() + offset); return d.toISOString().slice(0, 10); }
function b64u(s) { return btoa(unescape(encodeURIComponent(s))).replace(/=+$/, '').replace(/\+/g, '-').replace(/\//g, '_'); }
function unb64u(s) { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '='; return decodeURIComponent(escape(atob(s))); }
function runSteps(steps, done) {
  var results = [];
  (function next(i) {
    if (i >= steps.length) { pm.variables.set('stepResults', JSON.stringify(results)); if (done) done(); return; }
    var s = steps[i];
    if (s.skipIf && s.skipIf()) { next(i + 1); return; }
    var fire = function () {
      var hdr = [{ key: 'Content-Type', value: 'application/json' }, { key: 'X-Student-Id', value: SID }];
      var tok = s.token ? (typeof s.token === 'function' ? s.token() : (V(s.token) || pm.collectionVariables.get(s.token))) : null;
      if (tok) hdr.push({ key: 'Authorization', value: 'Bearer ' + tok });
      var req = { url: BASE + (typeof s.path === 'function' ? s.path() : s.path), method: s.method || 'POST', header: hdr };
      if (s.body) req.body = { mode: 'raw', raw: JSON.stringify(s.body()) };
      pm.sendRequest(req, function (err, res) {
        var j = null; try { j = res.json(); } catch (e) {}
        results.push({ name: s.name || ('step' + (i + 1)), code: res ? res.code : 0, json: j });
        if (s.save) Object.keys(s.save).forEach(function (k) { try { pm.variables.set(k, s.save[k](j, res)); } catch (e) {} });
        if (s.saveColl) Object.keys(s.saveColl).forEach(function (k) { try { pm.collectionVariables.set(k, s.saveColl[k](j, res)); } catch (e) {} });
        next(i + 1);
      });
    };
    if (s.wait) setTimeout(fire, s.wait); else fire();
  })(0);
}
// Bước chuẩn bị dùng chung
var S = {
  adminToken: { name: 'login admin', path: '/api/login', body: function () { return { email: 'admin@eshop.com', password: 'Admin123!' }; },
    skipIf: function () { return !!pm.collectionVariables.get('adminToken'); }, saveColl: { adminToken: function (j) { return j.token; } } },
  userToken: { name: 'login user', path: '/api/login', body: function () { return { email: 'test@eshop.com', password: 'Test1234!' }; },
    skipIf: function () { return !!pm.collectionVariables.get('userToken'); }, saveColl: { userToken: function (j) { return j.token; } } },
  probe: { name: 'probe MSG_GENERIC', path: '/api/login', body: function () { return { email: 'nobody.' + TS + '@eshop.test', password: 'x' }; },
    save: { msgGeneric: function (j) { return j.error; } } },
  reg: function (ev, pw) { return { name: 'register ' + ev, path: '/api/register', body: function () { return { name: 'HW06 ' + ev, email: V(ev), password: pw || 'Valid@123' }; } }; },
  login: function (ev, pw, tokVar, idVar, name) { var sv = {}; if (tokVar) sv[tokVar] = function (j) { return j.token; }; if (idVar) sv[idVar] = function (j) { return j.user.id; };
    return { name: name || ('login ' + ev), path: '/api/login', body: function () { return { email: V(ev), password: pw || 'Valid@123' }; }, save: sv }; },
  wrong: function (ev, name, extra) { return { name: name || ('wrong ' + ev), path: '/api/login', body: function () { var b = { email: V(ev), password: 'Wrong@123' }; if (extra) Object.assign(b, extra); return b; } }; },
  count: { name: 'count products', method: 'GET', path: '/api/products', save: { nBefore: function (j) { return j.length; } } },
  apply: function (tokVar, code, total, name, save) { return { name: name || ('apply ' + code), path: '/api/apply-coupon', token: tokVar,
    body: function () { var b = { code: typeof code === 'function' ? code() : code, total_amount: total }; var u = V(tokVar === 'tokB' ? 'uidB' : 'uid'); if (u !== undefined) b.user_id = u; return b; }, save: save }; },
  usage: function (tokVar, cidFn, name) { return { name: name || 'coupon-usage', path: '/api/coupon-usage', token: tokVar, body: function () { return { coupon_id: cidFn() }; } }; },
  coupon: function (codeVar, prefix, type, value, min, exp, maxUses) { return { name: 'admin create coupon ' + prefix, path: '/api/admin/coupons', token: 'adminToken',
    body: function () { var c = prefix + '-' + TS; pm.variables.set(codeVar, c);
      return { code: c, type: type, discount_value: value, min_order_amount: min, expired_at: typeof exp === 'function' ? exp() : exp, max_uses_per_user: maxUses }; },
    save: (function () { var o = {}; o[codeVar + 'Id'] = function (j) { return j.id; }; return o; })() }; }
};
"""

LIB_TEST = r"""
var SID = pm.environment.get('studentId') || pm.collectionVariables.get('studentId');
var BASE = pm.environment.get('baseUrl');
function V(k) { return pm.variables.get(k); }
function unb64u(s) { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '='; return decodeURIComponent(escape(atob(s))); }
var T = {
  json: function () { try { return pm.response.json(); } catch (e) { return null; } },
  steps: function () { return JSON.parse(V('stepResults') || '[]'); },
  step: function (name) { return T.steps().filter(function (r) { return r.name === name; })[0]; },
  status: function (c) { pm.test('Status = ' + c, function () { pm.response.to.have.status(c); }); },
  is4xx: function () { pm.test('Status 4xx (từ chối)', function () { pm.expect(pm.response.code).to.be.within(400, 499); }); },
  not5xx: function () { pm.test('Không 5xx', function () { pm.expect(pm.response.code).to.be.below(500); }); },
  hasError: function () { pm.test('Body có error (chuỗi không rỗng)', function () { var j = T.json(); pm.expect(j, 'body JSON').to.be.an('object'); pm.expect(j.error).to.be.a('string').and.not.empty; }); },
  noToken: function () { pm.test('Không có token', function () { var j = T.json(); pm.expect((j || {}).token).to.be.undefined; }); },
  schema: function (name) { var sc = JSON.parse(pm.collectionVariables.get('schema_' + name));
    pm.test('Schema ' + name, function () { pm.response.to.have.jsonSchema(sc); }); },
  bodyNotContains: function (arr) { var t = pm.response.text(); arr.forEach(function (x) { pm.test('Body không chứa "' + x + '"', function () { pm.expect(t).to.not.include(x); }); }); },
  jwt: function (tok) { return JSON.parse(unb64u(tok.split('.')[1])); },
  // ---- FR-02 (O1, O2) ----
  generic: function () { T.status(401); T.noToken(); pm.test('error = MSG_GENERIC (không lộ nguyên nhân, O1)', function () { pm.expect(T.json().error).to.eql(V('msgGeneric')); }); },
  success: function () { T.status(200);
    pm.test('Có token JWT 3 phần', function () { pm.expect(T.json().token).to.match(/^[\w-]+\.[\w-]+\.[\w-]+$/); });
    pm.test('user không có password (SEC-01)', function () { pm.expect(T.json().user).to.not.have.property('password'); }); },
  locked: function () { T.is4xx(); T.noToken(); T.hasError(); },
  stepCode: function (name, code) { pm.test('Bước "' + name + '" trả ' + code, function () { pm.expect(T.step(name).code).to.eql(code); }); },
  // ---- FR-09 (O1c, O1c-auth, O2) ----
  coupon: function (d, f) { T.status(200); pm.test('discount_amount = ' + d, function () { pm.expect(T.json().discount_amount).to.eql(d); });
    pm.test('final_amount = ' + f, function () { pm.expect(T.json().final_amount).to.eql(f); }); },
  reject: function () { T.is4xx(); T.hasError(); pm.test('Không có discount_amount / final_amount', function () { var j = T.json() || {};
    pm.expect(j).to.not.have.property('discount_amount'); pm.expect(j).to.not.have.property('final_amount'); }); },
  auth401: function () { T.status(401); },
  // ---- FR-16 (O1i, O1i-req, O1i-auth) ----
  db: function (delta, label) { var n0 = Number(V('nBefore'));
    pm.sendRequest({ url: BASE + '/api/products', method: 'GET', header: [{ key: 'X-Student-Id', value: SID }] }, function (e, r) {
      var n = r.json().length; pm.test(label || ('DB: ' + n0 + ' → ' + (n0 + delta)), function () { pm.expect(n).to.eql(n0 + delta); }); }); },
  importOK: function (k) { T.status(200); pm.test('inserted = ' + k, function () { pm.expect((T.json() || {}).inserted).to.eql(k); });
    pm.test('errors = []', function () { pm.expect((T.json() || {}).errors).to.eql([]); }); T.db(k); },
  rollback: function (minErr) { pm.test('inserted = 0 (rollback, O1i)', function () { pm.expect((T.json() || {}).inserted).to.eql(0); });
    pm.test('errors có ≥ ' + (minErr || 1) + ' phần tử (báo lý do)', function () { pm.expect((T.json() || {}).errors).to.be.an('array').with.length.of.at.least(minErr || 1); });
    T.db(0, 'DB không đổi (rollback)'); },
  reqReject: function () { T.is4xx(); T.db(0, 'DB không đổi'); },
  names: function (prefixes, present) { pm.sendRequest({ url: BASE + '/api/products', method: 'GET', header: [{ key: 'X-Student-Id', value: SID }] }, function (e, r) {
      var all = r.json().map(function (p) { return p.name; });
      prefixes.forEach(function (n) { pm.test((present ? 'Có' : 'Không có') + ' sản phẩm "' + n + '"', function () { pm.expect(all.indexOf(n) >= 0).to.eql(present); }); }); }); }
};
"""

COLL_PRE = r"""// Đề §6.4, §11: mọi request mang header X-Student-Id
var sid = pm.environment.get('studentId') || pm.collectionVariables.get('studentId');
pm.request.headers.upsert({ key: 'X-Student-Id', value: sid });
// Token sai cho SEC-02/SEC-08 (3 đoạn nối bằng dấu chấm), ghép trong script: Postman chặn import
// collection có header Authorization chứa token cứng (Secret Scanner)
pm.variables.set('badToken', ['abc', 'def', 'ghi'].join('.'));
console.log('X-Student-Id: ' + sid + '  →  ' + pm.request.method + ' ' + pm.request.url.toString());
"""

# ----------------------------------------------------------------------------------------------
# JSON Schema (chốt sau audit; không dùng "format" để Newman/ajv không báo unknown format)
# ----------------------------------------------------------------------------------------------
SCHEMAS = {
    "LOGIN_200": {"type": "object", "required": ["token", "user"], "additionalProperties": False, "properties": {
        "message": {"type": "string"}, "token": {"type": "string", "pattern": r"^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$"},
        "user": {"type": "object", "required": ["id", "name", "email", "role"], "additionalProperties": False, "properties": {
            "id": {"type": "integer", "minimum": 1}, "name": {"type": "string"}, "email": {"type": "string"},
            "role": {"type": "string", "enum": ["user", "admin"]}, "phone": {"type": ["string", "null"]},
            "shipping_address": {"type": ["string", "null"]}}}}},
    "ERROR": {"type": "object", "required": ["error"], "additionalProperties": False, "properties": {"error": {"type": "string", "minLength": 1}}},
    "COUPON_200": {"type": "object", "required": ["discount_amount", "final_amount"], "properties": {
        "success": {"type": "boolean"}, "coupon_id": {"type": "integer", "minimum": 1}, "discount_amount": {"type": "number", "minimum": 0},
        "final_amount": {"type": "number", "minimum": 0}, "message": {"type": "string"}}},
    "IMPORT_REPORT": {"type": "object", "required": ["inserted", "errors"], "properties": {
        "message": {"type": "string"}, "inserted": {"type": "integer", "minimum": 0},
        "errors": {"type": "array", "items": {"type": "string", "minLength": 1}}}},
}

# ----------------------------------------------------------------------------------------------
# Helpers sinh request
# ----------------------------------------------------------------------------------------------
def uid():
    return str(uuid.uuid4())


def tc(id_, title, path, body=None, *, method="POST", auth=None, ctype="application/json", pre="", steps=None, after="", tests="", desc=""):
    """auth: None | tên biến token (userToken/adminToken/...) | 'raw:<giá trị header>'."""
    headers = []
    if ctype:
        headers.append({"key": "Content-Type", "value": ctype})
    if auth:
        headers.append({"key": "Authorization", "value": auth[4:] if auth.startswith("raw:") else "Bearer {{" + auth + "}}"})
    pre_js = "eval(pm.collectionVariables.get('libPre'));\n" + pre.strip() + "\n"
    if steps or after:
        pre_js += "runSteps([\n  " + ",\n  ".join(steps or []) + "\n], function () {\n" + after.strip() + "\n});\n"
    test_js = "eval(pm.collectionVariables.get('libTest'));\n" + tests.strip() + "\n"
    req = {"method": method, "header": headers,
           "url": {"raw": "{{baseUrl}}" + path, "host": ["{{baseUrl}}"], "path": [p for p in path.split("?")[0].strip("/").split("/")]},
           "description": desc}
    if body is not None:
        req["body"] = {"mode": "raw", "raw": body}
    return {"name": f"{id_} {title}", "request": req, "event": [
        {"listen": "prerequest", "script": {"type": "text/javascript", "exec": pre_js.splitlines()}},
        {"listen": "test", "script": {"type": "text/javascript", "exec": test_js.splitlines()}}]}


def folder(name, items, desc=""):
    return {"name": name, "description": desc, "item": items}


def J(obj):
    return json.dumps(obj, ensure_ascii=False)


LOGIN = "/api/login"
APPLY = "/api/apply-coupon"
USAGE = "/api/coupon-usage"
IMPORT = "/api/admin/import-products"
EM = "pm.variables.set('em', 'fr02.' + TS + '@eshop.test');"
EM2 = "pm.variables.set('emB', 'fr02b.' + TS + '@eshop.test');"

# ==============================================================================================
# A-FR02 Login
# ==============================================================================================
def fr02():
    gen = lambda id_, t, body, **k: tc(id_, t, LOGIN, body, steps=["S.probe"] + k.pop("steps", []), tests="T.generic();" + k.pop("tests", ""), **k)
    own_gen = lambda id_, t, body, **k: tc(id_, t, LOGIN, body, pre=EM + k.pop("pre", ""), steps=["S.probe", "S.reg('em')"] + k.pop("steps", []), tests="T.generic();", **k)
    D = [
        tc("A-FR02-D-01", "Đúng email + mật khẩu (user)", LOGIN, J({"email": "test@eshop.com", "password": "Test1234!"}),
           tests="T.success(); pm.test('user.email đúng', function(){ pm.expect(T.json().user.email).to.eql('test@eshop.com'); });"),
        tc("A-FR02-D-02", "Đúng email + mật khẩu (admin)", LOGIN, J({"email": "admin@eshop.com", "password": "Admin123!"}),
           tests="T.success(); pm.test('role = admin', function(){ pm.expect(T.json().user.role).to.eql('admin'); });"),
        tc("A-FR02-D-03", "Email chưa đăng ký", LOGIN, '{"email":"nobody.d03.{{ts}}@eshop.test","password":"Valid@123"}',
           tests="T.status(401); T.noToken(); T.hasError();"),
        gen("A-FR02-D-04r", "Email thiếu @", J({"email": "test.eshop.com", "password": "Test1234!"})),
        gen("A-FR02-D-05r", "Email thiếu domain", J({"email": "test@", "password": "Test1234!"})),
        gen("A-FR02-D-06r", "Email rỗng", J({"email": "", "password": "Test1234!"})),
        gen("A-FR02-D-07r", "Thiếu trường email", J({"password": "Test1234!"})),
        gen("A-FR02-D-08r", "Email kiểu số", J({"email": 12345, "password": "Test1234!"})),
        gen("A-FR02-D-09r", "Email null", J({"email": None, "password": "Test1234!"})),
        gen("A-FR02-D-11r", "Email có khoảng trắng đầu/cuối", J({"email": "  test@eshop.com  ", "password": "Test1234!"})),
        gen("A-FR02-D-12r", "Email 300 ký tự chưa đăng ký", '{"email":"{{longEmail}}","password":"Valid@123"}',
            pre="pm.variables.set('longEmail', 'a'.repeat(289) + '@eshop.test');"),
        own_gen("A-FR02-D-14", "Sai mật khẩu (tài khoản riêng)", '{"email":"{{em}}","password":"Wrong@123"}'),
        own_gen("A-FR02-D-15r", "Mật khẩu rỗng", '{"email":"{{em}}","password":""}'),
        own_gen("A-FR02-D-16r", "Thiếu trường password", '{"email":"{{em}}"}'),
        own_gen("A-FR02-D-17r", "Password kiểu số", '{"email":"{{em}}","password":12345678}'),
        own_gen("A-FR02-D-18", "Password khác hoa/thường", '{"email":"{{em}}","password":"valid@123"}'),
        own_gen("A-FR02-D-19", "Password thêm khoảng trắng cuối", '{"email":"{{em}}","password":"Valid@123 "}'),
        own_gen("A-FR02-D-22r", "Password 1.000 ký tự", '{"email":"{{em}}","password":"{{longPw}}"}',
                pre="pm.variables.set('longPw', 'A'.repeat(1000));"),
        gen("A-FR02-D-23r", "Body rỗng {}", "{}"),
        tc("A-FR02-D-24", "Body JSON hỏng", LOGIN, "{bad", tests="T.status(400);"),
    ]
    W = lambda n, name=None: f"S.wrong('em', '{name or 'wrong'}{n}')"
    three = [W(1), W(2), W(3)]
    S_ = [
        tc("A-FR02-S-01", "S0 → S1: sai 1 lần", LOGIN, '{"email":"{{em}}","password":"Wrong@123"}', pre=EM,
           steps=["S.probe", "S.reg('em')"], tests="T.generic();"),
        tc("A-FR02-S-02", "2 lần sai chưa khóa, lần 3 đúng thành công", LOGIN, '{"email":"{{em}}","password":"Valid@123"}', pre=EM,
           steps=["S.reg('em')", W(1), W(2)], tests="T.stepCode('wrong1', 401); T.stepCode('wrong2', 401); T.success();"),
        tc("A-FR02-S-04", "Đúng mật khẩu ngay sau 3 lần sai bị từ chối (đang khóa)", LOGIN, '{"email":"{{em}}","password":"Valid@123"}', pre=EM,
           steps=["S.reg('em')"] + three, tests="T.locked();"),
        tc("A-FR02-S-05r", "Vẫn khóa sau 29 s", LOGIN, '{"email":"{{em}}","password":"Valid@123"}', pre=EM,
           steps=["S.reg('em')"] + three, after="setTimeout(function(){}, 29000);", tests="T.locked();"),
        tc("A-FR02-S-06r", "Hết khóa sau 31 s, đăng nhập đúng thành công", LOGIN, '{"email":"{{em}}","password":"Valid@123"}', pre=EM,
           steps=["S.reg('em')"] + three, after="setTimeout(function(){}, 31000);", tests="T.success();"),
        tc("A-FR02-S-07", "Hết khóa + đúng đưa bộ đếm về 0", LOGIN, '{"email":"{{em}}","password":"Valid@123"}', pre=EM,
           steps=["S.reg('em')"] + three + ["Object.assign(S.login('em', null, null, null, 'correct after 31s'), {wait: 31000})", W(4), W(5)],
           tests="T.stepCode('correct after 31s', 200); T.stepCode('wrong4', 401); T.stepCode('wrong5', 401); T.success();"),
        tc("A-FR02-S-08", "Đúng ở lần 3 đưa bộ đếm về 0", LOGIN, '{"email":"{{em}}","password":"Valid@123"}', pre=EM,
           steps=["S.reg('em')", W(1), W(2), "S.login('em', null, null, null, 'correct3')", W(4), W(5)],
           tests="T.stepCode('correct3', 200); T.success();"),
        tc("A-FR02-S-09r", "Sai thêm trong lúc khóa vẫn bị khóa", LOGIN, '{"email":"{{em}}","password":"Wrong@123"}', pre=EM,
           steps=["S.reg('em')"] + three, tests="T.locked();"),
        tc("A-FR02-S-10", "Khóa tài khoản A không ảnh hưởng tài khoản B", LOGIN, '{"email":"{{emB}}","password":"Valid@123"}', pre=EM + EM2,
           steps=["S.reg('em')", "S.reg('emB')"] + three, tests="T.success();"),
        tc("A-FR02-S-11", "Sai xen kẽ đúng không cộng dồn", LOGIN, '{"email":"{{em}}","password":"Valid@123"}', pre=EM,
           steps=["S.reg('em')", W(1), "S.login('em', null, null, null, 'ok1')", W(2), "S.login('em', null, null, null, 'ok2')", W(3), W(4)],
           tests="T.stepCode('ok1', 200); T.stepCode('ok2', 200); T.success();"),
        tc("A-FR02-S-12r", "Trong lúc khóa: sai và đúng trả cùng status, cùng error", LOGIN, '{"email":"{{em}}","password":"Valid@123"}', pre=EM,
           steps=["S.reg('em')"] + three + ["S.wrong('em', 'wrong-locked')"],
           tests="var w = T.step('wrong-locked'); T.locked(); pm.test('Cùng status với lần sai', function(){ pm.expect(pm.response.code).to.eql(w.code); });"
                 " pm.test('Cùng error với lần sai', function(){ pm.expect(T.json().error).to.eql(w.json.error); });"),
    ]
    SEC = [
        tc("A-FR02-SEC-01", "Response không lộ mật khẩu (SEC-01)", LOGIN, J({"email": "test@eshop.com", "password": "Test1234!"}),
           tests="T.success(); T.bodyNotContains(['Test1234!']);"),
        tc("A-FR02-SEC-02", "Không lộ trường xác thực nội bộ", LOGIN, J({"email": "test@eshop.com", "password": "Test1234!"}),
           tests="T.status(200); ['reset_token','login_attempts','locked_until'].forEach(function(k){ pm.test('user không có ' + k, function(){ pm.expect(T.json().user).to.not.have.property(k); }); });"),
        gen("A-FR02-SEC-04", "SQLi comment ở email (SEC-05)", J({"email": "test@eshop.com' --", "password": "x"})),
        gen("A-FR02-SEC-05", "SQLi luôn đúng", J({"email": "' OR '1'='1", "password": "' OR '1'='1"})),
        own_gen("A-FR02-SEC-06", "SQLi ở password (tài khoản riêng)", '{"email":"{{em}}","password":"\' OR 1=1 --"}'),
        tc("A-FR02-SEC-07", "SQLi UNION không lộ lỗi CSDL", LOGIN, J({"email": "x' UNION SELECT 1,2,3 --", "password": "x"}),
           tests="T.is4xx(); T.noToken(); T.bodyNotContains(['SQLITE','syntax','users']);"),
        gen("A-FR02-SEC-08", "Email / password kiểu object", J({"email": {"$ne": None}, "password": {"$ne": None}})),
        tc("A-FR02-SEC-09", "Email không tồn tại và sai mật khẩu trả giống nhau", LOGIN, '{"email":"{{em}}","password":"Wrong@123"}', pre=EM,
           steps=["S.reg('em')", "{ name: 'ghost', path: '/api/login', body: function(){ return { email: 'nobody.sec09.' + TS + '@eshop.test', password: 'Wrong@123' }; } }"],
           tests="var g = T.step('ghost'); pm.test('Cùng status', function(){ pm.expect(pm.response.code).to.eql(g.code); });"
                 " pm.test('Cùng error', function(){ pm.expect(T.json().error).to.eql(g.json.error); });"),
        tc("A-FR02-SEC-12r", "Dò email qua cơ chế khóa: email ma và email thật trả giống nhau", LOGIN, '{"email":"{{em}}","password":"Wrong@123"}', pre=EM + "pm.variables.set('ghost', 'ghost.' + TS + '@eshop.test');",
           steps=["S.wrong('ghost','g1')", "S.wrong('ghost','g2')", "S.wrong('ghost','g3')", "S.wrong('ghost','g4')", "S.reg('em')", W(1, "r"), W(2, "r"), W(3, "r")],
           tests="var real = [T.step('r1'), T.step('r2'), T.step('r3'), {code: pm.response.code, json: T.json()}];"
                 " [1,2,3,4].forEach(function(k){ var g = T.step('g' + k), r = real[k-1];"
                 " pm.test('Lần ' + k + ': cùng status', function(){ pm.expect(r.code).to.eql(g.code); });"
                 " pm.test('Lần ' + k + ': cùng error', function(){ pm.expect(r.json.error).to.eql(g.json.error); }); });"),
        tc("A-FR02-SEC-15r", "Token admin kèm theo không thay được mật khẩu", LOGIN, '{"email":"{{em}}","password":"Wrong@123"}', auth="adminToken", pre=EM,
           steps=["S.adminToken", "S.probe", "S.reg('em')"], tests="T.generic();"),
        tc("A-FR02-SEC-16", "Lỗi không phản xạ <script>", LOGIN, J({"email": "<script>alert(1)</script>@x.com", "password": "x"}),
           tests="T.is4xx(); T.bodyNotContains(['<script>']);"),
    ]
    SC = [
        tc("A-FR02-SC-01", "200 khớp LOGIN_200", LOGIN, J({"email": "test@eshop.com", "password": "Test1234!"}),
           tests="T.status(200); pm.test('Content-Type JSON', function(){ pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json'); }); T.schema('LOGIN_200');"),
        tc("A-FR02-SC-03", "Kiểu và giá trị trường user", LOGIN, J({"email": "test@eshop.com", "password": "Test1234!"}),
           tests="T.status(200); var u = T.json().user; pm.test('id nguyên ≥ 1', function(){ pm.expect(u.id).to.be.a('number').and.at.least(1); pm.expect(u.id % 1).to.eql(0); });"
                 " pm.test('email đúng', function(){ pm.expect(u.email).to.eql('test@eshop.com'); }); pm.test('role = user', function(){ pm.expect(u.role).to.eql('user'); });"),
        tc("A-FR02-SC-04", "200 admin khớp LOGIN_200", LOGIN, J({"email": "admin@eshop.com", "password": "Admin123!"}),
           tests="T.status(200); T.schema('LOGIN_200'); pm.test('role = admin', function(){ pm.expect(T.json().user.role).to.eql('admin'); });"),
        tc("A-FR02-SC-05r", "Payload JWT khớp user", LOGIN, J({"email": "test@eshop.com", "password": "Test1234!"}),
           tests="T.status(200); var j = T.json(), p = T.jwt(j.token); pm.test('payload.id = user.id', function(){ pm.expect(p.id).to.eql(j.user.id); });"
                 " pm.test('payload.role = user.role', function(){ pm.expect(p.role).to.eql(j.user.role); });"),
        tc("A-FR02-SC-06", "401 khớp ERROR", LOGIN, '{"email":"{{em}}","password":"Wrong@123"}', pre=EM, steps=["S.reg('em')"],
           tests="T.status(401); T.schema('ERROR'); T.noToken();"),
        tc("A-FR02-SC-08r", "Đang khóa: 4xx khớp ERROR", LOGIN, '{"email":"{{em}}","password":"Valid@123"}', pre=EM, steps=["S.reg('em')"] + three,
           tests="T.is4xx(); T.schema('ERROR'); T.noToken();"),
        tc("A-FR02-SC-09r", "JSON hỏng không lộ stack trace", LOGIN, "{bad",
           tests="T.status(400); T.bodyNotContains(['node_modules', ' at ', ':\\\\']);"),
    ]
    E = [
        tc("A-FR02-E-01", "Gửi kèm role=admin không leo quyền", LOGIN, J({"email": "test@eshop.com", "password": "Test1234!", "role": "admin"}),
           tests="T.status(200); pm.test('user.role = user', function(){ pm.expect(T.json().user.role).to.eql('user'); });"
                 " pm.test('JWT role = user', function(){ pm.expect(T.jwt(T.json().token).role).to.eql('user'); });"),
        tc("A-FR02-E-02", "Gửi login_attempts=0 không reset được bộ đếm", LOGIN, '{"email":"{{em}}","password":"Valid@123"}', pre=EM,
           steps=["S.reg('em')", W(1), W(2), "S.wrong('em', 'wrong3+reset', {login_attempts: 0, locked_until: null})"], tests="T.locked();"),
        tc("A-FR02-E-03", "Vượt khóa bằng email viết HOA", LOGIN, '{"email":"{{emUp}}","password":"Valid@123"}',
           pre=EM + "pm.variables.set('emUp', V('em').toUpperCase());", steps=["S.reg('em')"] + three, tests="T.noToken();"),
        tc("A-FR02-E-04", "Vượt khóa bằng khoảng trắng", LOGIN, '{"email":" {{em}} ","password":"Valid@123"}', pre=EM,
           steps=["S.reg('em')"] + three, tests="T.noToken();"),
        tc("A-FR02-E-05", "Payload JWT không chứa dữ liệu nhạy cảm", LOGIN, J({"email": "test@eshop.com", "password": "Test1234!"}),
           tests="T.status(200); var p = T.jwt(T.json().token); ['password','email','reset_token'].forEach(function(k){ pm.test('payload không có ' + k, function(){ pm.expect(p).to.not.have.property(k); }); });"),
        tc("A-FR02-E-06", "Mật khẩu Unicode tiếng Việt", LOGIN, '{"email":"{{em}}","password":"Mật@Khẩu1"}', pre=EM,
           steps=["S.reg('em', 'Mật@Khẩu1')"], tests="T.success();"),
        tc("A-FR02-E-07", "Content-Type form-urlencoded", LOGIN, "email=test%40eshop.com&password=Test1234%21",
           ctype="application/x-www-form-urlencoded", tests="T.is4xx(); T.noToken();"),
        gen("A-FR02-E-08", "Null byte trong email", '{"email":"test@eshop.com\\u0000","password":"Test1234!"}'),
    ]
    return folder("A-FR02 Login", [folder("Domain", D), folder("State", S_), folder("Security", SEC), folder("Schema", SC), folder("Extend", E)],
                  "POST /api/login. TC từ testcases/A-FR02.md (sau audit mục 5 + tự thêm mục 6). Oracle O1–O6.")

# ==============================================================================================
# B-FR09 Coupon
# ==============================================================================================
OWN = "pm.variables.set('em', 'fr09.' + TS + '@eshop.test');"
OWN_STEPS = ["S.reg('em')", "S.login('em', null, 'tok', 'uid')"]


def fr09():
    U = "userToken"
    ap = lambda id_, t, body, tests, **k: tc(id_, t, APPLY, body, auth=U, steps=["S.userToken"] + k.pop("steps", []), tests=tests, **k)
    D = [
        ap("B-FR09-D-01", "SAVE10 500.000", J({"code": "SAVE10", "total_amount": 500000, "user_id": 2}), "T.coupon(50000, 450000);"),
        ap("B-FR09-D-02", "BIGBUY 600.000", J({"code": "BIGBUY", "total_amount": 600000, "user_id": 2}), "T.coupon(50000, 550000);"),
        ap("B-FR09-D-03", "VIP100 400.000", J({"code": "VIP100", "total_amount": 400000, "user_id": 2}), "T.coupon(100000, 300000);"),
        ap("B-FR09-D-04", "Mã không tồn tại", J({"code": "NOPE2026", "total_amount": 500000, "user_id": 2}), "T.reject();"),
        ap("B-FR09-D-05", "Mã rỗng", J({"code": "", "total_amount": 500000, "user_id": 2}), "T.reject();"),
        ap("B-FR09-D-06", "Thiếu code", J({"total_amount": 500000, "user_id": 2}), "T.reject();"),
        ap("B-FR09-D-09", "SAVE10 min − 1", J({"code": "SAVE10", "total_amount": 299999, "user_id": 2}), "T.reject();"),
        ap("B-FR09-D-10", "SAVE10 = min (C3 >=)", J({"code": "SAVE10", "total_amount": 300000, "user_id": 2}), "T.coupon(30000, 270000);"),
        ap("B-FR09-D-11", "SAVE10 min + 10", J({"code": "SAVE10", "total_amount": 300010, "user_id": 2}), "T.coupon(30001, 270009);"),
        ap("B-FR09-D-12", "BIGBUY = min", J({"code": "BIGBUY", "total_amount": 500000, "user_id": 2}), "T.coupon(50000, 450000);"),
        ap("B-FR09-D-13", "BIGBUY min − 1", J({"code": "BIGBUY", "total_amount": 499999, "user_id": 2}), "T.reject();"),
        ap("B-FR09-D-14", "VIP100 = min", J({"code": "VIP100", "total_amount": 300000, "user_id": 2}), "T.coupon(100000, 200000);"),
        ap("B-FR09-D-15", "Tổng 0", J({"code": "SAVE10", "total_amount": 0, "user_id": 2}), "T.reject();"),
        ap("B-FR09-D-16", "Tổng âm", J({"code": "SAVE10", "total_amount": -100000, "user_id": 2}), "T.reject();"),
        ap("B-FR09-D-17r", "Tổng là chuỗi số", J({"code": "SAVE10", "total_amount": "500000", "user_id": 2}),
           "T.not5xx(); if (pm.response.code === 200) { pm.test('Nếu 200 thì discount = 50.000', function(){ pm.expect(T.json().discount_amount).to.eql(50000); }); }"),
        ap("B-FR09-D-18", "Thiếu total_amount", J({"code": "SAVE10", "user_id": 2}), "T.reject();"),
        ap("B-FR09-D-19", "Tổng rất lớn", J({"code": "SAVE10", "total_amount": 1000000000, "user_id": 2}), "T.coupon(100000000, 900000000);"),
        ap("B-FR09-D-20", "EXPIRED (C2)", J({"code": "EXPIRED", "total_amount": 500000, "user_id": 2}), "T.reject();"),
        ap("B-FR09-D-21", "Thiếu user_id", J({"code": "VIP100", "total_amount": 400000}), "T.coupon(100000, 300000);"),
    ]
    cid = "function(){ return V('cid'); }"
    save_cid = "{ cid: function(j){ return j.coupon_id; } }"
    own = lambda id_, t, body, tests, steps=None, pre="": tc(id_, t, APPLY, body[:-1] + ',"user_id":{{uid}}}', auth="tok", pre=OWN + pre, steps=OWN_STEPS + (steps or []), tests=tests)
    S_ = [
        own("B-FR09-S-01", "SAVE10 dùng 1/1 rồi bị từ chối", J({"code": "SAVE10", "total_amount": 500000}), "T.stepCode('apply1', 200); T.stepCode('usage1', 200); T.reject();",
            [f"S.apply('tok','SAVE10',500000,'apply1',{save_cid})", f"S.usage('tok',{cid},'usage1')"]),
        own("B-FR09-S-02", "VIP100 dùng 2/2 rồi bị từ chối", J({"code": "VIP100", "total_amount": 400000}), "T.stepCode('usage2', 200); T.reject();",
            [f"S.apply('tok','VIP100',400000,'apply1',{save_cid})", f"S.usage('tok',{cid},'usage1')", f"S.apply('tok','VIP100',400000,'apply2',{save_cid})", f"S.usage('tok',{cid},'usage2')"]),
        own("B-FR09-S-03", "VIP100 dùng 1/2 vẫn được", J({"code": "VIP100", "total_amount": 400000}), "T.coupon(100000, 300000);",
            [f"S.apply('tok','VIP100',400000,'apply1',{save_cid})", f"S.usage('tok',{cid},'usage1')"]),
        own("B-FR09-S-04", "Chỉ apply (chưa ghi lượt) không tiêu lượt", J({"code": "SAVE10", "total_amount": 500000}), "T.coupon(50000, 450000);",
            ["S.apply('tok','SAVE10',500000,'apply1')"]),
        tc("B-FR09-S-05", "Lượt dùng tính theo từng user", APPLY, '{"code":"SAVE10","total_amount":500000,"user_id":{{uidB}}}', auth="tokB",
           pre=OWN + "pm.variables.set('emB', 'fr09b.' + TS + '@eshop.test');",
           steps=OWN_STEPS + [f"S.apply('tok','SAVE10',500000,'A apply',{save_cid})", f"S.usage('tok',{cid},'A usage')", "S.reg('emB')", "S.login('emB', null, 'tokB', 'uidB')"],
           tests="T.coupon(50000, 450000);"),
        own("B-FR09-S-06", "Mã admin tạo → xóa → không áp dụng được", '{"code":"{{c06}}","total_amount":200000}', "T.stepCode('apply before delete', 200); T.reject();",
            ["S.adminToken", "S.coupon('c06','S06','fixed',20000,100000,'2099-12-31',1)", "S.apply('tok', function(){ return V('c06'); }, 200000, 'apply before delete')",
             "{ name: 'admin delete', method: 'DELETE', path: function(){ return '/api/admin/coupons/' + V('c06Id'); }, token: 'adminToken' }"]),
        own("B-FR09-S-07", "Mã hết hạn hôm qua", '{"code":"{{c07}}","total_amount":200000}', "T.reject();",
            ["S.adminToken", "S.coupon('c07','S07','fixed',20000,100000,function(){ return day(-1); },1)"]),
        own("B-FR09-S-08", "Mã hết hạn ngày mai (còn hạn)", '{"code":"{{c08}}","total_amount":200000}', "T.coupon(20000, 180000);",
            ["S.adminToken", "S.coupon('c08','S08','fixed',20000,100000,function(){ return day(1); },1)"]),
    ]
    SEC = [
        tc("B-FR09-SEC-01", "apply không token (C4)", APPLY, J({"code": "SAVE10", "total_amount": 500000, "user_id": 2}), tests="T.auth401();"),
        tc("B-FR09-SEC-02", "apply token sai", APPLY, J({"code": "SAVE10", "total_amount": 500000, "user_id": 2}), auth="raw:Bearer {{badToken}}", tests="T.auth401();"),
        tc("B-FR09-SEC-03", "IDOR: đổi user_id sang người chưa dùng để vượt C5", APPLY, '{"code":"SAVE10","total_amount":500000,"user_id":{{uidB}}}', auth="tok",
           pre=OWN + "pm.variables.set('emB', 'fr09b.' + TS + '@eshop.test');",
           steps=OWN_STEPS + [f"S.apply('tok','SAVE10',500000,'A apply',{save_cid})", f"S.usage('tok',{cid},'A usage')", "S.reg('emB')", "S.login('emB', null, 'tokB', 'uidB')"],
           tests="T.reject();"),
        tc("B-FR09-SEC-04", "IDOR: user_id của người đã hết lượt không chặn người hợp lệ", APPLY, '{"code":"SAVE10","total_amount":500000,"user_id":{{uidB}}}', auth="tok",
           pre=OWN + "pm.variables.set('emB', 'fr09b.' + TS + '@eshop.test');",
           steps=OWN_STEPS + ["S.reg('emB')", "S.login('emB', null, 'tokB', 'uidB')", f"S.apply('tokB','SAVE10',500000,'B apply',{save_cid})", f"S.usage('tokB',{cid},'B usage')"],
           tests="T.coupon(50000, 450000);"),
        ap("B-FR09-SEC-05", "SQLi luôn đúng ở code", J({"code": "' OR '1'='1", "total_amount": 500000, "user_id": 2}), "T.reject();"),
        ap("B-FR09-SEC-06", "SQLi comment ở code", J({"code": "SAVE10' --", "total_amount": 500000, "user_id": 2}), "T.reject();"),
        tc("B-FR09-SEC-07", "coupon-usage không token", USAGE, J({"coupon_id": 1}), tests="T.auth401();"),
        tc("B-FR09-SEC-08", "coupon-usage token sai", USAGE, J({"coupon_id": 1}), auth="raw:Bearer {{badToken}}", tests="T.auth401();"),
        tc("B-FR09-SEC-09r", "coupon-usage mã không tồn tại", USAGE, J({"coupon_id": 9999}), auth="tok", pre=OWN, steps=OWN_STEPS, tests="T.is4xx();"),
        tc("B-FR09-SEC-11", "coupon-usage vượt lượt", USAGE, '{"coupon_id":{{cid}}}', auth="tok", pre=OWN,
           steps=OWN_STEPS + [f"S.apply('tok','SAVE10',500000,'apply1',{save_cid})", f"S.usage('tok',{cid},'usage1')"],
           tests="T.is4xx(); pm.sendRequest({ url: BASE + '/api/apply-coupon', method: 'POST', header: [{key:'Content-Type',value:'application/json'},{key:'X-Student-Id',value:SID},{key:'Authorization',value:'Bearer ' + V('tok')}],"
                 " body: { mode: 'raw', raw: JSON.stringify({ code: 'SAVE10', total_amount: 500000, user_id: V('uid') }) } }, function(e, r){ pm.test('Sau đó apply SAVE10 vẫn bị từ chối (lượt không bị ghi thêm sai)', function(){ pm.expect(r.code).to.be.within(400, 499); }); });"),
        tc("B-FR09-SEC-12", "coupon-usage thiếu coupon_id", USAGE, "{}", auth="tok", pre=OWN, steps=OWN_STEPS, tests="T.is4xx();"),
    ]
    SC = [
        ap("B-FR09-SC-01", "apply 200 khớp COUPON_200", J({"code": "SAVE10", "total_amount": 500000, "user_id": 2}),
           "T.status(200); pm.test('Content-Type JSON', function(){ pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json'); }); T.schema('COUPON_200');"),
        ap("B-FR09-SC-02", "final = total − discount, discount ≤ total", J({"code": "SAVE10", "total_amount": 500000, "user_id": 2}),
           "T.status(200); var j = T.json(); pm.test('final = total − discount', function(){ pm.expect(j.final_amount).to.eql(500000 - j.discount_amount); });"
           " pm.test('discount ≤ total', function(){ pm.expect(j.discount_amount).to.be.at.most(500000); });"),
        ap("B-FR09-SC-03", "apply 200 (fixed) khớp COUPON_200", J({"code": "BIGBUY", "total_amount": 600000, "user_id": 2}),
           "T.status(200); T.schema('COUPON_200'); pm.test('discount = 50.000', function(){ pm.expect(T.json().discount_amount).to.eql(50000); });"),
        ap("B-FR09-SC-04", "Từ chối C1 khớp ERROR", J({"code": "NOPE2026", "total_amount": 500000, "user_id": 2}), "T.reject(); T.schema('ERROR');"),
        ap("B-FR09-SC-05", "Từ chối C3 khớp ERROR", J({"code": "SAVE10", "total_amount": 100000, "user_id": 2}), "T.reject(); T.schema('ERROR');"),
        tc("B-FR09-SC-07", "coupon-usage 401 khớp ERROR", USAGE, J({"coupon_id": 3}), tests="T.auth401(); T.schema('ERROR');"),
    ]
    E = [
        own("B-FR09-E-01", "Mã percent 100%", '{"code":"{{e01}}","total_amount":200000}', "T.coupon(200000, 0);",
            ["S.adminToken", "S.coupon('e01','E01','percent',100,100000,'2099-12-31',1)"]),
        own("B-FR09-E-02", "Hết hạn đúng hôm nay (C2 'trước expired_at')", '{"code":"{{e02}}","total_amount":200000}', "T.reject();",
            ["S.adminToken", "S.coupon('e02','E02','fixed',20000,100000,function(){ return day(0); },1)"]),
        own("B-FR09-E-03", "min_order_amount 0 và tổng 0", '{"code":"{{e03}}","total_amount":0}', "T.coupon(0, 0);",
            ["S.adminToken", "S.coupon('e03','E03','percent',10,0,'2099-12-31',1)"]),
        own("B-FR09-E-04", "Hết lượt VIP100 không ảnh hưởng SAVE10", J({"code": "SAVE10", "total_amount": 500000}), "T.coupon(50000, 450000);",
            [f"S.apply('tok','VIP100',400000,'v1',{save_cid})", f"S.usage('tok',{cid},'u1')", f"S.apply('tok','VIP100',400000,'v2',{save_cid})", f"S.usage('tok',{cid},'u2')"]),
        tc("B-FR09-E-05", "coupon-usage cho mã đã bị xóa", USAGE, '{"coupon_id":{{e05Id}}}', auth="tok", pre=OWN,
           steps=OWN_STEPS + ["S.adminToken", "S.coupon('e05','E05','fixed',20000,100000,'2099-12-31',1)",
                              "{ name: 'admin delete', method: 'DELETE', path: function(){ return '/api/admin/coupons/' + V('e05Id'); }, token: 'adminToken' }"],
           tests="T.is4xx();"),
        tc("B-FR09-E-06", "Token của user đã bị xóa (C4)", APPLY, '{"code":"SAVE10","total_amount":500000,"user_id":{{uid}}}', auth="tok", pre=OWN,
           steps=OWN_STEPS + ["S.adminToken", "{ name: 'admin delete user', method: 'DELETE', path: function(){ return '/api/admin/users/' + V('uid'); }, token: 'adminToken' }"],
           tests="T.auth401();"),
    ]
    return folder("B-FR09 Coupon", [folder("Domain", D), folder("State", S_), folder("Security", SEC), folder("Schema", SC), folder("Extend", E)],
                  "POST /api/apply-coupon, POST /api/coupon-usage. TC từ testcases/B-FR09.md. Oracle O1c / O1c-auth / O7.")

# ==============================================================================================
# C-FR16 Import
# ==============================================================================================
def fr16():
    def imp(id_, t, rows_js, tests, *, auth="adminToken", steps=None, pre="", after=""):
        """rows_js: biểu thức JS tạo body (object), dùng TS để tên duy nhất."""
        p = pre + "\npm.variables.set('payload', JSON.stringify(" + rows_js + "));"
        st = (["S.adminToken"] if auth == "adminToken" else []) + (steps or []) + ["S.count"]
        return tc(id_, t, IMPORT, "{{payload}}", auth=auth, pre=p, steps=st, after=after, tests=tests)
    row = lambda name, price=1000, cat=1, extra="": "{name:" + name + ",price:" + str(price) + ",category_id:" + str(cat) + extra + "}"
    N = lambda s: "'" + s + "-' + TS"
    D = [
        imp("C-FR16-D-01", "1 dòng hợp lệ", "{products:[" + row(N("D01"), 10000, 1, ",description:'Mô tả',imageUrl:''") + "]}", "T.importOK(1);"),
        imp("C-FR16-D-02", "3 dòng hợp lệ", "{products:[" + ",".join(row(N("D02" + c)) for c in "abc") + "]}", "T.importOK(3);"),
        imp("C-FR16-D-03", "Mảng rỗng", "{products:[]}", "T.reqReject();"),
        imp("C-FR16-D-04", "products là object", "{products:{name:'x',price:1}}", "T.reqReject();"),
        imp("C-FR16-D-05", "products là chuỗi", "{products:'abc'}", "T.reqReject();"),
        imp("C-FR16-D-06", "Thiếu products", "{}", "T.reqReject();"),
        imp("C-FR16-D-07", "Tên rỗng", "{products:[{name:'',price:10000,category_id:1}]}", "T.rollback();"),
        imp("C-FR16-D-08", "Thiếu tên", "{products:[{price:10000,category_id:1}]}", "T.rollback();"),
        imp("C-FR16-D-10", "Tên 255 ký tự", "{products:[{name:('D10' + TS + 'x'.repeat(255)).slice(0,255),price:10000,category_id:1}]}", "T.importOK(1);"),
        imp("C-FR16-D-11", "Tên 256 ký tự", "{products:[{name:('D11' + TS + 'x'.repeat(256)).slice(0,256),price:10000,category_id:1}]}", "T.rollback();"),
        imp("C-FR16-D-12", "Giá = 1", "{products:[" + row(N("D12"), 1) + "]}", "T.importOK(1);"),
        imp("C-FR16-D-13", "Giá = 0", "{products:[" + row(N("D13"), 0) + "]}", "T.rollback();"),
        imp("C-FR16-D-14", "Giá = −1", "{products:[" + row(N("D14"), -1) + "]}", "T.rollback();"),
        imp("C-FR16-D-15", "Giá thập phân 0.5", "{products:[" + row(N("D15"), 0.5) + "]}", "T.importOK(1);"),
        imp("C-FR16-D-17", "Giá chuỗi chữ", "{products:[" + row(N("D17"), "'abc'") + "]}", "T.rollback();"),
        imp("C-FR16-D-18", "Thiếu giá", "{products:[{name:" + N("D18") + ",category_id:1}]}", "T.rollback();"),
        imp("C-FR16-D-19", "Giá null", "{products:[" + row(N("D19"), "null") + "]}", "T.rollback();"),
        imp("C-FR16-D-20", "Danh mục 2", "{products:[" + row(N("D20"), 10000, 2) + "]}", "T.importOK(1);"),
        imp("C-FR16-D-21", "Danh mục 999 (không có)", "{products:[" + row(N("D21"), 10000, 999) + "]}", "T.rollback();"),
        imp("C-FR16-D-22r", "Thiếu danh mục (FR-15 bắt buộc)", "{products:[{name:" + N("D22") + ",price:10000}]}", "T.rollback();"),
        imp("C-FR16-D-23", "Danh mục là chuỗi", "{products:[" + row(N("D23"), 10000, "'abc'") + "]}", "T.rollback();"),
        imp("C-FR16-D-24", "description / imageUrl rỗng", "{products:[" + row(N("D24"), 10000, 1, ",description:'',imageUrl:''") + "]}", "T.importOK(1);"),
    ]
    S_ = [
        imp("C-FR16-S-01", "3 dòng đúng → +3, đọc lại đủ tên", "{products:[" + ",".join(row(N("S01" + c)) for c in "abc") + "]}",
            "T.importOK(3); T.names(['a','b','c'].map(function(c){ return 'S01' + c + '-' + V('ts'); }), true);"),
        imp("C-FR16-S-02", "Rollback: dòng lỗi ở đầu", "{products:[" + row(N("S02a"), -5) + "," + row(N("S02b")) + "," + row(N("S02c"), 2000) + "]}",
            "T.rollback(); T.names(['S02b-' + V('ts'), 'S02c-' + V('ts')], false);"),
        imp("C-FR16-S-03", "Rollback: dòng lỗi ở giữa", "{products:[" + row(N("S03a")) + ",{name:'',price:1000,category_id:1}," + row(N("S03c")) + "]}",
            "T.rollback(); T.names(['S03a-' + V('ts'), 'S03c-' + V('ts')], false);"),
        imp("C-FR16-S-04", "Rollback: dòng lỗi ở cuối", "{products:[" + row(N("S04a")) + "," + row(N("S04b")) + "," + row(N("S04c"), "'abc'") + "]}",
            "T.rollback(); T.names(['S04a-' + V('ts'), 'S04b-' + V('ts')], false);"),
        imp("C-FR16-S-05", "Tất cả dòng lỗi", "{products:[{name:'',price:1,category_id:1}," + row(N("S05"), 0) + "]}", "T.rollback(2);"),
        imp("C-FR16-S-06", "Import trùng dữ liệu", "{products:[{name:'S06-' + TS,price:1000,category_id:1}]}", "T.importOK(1);",
            steps=["{ name: 'import lần 1', path: '/api/admin/import-products', token: 'adminToken', body: function(){ return JSON.parse(V('payload')); } }"]),
        imp("C-FR16-S-07", "Giá trị được lưu đúng", "{products:[{name:'S07-' + TS,price:12345,description:'Mô tả S07',imageUrl:'http://x/y.png',category_id:3}]}",
            "T.importOK(1); pm.sendRequest({ url: BASE + '/api/products', method: 'GET', header: [{key:'X-Student-Id',value:SID}] }, function(e, r){"
            " var p = r.json().filter(function(x){ return x.name === 'S07-' + V('ts'); })[0];"
            " pm.test('Giá trị đọc lại đúng', function(){ pm.expect(p, 'sản phẩm S07').to.be.an('object'); pm.expect(p.price).to.eql(12345); pm.expect(p.description).to.eql('Mô tả S07');"
            " pm.expect(p.imageUrl).to.eql('http://x/y.png'); pm.expect(p.category_id).to.eql(3); }); });"),
        imp("C-FR16-S-08", "Lỗi rồi sửa: không nhiễm dữ liệu", "{products:[{name:'S08A-' + TS,price:1000,category_id:1},{name:'S08B-' + TS,price:1000,category_id:1}]}",
            "T.importOK(2); pm.sendRequest({ url: BASE + '/api/products', method: 'GET', header: [{key:'X-Student-Id',value:SID}] }, function(e, r){"
            " var c = r.json().filter(function(x){ return x.name === 'S08A-' + V('ts'); }).length; pm.test('Tên A xuất hiện đúng 1 lần', function(){ pm.expect(c).to.eql(1); }); });",
            steps=["{ name: 'import lỗi', path: '/api/admin/import-products', token: 'adminToken', body: function(){ return { products: [{name:'S08A-' + TS, price:1000, category_id:1}, {name:'', price:1000, category_id:1}] }; } }"]),
    ]
    tamper = ("var p = JSON.parse(unb64u(pm.collectionVariables.get('userToken').split('.')[1])); p.role = 'admin';"
              " var parts = pm.collectionVariables.get('userToken').split('.'); parts[1] = b64u(JSON.stringify(p)); pm.variables.set('tampered', parts.join('.'));")
    SEC = [
        imp("C-FR16-SEC-01", "Không token (SEC-02)", "{products:[" + row(N("SEC01")) + "]}", "T.status(401); T.db(0, 'DB không đổi');", auth=None),
        imp("C-FR16-SEC-02", "Token sai", "{products:[" + row(N("SEC02")) + "]}", "T.status(401); T.db(0, 'DB không đổi');", auth="raw:Bearer {{badToken}}"),
        imp("C-FR16-SEC-03", "Token user thường (SEC-03)", "{products:[" + row(N("SEC03")) + "]}", "T.status(403); T.db(0, 'DB không đổi');", auth="userToken", steps=["S.userToken"]),
        imp("C-FR16-SEC-04", "Token sửa payload role=admin", "{products:[" + row(N("SEC04")) + "]}", "T.status(401); T.db(0, 'DB không đổi');", auth="tampered",
            steps=["S.userToken"], after=tamper),
        imp("C-FR16-SEC-05", "SQLi trong name (SEC-05)", "{products:[{name:\"SEC05'); DROP TABLE products; --\" + TS,price:1000,category_id:1}]}",
            "T.importOK(1); T.names([\"SEC05'); DROP TABLE products; --\" + V('ts')], true);"),
        imp("C-FR16-SEC-06", "SQLi trong category_id", "{products:[{name:'SEC06-' + TS,price:1000,category_id:'1; DROP TABLE products'}]}", "T.rollback();"),
        imp("C-FR16-SEC-09r", "1.000 dòng hợp lệ", "{products:Array.from({length:1000}, function(_, i){ return {name:'SEC09-' + TS + '-' + i, price:1000, category_id:1}; })}",
            "T.not5xx(); T.importOK(1000);"),
    ]
    SC = [
        imp("C-FR16-SC-01r", "200 khớp IMPORT_REPORT", "{products:[" + row(N("SC01a")) + "," + row(N("SC01b")) + "]}",
            "T.status(200); pm.test('Content-Type JSON', function(){ pm.expect(pm.response.headers.get('Content-Type')).to.include('application/json'); }); T.schema('IMPORT_REPORT');"),
        imp("C-FR16-SC-02", "Số liệu báo cáo", "{products:[" + row(N("SC02a")) + "," + row(N("SC02b")) + "]}", "T.importOK(2);"),
        imp("C-FR16-SC-03", "Có dòng lỗi: báo cáo + rollback", "{products:[" + row(N("SC03a")) + ",{name:'',price:1000,category_id:1}," + row(N("SC03c"), -1) + "]}",
            "T.schema('IMPORT_REPORT'); T.rollback(2); pm.test('errors có đúng 2 phần tử', function(){ pm.expect(T.json().errors.length).to.eql(2); });"),
        imp("C-FR16-SC-04", "products rỗng khớp ERROR", "{products:[]}", "T.is4xx(); T.schema('ERROR');"),
        imp("C-FR16-SC-05", "401 khớp ERROR", "{products:[" + row(N("SC05")) + "]}", "T.status(401); T.schema('ERROR');", auth=None),
        imp("C-FR16-SC-06", "403 khớp ERROR", "{products:[" + row(N("SC06")) + "]}", "T.status(403); T.schema('ERROR');", auth="userToken", steps=["S.userToken"]),
        imp("C-FR16-SC-07r", "Mỗi lỗi một lý do riêng", "{products:[{name:'',price:1000,category_id:1}," + row(N("SC07"), 0) + "]}",
            "pm.test('errors có đúng 2 phần tử, khác nhau, không rỗng', function(){ var e = T.json().errors; pm.expect(e).to.have.length(2); pm.expect(e[0]).to.not.eql(e[1]);"
            " e.forEach(function(x){ pm.expect(x).to.be.a('string').and.not.empty; }); });"),
    ]
    E = [
        imp("C-FR16-E-01", "Danh mục đã bị xóa", "{products:[{name:'E01-' + TS,price:1000,category_id:Number(V('catId'))}]}", "T.rollback();",
            steps=["{ name: 'create category', path: '/api/categories', token: 'adminToken', body: function(){ return { name: 'E01cat-' + TS }; }, save: { catId: function(j){ return j.id; } } }",
                   "{ name: 'delete category', method: 'DELETE', path: function(){ return '/api/categories/' + V('catId'); }, token: 'adminToken' }"],
            after="pm.variables.set('payload', JSON.stringify({products:[{name:'E01-' + TS, price:1000, category_id:Number(V('catId'))}]}));"),
        imp("C-FR16-E-02", "Trường id không ghi đè sản phẩm có sẵn", "{products:[{id:1,name:'E02-' + TS,price:1,category_id:1}]}",
            "T.importOK(1); pm.sendRequest({ url: BASE + '/api/products', method: 'GET', header: [{key:'X-Student-Id',value:SID}] }, function(e, r){"
            " var p1 = r.json().filter(function(x){ return x.id === 1; })[0];"
            " pm.test('Sản phẩm id 1 giữ nguyên tên / giá', function(){ pm.expect(p1.name).to.eql(V('p1name')); pm.expect(String(p1.price)).to.eql(String(V('p1price'))); }); });",
            steps=["{ name: 'read product 1', method: 'GET', path: '/api/products', save: { p1name: function(j){ return j.filter(function(x){ return x.id === 1; })[0].name; },"
                   " p1price: function(j){ return j.filter(function(x){ return x.id === 1; })[0].price; } } }"]),
        imp("C-FR16-E-03", "Tên 255 ký tự tiếng Việt", "{products:[{name:'E03' + 'ấ'.repeat(252),price:1000,category_id:1}]}",
            "T.importOK(1); T.names(['E03' + 'ấ'.repeat(252)], true);"),
        imp("C-FR16-E-04", "Rollback lô 501 dòng, lỗi ở cuối", "{products:Array.from({length:500}, function(_, i){ return {name:'E04-' + TS + '-' + i, price:1000, category_id:1}; }).concat([{name:'',price:1000,category_id:1}])}",
            "T.rollback();"),
        imp("C-FR16-E-05", "Phần tử null trong mảng", "{products:[{name:'E05-' + TS,price:1000,category_id:1}, null]}", "T.not5xx(); T.rollback();"),
        imp("C-FR16-E-06", "category_id = 0", "{products:[{name:'E06-' + TS,price:1000,category_id:0}]}", "T.rollback();"),
    ]
    return folder("C-FR16 Import", [folder("Domain", D), folder("State", S_), folder("Security", SEC), folder("Schema", SC), folder("Extend", E)],
                  "POST /api/admin/import-products. TC từ testcases/C-FR16.md. Oracle O1i / O1i-req / O1i-auth / O8 (đếm DB qua GET /api/products).")

# ==============================================================================================
# ==============================================================================================
# DD-FR02: data-driven (Collection Runner / newman -d postman/data/fr02_login_data.csv)
# ==============================================================================================
def dd_fr02():
    pre = ("if (!pm.iterationData.has('dd_id')) {\n"
           "  console.log('DD-FR02: không có data file, bỏ qua request (chạy bằng Runner hoặc newman -d)');\n"
           "  pm.execution.skipRequest();\n"
           "} else {\n"
           "  pm.variables.set('ddBody', JSON.stringify({ email: pm.iterationData.get('email'), password: pm.iterationData.get('password') }));\n"
           "  console.log('DD ' + pm.iterationData.get('dd_id') + ' (' + pm.iterationData.get('ref_tc') + '): ' + pm.iterationData.get('note'));\n"
           "  runSteps([S.probe]);\n"
           "}")
    tests = ("var d = pm.iterationData; var exp = Number(d.get('expected_status'));\n"
             "pm.test('[' + d.get('dd_id') + ' / ' + d.get('ref_tc') + '] ' + d.get('note'), function () { pm.expect(pm.response.code).to.be.oneOf([200, 400, 401, 403, 404]); });\n"
             "if (exp === 200) { T.success(); } else { T.generic(); }")
    r = tc("A-FR02-DD", "Đăng nhập theo data file (9 dòng)", LOGIN, "{{ddBody}}", pre=pre, tests=tests,
           desc="Data-driven: mỗi dòng của postman/data/fr02_login_data.csv là 1 iteration. Chỉ dùng các TC FR-02 không đổi trạng thái DB "
                "(không có dòng sai mật khẩu trên tài khoản có thật), nên chạy lại bao nhiêu lần cũng không khóa tài khoản. "
                "Không có data file thì request tự bỏ qua.")
    return folder("DD-FR02 Login (data file)", [r], "Collection Runner với data file cho FR-02. Oracle như A-FR02 (O1, SEC-01).")


# ==============================================================================================
# Mock: request gọi Postman mock server ({{mockUrl}}), mỗi request có 1 Example theo ĐẶC TẢ (hợp đồng API).
# Monitor chạy trên cloud nên không gọi được localhost: monitor chạy collection riêng HW06_Mock_Monitor vào mock.
# ==============================================================================================
JWT_EX = "mock-header.mock-payload.mock-signature"  # không dùng chuỗi eyJ…: Secret Scanner của Postman chặn import
MOCK_PRE = ("if (!pm.variables.get('mockUrl')) {\n"
            "  console.log('Mock: chưa có biến mockUrl (environment HW06 mock hoặc biến collection), bỏ qua request');\n"
            "  pm.execution.skipRequest();\n"
            "}")
MOCK_CASES = [  # tên example chỉ dùng ASCII: nó đi trong header x-mock-response-name
    # id, tiêu đề, path, body gửi, tên example, status, body example (theo đặc tả), test JS
    ("M-01", "Login thành công (FR-02, SEC-01)", "/api/login", {"email": "test@eshop.com", "password": "Test1234!"},
     "200 Login OK", 200,
     {"message": "Login successful", "token": JWT_EX, "user": {"id": 2, "name": "Test User", "email": "test@eshop.com", "role": "user"}},
     "pm.test('Status 200', function () { pm.response.to.have.status(200); });\n"
     "var j = pm.response.json();\n"
     "pm.test('Có JWT 3 phần', function () { pm.expect(j.token).to.match(/^[\\w-]+\\.[\\w-]+\\.[\\w-]+$/); });\n"
     "pm.test('user không có password (SEC-01)', function () { pm.expect(j.user).to.not.have.property('password'); });"),
    ("M-02", "Login sai: thông báo chung (FR-02)", "/api/login", {"email": "test@eshop.com", "password": "Wrong@123"},
     "401 Invalid credentials", 401, {"error": "Invalid email or password"},
     "pm.test('Status 401', function () { pm.response.to.have.status(401); });\n"
     "var j = pm.response.json();\n"
     "pm.test('Không có token', function () { pm.expect(j).to.not.have.property('token'); });\n"
     "pm.test('Có error', function () { pm.expect(j.error).to.be.a('string').and.not.empty; });"),
    ("M-03", "Apply SAVE10 500.000 (FR-09: total × value / 100)", "/api/apply-coupon", {"code": "SAVE10", "total_amount": 500000, "user_id": 2},
     "200 SAVE10 10 percent", 200,
     {"success": True, "coupon_id": 1, "discount_amount": 50000, "final_amount": 450000, "message": "Áp dụng thành công! Giảm 10%"},
     "pm.test('Status 200', function () { pm.response.to.have.status(200); });\n"
     "var j = pm.response.json();\n"
     "pm.test('discount = 500000 × 10 / 100 = 50000', function () { pm.expect(j.discount_amount).to.eql(50000); });\n"
     "pm.test('final = total − discount', function () { pm.expect(j.final_amount).to.eql(500000 - j.discount_amount); });"),
    ("M-04", "Apply dưới ngưỡng: từ chối (FR-09 C3)", "/api/apply-coupon", {"code": "SAVE10", "total_amount": 299999, "user_id": 2},
     "400 Below minimum", 400, {"error": "Đơn hàng chưa đủ giá trị tối thiểu 300,000 ₫ để áp dụng mã này"},
     "pm.test('Status 4xx', function () { pm.expect(pm.response.code).to.be.within(400, 499); });\n"
     "var j = pm.response.json();\n"
     "pm.test('Không có discount_amount', function () { pm.expect(j).to.not.have.property('discount_amount'); });"),
    ("M-05", "Import 2 dòng hợp lệ (FR-16)", "/api/admin/import-products",
     {"products": [{"name": "Mock A", "price": 10000, "category_id": 1}, {"name": "Mock B", "price": 20000, "category_id": 2}]},
     "200 Import 2 of 2", 200, {"message": "Import hoàn tất: 2/2 sản phẩm được thêm", "inserted": 2, "errors": []},
     "pm.test('Status 200', function () { pm.response.to.have.status(200); });\n"
     "var j = pm.response.json();\n"
     "pm.test('inserted = 2, errors rỗng', function () { pm.expect(j.inserted).to.eql(2); pm.expect(j.errors).to.eql([]); });"),
    ("M-06", "Import có dòng lỗi: rollback (FR-16)", "/api/admin/import-products",
     {"products": [{"name": "Mock A", "price": 10000, "category_id": 1}, {"name": "", "price": 0, "category_id": 1}]},
     "400 Rollback with reasons", 400, {"error": "Import thất bại, đã rollback", "inserted": 0, "errors": ["Dòng 2: name rỗng; price phải là số dương"]},
     "var j = pm.response.json();\n"
     "pm.test('inserted = 0 (rollback)', function () { pm.expect(j.inserted).to.eql(0); });\n"
     "pm.test('errors nêu lý do', function () { pm.expect(j.errors).to.be.an('array').with.length.of.at.least(1); });"),
]


def mock_items():
    items = []
    for id_, title, path, body, ex_name, code, ex_body, tests in MOCK_CASES:
        segs = path.strip("/").split("/")
        hdr = [{"key": "Content-Type", "value": "application/json"}, {"key": "x-mock-response-name", "value": ex_name}]
        if "admin" in path or "coupon" in path:
            hdr.append({"key": "Authorization", "value": "Bearer {{mockToken}}"})
        req = {"method": "POST", "header": hdr, "body": {"mode": "raw", "raw": json.dumps(body, ensure_ascii=False, indent=2), "options": {"raw": {"language": "json"}}},
               "url": {"raw": "{{mockUrl}}" + path, "host": ["{{mockUrl}}"], "path": segs},
               "description": f"Gọi Postman mock server. Header `x-mock-response-name` chọn Example \"{ex_name}\". Example viết theo đặc tả (hợp đồng API), không phải response thật của SUT."}
        ex_req = json.loads(json.dumps(req))
        ex_req["header"] = [h for h in ex_req["header"] if h["key"] != "x-mock-response-name"]
        status = {200: "OK", 400: "Bad Request", 401: "Unauthorized"}[code]
        items.append({"name": f"{id_} {title}", "request": req,
                      "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": MOCK_PRE.splitlines()}},
                                {"listen": "test", "script": {"type": "text/javascript", "exec": tests.splitlines()}}],
                      "response": [{"name": ex_name, "originalRequest": ex_req, "status": status, "code": code, "_postman_previewlanguage": "json",
                                    "header": [{"key": "Content-Type", "value": "application/json; charset=utf-8"}],
                                    "body": json.dumps(ex_body, ensure_ascii=False, indent=2)}]})
    return items


def mock_folder():
    return folder("Mock", mock_items(), "6 request gọi Postman mock server (biến {{mockUrl}} trong environment HW06 mock). "
                  "Mỗi request có 1 Example theo đặc tả FR-02, FR-09, FR-16. Không có mockUrl thì tự bỏ qua (Newman local, CI).")


# ----------------------------------------------------------------------------------------------
# Regression (CI): bản sao các TC đang Pass ở lần chạy chính thức (reports/newman_*.json).
# Toàn bộ suite luôn có TC Fail vì bug thật của SUT, nên pipeline chỉ "xanh" được trên tập con này.
# Không lấy TC chờ lâu (S-05r chờ 29 s, S-06 chờ 31 s) hay TC nặng (C-FR16-SEC-09r 1.000 dòng).
# REG_FAIL: TC cố ý thêm để minh họa pipeline đỏ (đúng 1 TC Fail vì bug thật).
# ----------------------------------------------------------------------------------------------
REGRESSION = {
    "A-FR02": ["A-FR02-D-03", "A-FR02-D-04r", "A-FR02-D-14", "A-FR02-D-24", "A-FR02-S-01", "A-FR02-S-04",
               "A-FR02-SEC-05", "A-FR02-SEC-09", "A-FR02-SC-06", "A-FR02-E-01"],
    "B-FR09": ["B-FR09-D-02", "B-FR09-D-04", "B-FR09-D-09", "B-FR09-D-20", "B-FR09-S-03", "B-FR09-S-07",
               "B-FR09-SEC-05", "B-FR09-SEC-07", "B-FR09-SC-02", "B-FR09-SC-03"],
    "C-FR16": ["C-FR16-D-01", "C-FR16-D-03", "C-FR16-D-07", "C-FR16-D-12", "C-FR16-S-01", "C-FR16-S-07",
               "C-FR16-SEC-01", "C-FR16-SEC-05", "C-FR16-SC-01r", "C-FR16-SC-04"],
}
REG_FAIL = []


def regression_folder(folders):
    by_id = {}
    def walk(it):
        for x in it:
            if "item" in x:
                walk(x["item"])
            else:
                by_id[x["name"].split(" ")[0]] = x
    walk(folders)
    subs = []
    for api, ids in REGRESSION.items():
        ids = ids + [t for t in REG_FAIL if t.startswith(api)]
        if ids:
            subs.append({"name": "Regression " + api, "item": [copy.deepcopy(by_id[t]) for t in ids]})
    return {"name": "Regression",
            "description": "Tập con chạy trên GitHub Actions (.github/workflows/api-tests.yml): các TC đang Pass ở lần chạy chính thức. "
                           "Toàn bộ suite luôn có TC Fail vì bug thật của SUT (docs/Bug_Report.md).",
            "item": subs}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    items = [fr02(), fr09(), fr16(), dd_fr02(), mock_folder()]
    items.append(regression_folder(items[:3]))
    variables = [{"key": "studentId", "value": "23120017"}, {"key": "adminToken", "value": ""}, {"key": "userToken", "value": ""},
                 {"key": "libPre", "value": LIB_PRE.strip()}, {"key": "libTest", "value": LIB_TEST.strip()}]
    variables += [{"key": "schema_" + k, "value": json.dumps(v, ensure_ascii=False)} for k, v in SCHEMAS.items()]
    coll = {
        "info": {"_postman_id": "b8345ace-d6e5-5a3a-8d6a-2a95a1dae9a1", "name": "HW06 EShop API — 23120017",
                 "description": "HW06 API Testing (Trần Thanh An, 23120017). 3 API: A-FR02 Login, B-FR09 Coupon, C-FR16 Import. "
                                "Sinh bởi scripts/build_collection.py từ testcases/*.md. Mọi request có header X-Student-Id (pre-request cấp collection).",
                 "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
        "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": COLL_PRE.strip().splitlines()}}],
        "variable": variables,
        "item": items,
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "HW06_EShop_API.postman_collection.json").write_text(json.dumps(coll, ensure_ascii=False, indent=2), encoding="utf-8")
    env = {"id": "949bc0b0-6710-5e96-abe3-5ea58a681ba2", "name": "HW06 local (23120017)", "_postman_variable_scope": "environment",
           "values": [{"key": "baseUrl", "value": "http://localhost:3000", "type": "default", "enabled": True},
                      {"key": "studentId", "value": "23120017", "type": "default", "enabled": True}]}
    (OUT / "local.postman_environment.json").write_text(json.dumps(env, ensure_ascii=False, indent=2), encoding="utf-8")
    cenv = dict(env, id="6f1d0c56-2b8e-5c1a-9a51-6d2f3c7e8a10", name="HW06 ci (23120017)")
    (OUT / "ci.postman_environment.json").write_text(json.dumps(cenv, ensure_ascii=False, indent=2), encoding="utf-8")
    mock_coll = {
        "info": {"_postman_id": "b8e87374-9db1-5a66-b529-8e81704d69a2", "name": "HW06 Mock Monitor — 23120017",
                 "description": "Bản tách riêng folder Mock của HW06 EShop API để chạy Postman Monitor (monitor chạy trên cloud, luôn chạy cả collection, "
                                "không gọi được localhost). Sinh bởi scripts/build_collection.py.",
                 "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
        "event": [{"listen": "prerequest", "script": {"type": "text/javascript", "exec": COLL_PRE.strip().splitlines()}}],
        "variable": [{"key": "studentId", "value": "23120017"}],
        "item": mock_items(),
    }
    (OUT / "HW06_Mock_Monitor.postman_collection.json").write_text(json.dumps(mock_coll, ensure_ascii=False, indent=2), encoding="utf-8")
    menv = {"id": "834e0f82-312a-5366-b21e-3ed3723eefc2", "name": "HW06 mock (23120017)", "_postman_variable_scope": "environment",
            "values": [{"key": "mockUrl", "value": "https://DIEN-URL-MOCK.mock.pstmn.io", "type": "default", "enabled": True},
                       {"key": "mockToken", "value": "mock-token", "type": "default", "enabled": True},
                       {"key": "studentId", "value": "23120017", "type": "default", "enabled": True}]}
    (OUT / "mock.postman_environment.json").write_text(json.dumps(menv, ensure_ascii=False, indent=2), encoding="utf-8")
    def count(it):
        return sum(count(x["item"]) if "item" in x else 1 for x in it)
    for f in items:
        print(f["name"], count(f["item"]), "request")
    print("Tổng", count(items))


if __name__ == "__main__":
    main()
