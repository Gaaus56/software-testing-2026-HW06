# OpenAPI Audit — `spec/openapi.yaml`

| | |
|---|---|
| File | [`spec/openapi.yaml`](../spec/openapi.yaml), OpenAPI 3.0.3 |
| Scope | `POST /api/register` (setup), `/api/login` (FR-02), `/api/apply-coupon` + `/api/coupon-usage` (FR-09), `/api/admin/import-products` (FR-16) |
| AI version | commit `[spec][gen]`: AI converted `api_specification.md` §1.1, §1.2, §5.1, §6.3 |
| Audited version | commit `[spec][audit]`: student checked it against the SRS and [`testcases/Spec_Digest.md`](../testcases/Spec_Digest.md) |
| Validation | `python -m openapi_spec_validator spec/openapi.yaml` → `OK` (both versions) |

## 1. Method

1. AI converted only what the API spec states. The spec gives one success example per endpoint and no error codes.
2. Each operation, request field and response was compared with Spec_Digest sections A.1–A.4, B.1–B.4 and C.1–C.4, which list the parameters, constraints, responses and schemas the tests use.
3. Every fix is tagged with `x-source`:
   - `spec`: `api_specification.md`;
   - `srs`: SRS functional requirement or SEC rule;
   - `code`: behaviour observed in `server.js`;
   - `convention`: oracle rules O1–O6, where the spec does not define a code.
4. `x-known-issues` records where the SUT breaks this contract. The contract describes the expected behaviour, not the buggy one.

## 2. Findings

| # | Type | AI version | Audited version | Source |
|---|---|---|---|---|
| 1 | Missing status | `login`: only 200 | Added 401 (wrong credentials, same message for unknown email), 403 (locked), 400 (malformed JSON) | SRS FR-02, code |
| 2 | Missing status | `apply-coupon`: only 200 | Added 400 (empty code, C2, C3, C5), 401 (C4), 404 (C1) | SRS FR-09, O1/O3, code |
| 3 | Missing status | `import-products`: only 200 | Added 400 (empty / non-array `products`), 401 (no token), 403 (invalid token or non-admin) | Spec §6, SEC-02, SEC-03 |
| 4 | Missing schema | `import-products` 200 had no body | `ImportReport`: `message`, `inserted ≥ 0`, `errors[]` with the row-number format | SRS FR-16, code |
| 5 | Missing schema | No error schema | `Error {error: string, minLength 1}`, used by every 4xx with a JSON body | Code |
| 6 | Missing field | `LoginResponse.user` was `type: object` | `PublicUser`: `id`, `name`, `email`, `role` enum `user`/`admin`, optional `phone`/`shipping_address`; `additionalProperties: false` so `password`, `reset_token`, `login_attempts`, `locked_until` are forbidden | Spec §1.2, SEC-01 |
| 7 | Missing field | `ApplyCouponResponse`: only 2 fields | Added `success`, `coupon_id`, `message` | Code |
| 8 | Missing constraint | No `required` anywhere | Required: `email`, `password`; `code`, `total_amount`; `products`; `name`, `price`; `coupon_id` | SRS FR-02/09/16 |
| 9 | Wrong type | `total_amount`, `discount_amount`, `final_amount`, `price` were `integer` | `number`: a percent discount can produce a decimal, and decimal prices are a valid class | SRS FR-09 formula |
| 10 | Missing constraint | Negative numbers and empty strings were valid | `price > 0` (`exclusiveMinimum`); `name` 1–255 chars; `products` `minItems: 1`; `discount_amount ≥ 0`; `final_amount ≥ 0`; `email` `format: email` | SRS FR-16, FR-15, FR-09, FR-02 |
| 11 | Missing security | `apply-coupon` had no security | `bearerAuth` | SRS FR-09 C4, SEC-02 |
| 12 | Missing endpoint | `POST /api/coupon-usage` absent | Added with `bearerAuth`, body `{coupon_id}`, 200/400/401/403 | Code + SRS FR-09 C5 (not in the API spec) |
| 13 | AI assumption beyond spec | AI chose `integer` for money (spec does not say); kept `user_id` in the body without comment | Types fixed by #9. `user_id` kept to match spec §5.1, with a note that the user should come from the JWT (IDOR, #99) | Spec §5.1, #99 |
| 14 | Traceability | No link to defects | `x-known-issues` per operation: login #90, #91, #121; coupon #96–#101; coupon-usage Spec_Digest B8; import #102, #103, #107 | Bug_Report.md |

## 3. Summary

| | Count |
|---|---|
| Endpoints: AI / audited | 4 / 5 |
| Response codes: AI / audited | 4 / 17 |
| Schemas: AI / audited | 8 / 13 |
| Findings | 14 (missing status 3, missing schema 2, missing field 2, missing constraint 2, wrong type 1, missing security 1, missing endpoint 1, AI assumption 1, traceability 1) |

The AI conversion was syntactically valid but described only the success path. Every finding is a gap rather than a wrong statement, except the money types (#9) and the silent acceptance of `user_id` (#13), which were assumptions the spec does not support.

Not added:
- The `X-Student-Id` header: it is a course convention for the test runs, not part of the SUT contract.
- Error codes for `register`: it is setup only, outside the three tested APIs.
