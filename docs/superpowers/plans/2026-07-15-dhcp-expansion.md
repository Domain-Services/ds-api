# DHCP Resource Expansion — Implementation Plan

> Full field/route/cmdlet detail: `docs/superpowers/specs/2026-07-15-dhcp-expansion-design.md`.
> Each task ends with a syntax/verification check + an atomic commit.

**Goal:** Add 14 routes to the `dhcp` resource — scope update, reservation CRUD,
option set/remove (scope+server), exclusion add/remove, and 4 read/GET endpoints —
mirroring the existing dhcp conventions (camelCase `verbDhcpNoun` routes, PascalCase
fields, `execute_script(resource="dhcp", psrp_server="dhcp", …)`, typed `param()`
`.ps1`, no auth, no `response_model` on writes).

**Env caveat:** full `pytest` + live execution need `t` + `.env` + a reachable DHCP
server (absent here). In-session verification: `py_compile`, `pwsh` AST parse, pydantic
validators, stubbed-cmdlet behavioral harness, and JSON-parse unit checks for reads.

---

## Task 0: Branch
`feat/dhcp-expansion` off current HEAD (has a working dhcp resource; `main` still has
the broken `psrp_server=,`). No `main.py` change.

## Task 1: Constants
Add to `dhcp/constants.py`: `DHCP_RESERVATION_OBJECT`, `DHCP_OPTION_OBJECT`,
`DHCP_EXCLUSION_OBJECT` (keep existing `RESOURCE_NAME = "DHCP_SCOPE_OBJECT"`). Verify + commit.

## Task 2: Specs (`schemas/specs.py`)
Add enums (`str, Enum`): `ScopeState` (`Active`/`InActive`), `ReservationType`
(`Dhcp`/`Bootp`/`Both`). Add `MacAddress = Annotated[str, StringConstraints(pattern=r"^([0-9A-Fa-f]{2}[-:]?){5}[0-9A-Fa-f]{2}$")]`.
Specs (PascalCase fields, `IPvAnyAddress` for IPs):
- `UpdateDhcpScopeSpecs(ScopeId: IPvAnyAddress, DhcpServer, Name?, Description?, LeaseDurationDays: Optional[int], State: Optional[ScopeState])` + validator ≥1 mutable field.
- `CreateDhcpReservationSpecs(ScopeId, IPAddress, ClientId: MacAddress, DhcpServer, Name?, Description?, Type: ReservationType = Both)`.
- `UpdateDhcpReservationSpecs(IPAddress, DhcpServer, ClientId: Optional[MacAddress], Name?, Description?, Type?)` + validator ≥1 mutable.
- `DeleteDhcpReservationSpecs(IPAddress, DhcpServer)`.
- Options — a shared base with the "named XOR generic" validator:
  `SetDhcpScopeOptionSpecs(ScopeId, DhcpServer, DnsServers: Optional[list[IPvAnyAddress]], Router: Optional[IPvAnyAddress], DnsDomain: Optional[str], WinsServers: Optional[list[IPvAnyAddress]], OptionId: Optional[int], Value: Optional[list[str]])` +
  `@model_validator` requiring **exactly one** of {any named field set, OptionId+Value set}.
  `SetDhcpServerOptionSpecs` = same minus `ScopeId`.
  `RemoveDhcpScopeOptionSpecs(ScopeId, OptionId: int, DhcpServer)`; `RemoveDhcpServerOptionSpecs(OptionId, DhcpServer)`.
- `AddDhcpExclusionRangeSpecs(ScopeId, StartRange, EndRange, DhcpServer)`; `RemoveDhcpExclusionRangeSpecs` = same.
Verify (`py_compile` + a validator smoke test) + commit.

## Task 3: Responses (`schemas/responses.py`) — NEW
`DhcpScopeResponse(ScopeId, Name, StartRange, EndRange, SubnetMask, State, LeaseDuration)`,
`DhcpReservationResponse(ScopeId, IPAddress, ClientId, Name?, Description?, Type)`,
`DhcpOptionResponse(OptionId: int, Name?, Value: list[str], ScopeId?)`,
`DhcpExclusionRangeResponse(ScopeId, StartRange, EndRange)`. All fields lenient
(`Optional`, `str`) — the shapes come from PowerShell JSON. Verify + commit.

## Task 4: Requests (`schemas/requests.py`)
One `*Request(OperationRequest)` per **write** spec (10). Reads use GET query params, no
request wrapper. Verify + commit.

