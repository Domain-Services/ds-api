# Design: relax computer/gMSA name length + bulk DNS record creation from CSV

- **Date:** 2026-07-28
- **Status:** Approved (design), pending implementation
- **Author:** guy bernshtein (with Claude)

Two independent features requested together.

## Feature A — remove the 15-char cap on computer & gMSA names

### Problem
`computers` and `gmsa` cap object names at 15 chars (`COMPUTER_OBJ_MAX_CHARACTERS` /
`GMSA_OBJ_MAX_CHARACTERS = 15`), the Windows **NetBIOS** limit. The user wants to
create computer/gMSA objects with longer names; the decision (confirmed) is to
**remove the cap entirely** and let AD enforce its own limits at runtime.

### Change
Drop the `StringConstraints(max_length=…)` from both resources and remove the now-unused
constants:

| File | Change |
| --- | --- |
| `computers/constants.py` | remove `COMPUTER_OBJ_MAX_CHARACTERS` |
| `computers/schemas/specs.py` | `computerName` in Create/Remove/Move → plain `str` (drop import) |
| `computers/schemas/responses.py` | `hostname` → `Annotated[str, Query(...)]` (keep the Query description) |
| `gmsa/constants.py` | remove `GMSA_OBJ_MAX_CHARACTERS` |
| `gmsa/schemas/specs.py` | `accountName` in Create/Delete/Update → plain `str` (drop import) |
| `gmsa/schemas/responses.py` | `hostname` → `Annotated[str, Query(...)]` |

Trade-off (accepted): a name > 15 chars is truncated for NetBIOS by Windows, and a
name pushing `NAME$` past the 20-char `sAMAccountName` ceiling may error at AD — these
now surface as a runtime 502 instead of a boundary 422.

The `generate-name` routers keep their `except ValidationError → 422` (harmless; still
catches metadata `Literal` errors).

### Tests
The existing "invalid because too long" fixtures/tests are updated — an over-long name
is no longer invalid:
- Computer/gMSA CRUD: repoint the `invalid_*` fixtures to a **genuine** validation error
  (omit a required field, e.g. `OU`/`OUPath`) so `test_invalid_*` still asserts 422.
- `test_too_long_computer_name_generator_request` → flips to **assert 200** (a long
  generated name is now accepted) and is renamed accordingly.
- **New offline-runnable** pydantic unit tests confirm a long `computerName`/`accountName`
  is accepted by the specs (`CreateComputerObjectSpecs(computerName="a"*40, OU=…)` etc.).

## Feature B — bulk DNS record creation from an uploaded CSV

### Endpoint
`POST /api/v1/dns/record/bulk` — **multipart file upload** (`UploadFile`;
`python-multipart 0.0.28` is present). Behind `verify_token` like the rest of the dns router.

### CSV format
Columns: `type,name,zone,data,createPTR,preference,ttl`. `data` is the type-specific
value; irrelevant columns for a row's type are ignored (empty).

| `type` | `data` | extra required | notes |
| --- | --- | --- | --- |
| `A` | IPv4 address | — | optional `createPTR` |
| `CNAME` | target FQDN | — | |
| `PTR` | target FQDN (`PtrDomainName`) | — | `name`=reverse host, `zone`=reverse zone |
| `TXT` | descriptive text | — | |
| `MX` | mail-exchange FQDN | `preference` (int) | |

`ttl` (seconds) optional for all → `-TimeToLive` when present.

