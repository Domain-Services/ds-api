# Implementation Plan — computer/gMSA name length + bulk DNS CSV

> Detail: `docs/superpowers/specs/2026-07-28-computer-gmsa-length-and-dns-bulk-design.md`.
> Each task ends with a verification check + atomic commit. Env: `t`/`.env`/live servers
> absent here, so full pytest can't run; in-session checks use `py_compile`, `pwsh` parse,
> pydantic validation, base64 round-trip, and a stubbed-cmdlet behavioral run.

## Feature A — remove computer/gMSA 15-char cap

- **A1** `computers/constants.py`: delete `COMPUTER_OBJ_MAX_CHARACTERS`.
  `computers/schemas/specs.py`: `computerName` (Create/Remove/Move) → `str`, drop the import.
  `computers/schemas/responses.py`: `hostname` → `Annotated[str, Query(...)]`, drop the import.
- **A2** gmsa equivalents: `constants.py` delete `GMSA_OBJ_MAX_CHARACTERS`;
  `specs.py` `accountName` (Create/Delete/Update) → `str`; `responses.py` `hostname` → keep Query only.
- **A3** Tests: repoint `invalid_create/remove_computer_specs` + `invalid_create/remove_gmsa_user_specs`
  to omit a required field (genuine 422). Flip `test_too_long_computer_name_generator_request`
  → assert 200, rename to `test_long_...`. Add `tests/v1/computers/test_computers_schemas.py` +
  `tests/v1/gmsa/test_gmsa_schemas.py`: long name accepted (offline pydantic).
- Verify: `py_compile` + pydantic (long name constructs; missing-field 422). Commit.

## Feature B — bulk DNS CSV route

- **B1** `dns/schemas/specs.py`: enums/models
  `BulkDnsARow(type=Literal["A"], name, zone, data:IPv4Address, createPTR:bool=False, ttl:Optional[int]=None)`,
  `BulkDnsCNAMERow(type="CNAME", ..., data:str)`, `BulkDnsPTRRow(type="PTR", data:str)`,
  `BulkDnsTXTRow(type="TXT", data:str)`, `BulkDnsMXRow(type="MX", data:str, preference:int)`,
  `BulkDnsRow = Annotated[Union[...], Field(discriminator="type")]`. Verify + commit.
- **B2** `dns/schemas/responses.py`: `BulkDnsRowResult(row:int, name, type, status, reason:Optional[str])`,
  `BulkDnsResponse(total:int, created:int, failed:int, results:list[BulkDnsRowResult])`.
- **B3** `dns/repository.py`: `CreateDNSRecordsBulk(records_b64, logger)` →
  `execute_script(resource="dns", script="Create-DNSRecordsBulk.ps1", recordsB64=records_b64)`.
- **B4** `dns/service.py`: `CreateDNSRecordsBulk(file_bytes, logger)` —
  `csv.DictReader` → per-row preprocess (strip/drop-empty/upper type) → validate vs `BulkDnsRow`
  (collect `{row, error}`); if any invalid → raise a 422-carrying error; else build records
  (`model_dump(mode="json")` + row), `base64(json.dumps(...))`, call repo, `json.loads(result.stdout)`,
  build `BulkDnsResponse`.
- **B5** `dns/router.py`: `@router.post("/record/bulk", response_model=BulkDnsResponse)`
  `async def create_dns_records_bulk(file: UploadFile, req: Request)`: read bytes, call service,
  `except ValueError-with-rows → HTTPException(422, detail=rows)`, `except Exception → 502`.
- **B6** `powershell_scripts/dns/Create-DNSRecordsBulk.ps1`:
  `$records = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('{{ recordsB64 }}')) | ConvertFrom-Json`;
  `foreach` row `try { switch($r.type){ A/CNAME/PTR/TXT/MX -> Add-DnsServerResourceRecord* -ErrorAction Stop (add -TimeToLive when ttl) } ; result created } catch { result error }`;
  `@($results) | ConvertTo-Json -Depth 4`.
- **B7** Tests `tests/v1/dns/`: bulk fixtures + `test_dns_bulk.py`
  (valid CSV → 200 summary; a row with a bad IP / missing MX preference / unknown type → 422;
  base64 round-trip unit test). Verify + commit.

## Task Z — verify + review
`py_compile` whole tree; `pwsh` parse (raw + base64-rendered) `Create-DNSRecordsBulk.ps1`;
pydantic sweep (bulk union accept/reject, relaxed specs); base64 round-trip; stubbed-cmdlet
behavioral run of the bulk script (A/CNAME/PTR/TXT/MX + a runtime failure). Then a multi-lens
adversarial review workflow → apply confirmed findings.

## Self-review
No length cap remains on computer/gMSA names; invalid tests assert genuine 422s; bulk union
validates per type (A=IPv4, MX=preference); base64 transport (no quote-corruption); validate-all
gate (422 before any create); per-row runtime results; PS parses + loops correctly.