## Task 5: Repository (`repository.py`)
Add 14 `@staticmethod`s to `DhcpRepository`, each `execute_script(resource="dhcp",
psrp_server="dhcp", script="X.ps1", **kwargs)`. Rules: wrap every `IPvAnyAddress` in
`str(...)`; lists (`DnsServers`, `Value`) → `",".join(str(x) for x in ...)` (PS splits
on `,`); enums → `.value`; `None` optionals → `""`; `LeaseDurationDays` → `str(...)`.
Read methods take `DhcpServer`/`ScopeId` args and return the raw `OperationResponse`.
Verify + commit.

## Task 6: Service (`service.py`)
`DhcpReservationService`, `DhcpOptionService`, `DhcpExclusionService` (log + delegate),
and add `updateDhcpScope` to `DhcpScopeService`. **Read services parse JSON:**
`result = DhcpRepository.getX(...); data = json.loads(result.stdout or "[]"); return data if isinstance(data, list) else [data]`
(normalises the single-object / empty PowerShell cases). Verify + commit.

## Task 7: Router (`router.py`)
Add 10 write routes (dhcp handler shape: `spec = reqBody.spec`, `logger=PlatformLogger(...)`,
`try: return Service.x(...) except Exception as e: logger.error(...); raise HTTPException(502, str(e))`)
and 4 GET reads (`response_model=list[XResponse]`, typed query params `DhcpServer: str`,
`ScopeId: IPvAnyAddress`). Verify + commit.

## Task 8: PowerShell (12 scripts)
Style: `[CmdletBinding(SupportsShouldProcess=$true)] param([type]$X='{{ X }}')`, DhcpServer
module guard, `-ComputerName $DhcpServer`, `try {…} catch { Write-Output $_.Exception.Message; throw }`.
- `Set-DhcpScope.ps1` — build a splat hashtable from non-empty params; `New-TimeSpan -Days` for lease; existence guard → throw if scope missing.
- `Add/Set/Remove-DhcpReservation.ps1` — Add guards duplicate (Get by IP/ClientId); Set/Remove key on `-IPAddress`; Remove treats already-absent as success.
- `Set-DhcpOptionValue.ps1` — `-ScopeId` included only when non-empty; if `$OptionId` set → `-OptionId -Value ($Value -split ',')`; else named (`-DnsServer ($DnsServers -split ',') -Force`, `-Router`, `-DnsDomain`, `-WinsServer`).
- `Remove-DhcpOptionValue.ps1` — `-OptionId`; `-ScopeId` only when non-empty; already-absent = success.
- `Add/Remove-DhcpExclusionRange.ps1` — Add guards identical range; Remove already-absent = success.
- `Get-DhcpScopes/Reservations/OptionValues/ExclusionRanges.ps1` — `... | Select-Object <fields> | ConvertTo-Json -Depth 4`.
Verify: `pwsh` parse raw + rendered (sample values incl. empty ScopeId for server-level). Commit.

## Task 9: Tests (`tests/v1/dhcp/`) — NEW
Mirror `tests/v1/dns/`. `constants.py` (TEST_SCOPE_ID/IP/MAC/DHCP_SERVER/... strings),
`fixtures/specs.py` (valid=real ctor, invalid=`model_construct` omitting a required field;
+ negatives: bad MAC, bad enum, option-neither/both, bad IP), `fixtures/requests.py`
(`*Request.model_construct(metadata=valid_metadata, spec=...)`), `conftest.py` (star-imports),
`test_dhcp_crud.py` (POST 200/422, `client.request(method="DELETE")` 200/422, GET reads,
`headers`, `jsonable_encoder`). Verify (`py_compile` + fixture-body check) + commit.

## Task 10: Verification + review
- `py_compile` whole tree; `pwsh` parse all new scripts (raw+rendered); pydantic validator
  suite; stubbed-cmdlet behavioral harness; JSON-parse unit test for the read services.
- AST wiring check (repository kwargs ↔ `{{ }}` placeholders ↔ script files).
- Multi-lens adversarial review + edge-case discovery workflow → apply confirmed findings.

## Self-review checklist
Route↔script↔kwarg↔field names consistent; option named-XOR-generic enforced; reservation
update/delete key on IPAddress (never bare ScopeId); server-vs-scope option routes distinct;
`-Force` on `-DnsServer`; reads normalise single/empty JSON; MAC/enum/IP validated at boundary;
`psrp_server="dhcp"` on every call; no `response_model` on writes; no auth added.