### Flow — validate-all-then-create
1. Read the CSV (`utf-8-sig`, `csv.DictReader`).
2. For each 1-indexed row: strip, drop empty cells, upper-case `type`, validate against a
   **discriminated-union** pydantic model (`Field(discriminator="type")`) of per-type row
   models (A's `data` must be a real `IPv4Address`; MX requires `preference`; …).
3. If **any** row is invalid → **422** with `{row, error}` for every bad row; nothing created.
4. All valid → serialize the validated rows (`model_dump(mode="json")` + row number),
   `json.dumps` → **base64**, pass as one Jinja var to `Create-DNSRecordsBulk.ps1`.
5. The script decodes base64 → `ConvertFrom-Json` → loops → `switch ($r.type)` →
   `Add-DnsServerResourceRecord{A,CName,Ptr,Txt,MX}` (per-row `try/catch`) → `ConvertTo-Json`
   of per-row results.
6. The service parses the result → returns `BulkDnsResponse{ total, created, failed,
   results:[{row,name,type,status,reason?}] }` (HTTP 200; runtime per-row failures reported
   in the body).

### Transport safety
Records are **base64-encoded** in Python and decoded in PowerShell — NOT templated into a
quoted PS literal. `escape_kwargs` doubles single quotes, which would corrupt a value
containing `'` (e.g. a TXT record `it's here`); base64's alphabet (`A-Za-z0-9+/=`) has no
quotes, so injection and quote-corruption are structurally impossible. (Same lesson as the
DHCP option-transport bug.)

### Files
- `dns/schemas/specs.py` — per-type bulk row models + `BulkDnsRow` union.
- `dns/schemas/responses.py` — `BulkDnsRowResult`, `BulkDnsResponse`.
- `dns/repository.py` — `CreateDNSRecordsBulk(records_b64, logger)`.
- `dns/service.py` — `CreateDNSRecordsBulk(file_bytes, logger)`: parse+validate+encode+call+summarize.
- `dns/router.py` — the `POST /record/bulk` upload route.
- `powershell_scripts/dns/Create-DNSRecordsBulk.ps1` — new.
- `tests/v1/dns/` — bulk tests (valid CSV → 200 summary; invalid row → 422; per-type).

## Verification & limits
Runnable here: `py_compile`; `pwsh` parse (raw + a base64-rendered sample); pydantic
validation of the bulk-row union + the relaxed computer/gMSA specs; the base64 round-trip;
a stubbed-cmdlet behavioral run of `Create-DNSRecordsBulk.ps1`. Not runnable here (needs
`t` + `.env` + a live DNS server): full `pytest` and live record creation — reported as such.

## Review outcome (2026-07-28)

A 5-lens adversarial review (cap-removal, bulk-validation, bulk-powershell,
router-transport-injection, tests-wiring; each finding refuted by 3 skeptics) plus
deterministic checks (compile, pydantic union accept/reject, full CSV→validate flow,
base64 round-trip, a stubbed-cmdlet bulk run with per-row error isolation) produced
**1 confirmed defect**, fixed + regression-tested:

- **Non-UTF-8 bulk upload returned 502 instead of 422.** `file_bytes.decode("utf-8-sig")`
  ran before any validation, so a binary/non-UTF-8 file raised `UnicodeDecodeError` →
  the generic `except → 502`. A malformed upload is a client error → now caught and raised
  as `BulkDnsValidationError` → 422.

Cap-removal, bulk validation, the bulk PowerShell script, and the base64 transport were
found clean (base64's quote-free alphabet makes value corruption/injection structurally
impossible; every record type maps to the correct `Add-DnsServerResourceRecord*` params).

## Exhaustive loop-until-dry audit (2026-07-29)

A loop-until-dry adversarial audit (6 lenses × rounds, 3-skeptic verify) plus deterministic
edge-case harnesses (computer/gMSA PS scripts have no length logic; CSV parsing across BOM /
CRLF / quoted commas / embedded newlines / extra-missing-duplicate headers / ragged rows /
blank lines; the bulk PS script's createPTR variants + ttl-overflow isolation) surfaced
**4 more defects**, all fixed + tested:

1. **TXT records used a non-existent cmdlet** (`Add-DnsServerResourceRecordTxt` — the DnsServer
   module has no such cmdlet; TXT uses the generic `Add-DnsServerResourceRecord -Txt`). Every
   TXT row failed at runtime. **The stub-based behavioral harness had MASKED this** by defining
   a stub for the nonexistent cmdlet; the knowledge-based audit (verified vs MS Learn) caught it.
   **Fixed** + a corrected end-to-end run confirms TXT now creates.
2. **Oversized CSV cell** (> the csv module's 131072-char field limit) raised `csv.Error` →
   uncaught → **502**; now caught → **422** (client error), like the non-UTF-8 case.
3. **Comma-only row** (`,,,` — a common trailing line from spreadsheet exports) collapsed to an
   empty dict and aborted the whole valid batch with 422; now skipped like a blank line.
4. **`ttl` unbounded** → a huge value became a per-row PS Int32 overflow; now bounded to the
   RFC 2181 max (`2^31-1`) → a clean boundary 422.

The cap removal, discriminated-union validation, base64 transport, and per-row error isolation
were confirmed clean. The audit converged (only these defects surfaced across rounds).

## Out of scope
- Bulk **delete**/update (only create); zone creation; DNSSEC; IPv6 (AAAA).
- OU resource (already exists — unchanged).
- Changing the platform/AWX layer.
