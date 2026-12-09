# CI/CD Report — HW06 (23120017)

Pipeline GitHub Actions chạy Postman collection bằng Newman trên mỗi lần push vào repo `Gaaus56/software-testing-2026-HW06`.

| | |
|---|---|
| Workflow | [`.github/workflows/api-tests.yml`](../.github/workflows/api-tests.yml), tên **API tests (Newman regression)** |
| Kích hoạt | `push` (mọi nhánh), `workflow_dispatch` (chạy tay trên tab Actions) |
| SUT | [EShop](https://github.com/ttbhanh/eshop-sut) commit `85af3ba`, backend `http://localhost:3000` trên runner |
| Collection | `postman/HW06_EShop_API.postman_collection.json`, folder **Regression** |
| Environment | `postman/ci.postman_environment.json` (`baseUrl = http://localhost:3000`, `studentId = 23120017`) |
| Runner | `ubuntu-latest`, Node.js 22, Newman 6 + `newman-reporter-htmlextra` (cài từ `package-lock.json`) |
| Trang Actions | https://github.com/Gaaus56/software-testing-2026-HW06/actions/workflows/api-tests.yml |

## 1. Các bước của pipeline

```mermaid
flowchart LR
  A[push] --> B[Checkout repo]
  B --> C[Setup Node.js 22<br/>cache npm]
  C --> D[Clone eshop-sut<br/>checkout 85af3ba]
  D --> E[npm ci<br/>sut/backend]
  E --> F[Chạy node server.js<br/>chạy nền, log ra sut.log]
  F --> G{Chờ cổng 3000<br/>tối đa 30 s}
  G -- không lên --> X[In sut.log, job Fail]
  G -- sẵn sàng --> H[npm ci<br/>Newman + htmlextra]
  H --> I[newman run --folder Regression<br/>cli, htmlextra, junit]
  I --> J[Upload artifact<br/>newman/ + sut.log<br/>luôn chạy, kể cả khi Fail]
```

| # | Bước | Ghi chú |
|---|---|---|
| 1 | Checkout repo | `actions/checkout@v7` |
| 2 | Setup Node.js | `actions/setup-node@v7`, Node 22, cache npm theo `package-lock.json` |
| 3 | Clone SUT | `git clone https://github.com/ttbhanh/eshop-sut sut`, `git -C sut checkout 85af3ba` (đúng commit đề cho) |
| 4 | Install SUT backend | `npm ci` trong `sut/backend` |
| 5 | Start SUT backend | `nohup node server.js &`. `database.js` xóa và tạo lại toàn bộ bảng + dữ liệu mẫu mỗi lần khởi động, nên mỗi run bắt đầu từ DB sạch |
| 6 | Wait for port 3000 | Vòng `curl http://localhost:3000/api/products` mỗi giây, tối đa 30 lần; quá hạn thì in `sut.log` và dừng. Thực tế SUT lên sau 2 s |
| 7 | Install Newman | `npm ci` ở gốc repo |
| 8 | Run Newman | `--folder "Regression"`, reporter `cli` (log), `htmlextra` (`newman/regression.html`), `junit` (`newman/regression.xml`). Newman trả mã thoát ≠ 0 khi có assertion Fail, nên job đỏ |
| 9 | Upload Newman report | `actions/upload-artifact@v7`, `if: always()`, artifact `newman-regression-report` |

File YAML đầy đủ:

```yaml
name: API tests (Newman regression)

on:
  push:
  workflow_dispatch:

jobs:
  regression:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - name: Checkout repo
        uses: actions/checkout@v7

      - name: Setup Node.js
        uses: actions/setup-node@v7
        with:
          node-version: 22
          cache: npm

      - name: Clone SUT (eshop-sut @ 85af3ba)
        run: |
          git clone https://github.com/ttbhanh/eshop-sut sut
          git -C sut checkout 85af3ba

      - name: Install SUT backend
        working-directory: sut/backend
        run: npm ci

      - name: Start SUT backend (background)
        working-directory: sut/backend
        run: nohup node server.js > "$GITHUB_WORKSPACE/sut.log" 2>&1 &

      - name: Wait for port 3000
        run: |
          for i in $(seq 1 30); do
            if curl -s -o /dev/null http://localhost:3000/api/products; then echo "SUT ready after ${i}s"; exit 0; fi
            sleep 1
          done
          echo "SUT did not start"; cat sut.log; exit 1

      - name: Install Newman
        run: npm ci

      - name: Run Newman (folder Regression)
        run: >
          npx newman run postman/HW06_EShop_API.postman_collection.json
          --folder "Regression"
          -e postman/ci.postman_environment.json
          -r cli,htmlextra,junit
          --reporter-htmlextra-export newman/regression.html
          --reporter-junit-export newman/regression.xml

      - name: Upload Newman report
        if: always()
        uses: actions/upload-artifact@v7
        with:
          name: newman-regression-report
          path: |
            newman/
            sut.log
```

## 2. Vì sao chỉ chạy folder Regression

Toàn bộ suite (157 TC của 3 API) **luôn có TC Fail** vì bug thật của SUT: 64 TC Fail ở lần chạy chính thức, ánh xạ đủ vào 17 bug trong [Bug_Report.md](Bug_Report.md). Chạy cả suite thì mọi run đều đỏ, pipeline không còn phân biệt được "SUT vừa hỏng thêm" với "bug đã biết". Vì vậy CI chạy **tập con Regression**: các TC đang Pass, dùng để phát hiện hồi quy.

| | |
|---|---|
| Nguồn | TC Pass ở lần chạy chính thức `reports/newman_A-FR02.json`, `newman_B-FR09.json`, `newman_C-FR16.json.gz` (41 / 27 / 25 TC Pass) |
| Cách sinh | `scripts/build_collection.py`, hằng `REGRESSION` (danh sách mã TC) → hàm `regression_folder()` sao chép nguyên request + script từ folder gốc. Không viết tay request riêng cho CI |
| Thành phần | 10 TC mỗi API, đủ các nhóm Domain / State / Security / Schema / Extend |
| Loại trừ | TC chờ lâu (A-FR02-S-05r chờ 29 s, S-06 chờ 31 s), TC nặng (C-FR16-SEC-09r import 1.000 dòng) để run giữ dưới 1 phút |
| Độc lập | Mỗi TC tự dựng trạng thái trong pre-request (đăng ký tài khoản riêng, tạo mã, đếm DB), không phụ thuộc thứ tự hay run trước |

| API | TC trong Regression |
|---|---|
| A-FR02 Login | D-03, D-04r, D-14, D-24, S-01, S-04, SEC-05, SEC-09, SC-06, E-01 |
| B-FR09 Coupon | D-02, D-04, D-09, D-20, S-03, S-07, SEC-05, SEC-07, SC-02, SC-03 |
| C-FR16 Import | D-01, D-03, D-07, D-12, S-01, S-07, SEC-01, SEC-05, SC-01r, SC-04 |
| TC Fail minh họa (`REG_FAIL`) | A-FR02-D-01 (mục 3.3), chỉ có ở commit `bb3e59b`–`3af2aef`; từ `567d462` danh sách rỗng, pipeline xanh trở lại |

## 3. Các lần chạy

| # | Commit | Nội dung | Run | Kết quả |
|---|---|---|---|---|
| 1 | [`135afc3`](https://github.com/Gaaus56/software-testing-2026-HW06/commit/135afc3) `[CI][pipeline] Run Newman regression subset on every push` | Thêm workflow, `ci` environment, folder Regression (A-FR02, B-FR09) | [#48218910711](https://github.com/Gaaus56/software-testing-2026-HW06/actions/runs/48218910711) | ✅ 20 TC, 55/55 assertion, job 15 s |
| 2 | [`4477534`](https://github.com/Gaaus56/software-testing-2026-HW06/commit/4477534) `[CI][pass] Run the regression subset with all tests passing` | Thêm 10 TC C-FR16; nâng action lên `@v7` (bỏ cảnh báo Node 20) | [#48219062947](https://github.com/Gaaus56/software-testing-2026-HW06/actions/runs/48219062947) | ✅ 30 TC, 92/92 assertion, job 17 s |
| 3 | [`bb3e59b`](https://github.com/Gaaus56/software-testing-2026-HW06/commit/bb3e59b) `[CI][fail] Add a test case that fails on login response leaking user.password (A-FR02-D-01, #121)` | Thêm đúng 1 TC vào Regression | [#48219169371](https://github.com/Gaaus56/software-testing-2026-HW06/actions/runs/48219169371) | ❌ 31 TC, 96 assertion, **1 Fail** |
| 4 | [`3af2aef`](https://github.com/Gaaus56/software-testing-2026-HW06/commit/3af2aef) `[CI][report] Add CI/CD report with run links` | Thêm report này (TC minh họa vẫn trong Regression) | [#48219975735](https://github.com/Gaaus56/software-testing-2026-HW06/actions/runs/48219975735) | ❌ như run 3 |
| 5 | [`567d462`](https://github.com/Gaaus56/software-testing-2026-HW06/commit/567d462) `[CI][pass] Remove the demo failing case from Regression (BUG-01 tracked in #121)` | `REG_FAIL = []`, Regression về 30 TC; bug vẫn theo dõi ở #121 | [#48220202657](https://github.com/Gaaus56/software-testing-2026-HW06/actions/runs/48220202657) | ✅ 30 TC, 92/92 assertion |

Danh sách run trên tab Actions (2 xanh, 1 đỏ):

![CI runs](../evidence/ci/ci_runs.png)

### 3.1. Run PASS

Run [#48219062947](https://github.com/Gaaus56/software-testing-2026-HW06/actions/runs/48219062947): mọi bước xanh, bước Newman báo `test-scripts 30 / 0 failed`, `assertions 92 / 0 failed`.

![CI pass](../evidence/ci/ci_pass.png)

### 3.2. Run FAIL

Run [#48219169371](https://github.com/Gaaus56/software-testing-2026-HW06/actions/runs/48219169371): các bước 1–7 xanh, bước **Run Newman (folder Regression)** đỏ, bước upload vẫn chạy (`if: always()`).

![CI fail](../evidence/ci/ci_fail.png)

### 3.3. TC gây Fail

| | |
|---|---|
| TC | `A-FR02-D-01` Đúng email + mật khẩu (user), `POST /api/login` với `test@eshop.com` / `Test1234!` |
| Kỳ vọng (đặc tả) | 200, có `token`, `user` **không** chứa `password` (SEC-01) |
| Thực tế | 200, có token, nhưng `user.password` = mật khẩu gốc |
| Assertion Fail | `user không có password (SEC-01)`: `expected { id: 2, name: 'Test User', …(8) } to not have property 'password'`. 3 assertion còn lại của TC Pass |
| Bug | BUG-01, issue [#121](https://github.com/angquoc/software-testing-2026-HW02-group/issues/121) |

Run này cho thấy pipeline bắt được lỗi thật: Newman thoát với mã ≠ 0, job đỏ, log chỉ đúng tên TC và assertion.

## 4. Xem và tải report

- **Log:** tab **Actions** → chọn run → job **regression** → mở bước **Run Newman (folder Regression)**. Bảng tổng kết Newman và danh sách Fail nằm cuối bước.
- **Artifact:** trong trang run, kéo xuống mục **Artifacts** → **newman-regression-report** (file zip). Bên trong:
  - `newman/regression.html`: report htmlextra, mở bằng trình duyệt;
  - `newman/regression.xml`: JUnit XML;
  - `sut.log`: log backend SUT.
- **Bằng dòng lệnh:** `gh run download <run-id> -n newman-regression-report`.
- Artifact được GitHub giữ 90 ngày (mặc định).

## 5. Chạy lại trên máy

```bash
# Terminal 1: SUT
git clone https://github.com/ttbhanh/eshop-sut && cd eshop-sut && git checkout 85af3ba
cd backend && npm ci && node server.js

# Terminal 2: repo này
npm ci
npx newman run postman/HW06_EShop_API.postman_collection.json --folder "Regression" -e postman/ci.postman_environment.json
```
