# Design: DHCP resource expansion — scope update, reservations, options, exclusions, reads

- **Date:** 2026-07-15
- **Status:** Approved (design), pending implementation
- **Author:** guy bernshtein (with Claude)

## 1. Problem

The `dhcp` resource under `src/v1/resources/dhcp/` currently exposes only
**create** and **delete scope** (`POST /createDhcpScope`, `DELETE
/deleteDhcpScope`). That is not enough to administer DHCP: there is no way to
update a scope, manage **reservations**, set **option values** (DNS/router/domain),
manage **exclusion ranges**, or **read** current state.

This adds those operations, backed by the Windows `DhcpServer` PowerShell module
over PSRP (the `psrp_server="dhcp"` target), mirroring the existing dhcp resource's
conventions exactly.

## 2. How the dhcp resource works (context — conventions to mirror)

The dhcp resource differs from `users`/`organizational_units`; **mirror dhcp, not
those**:

| Aspect | dhcp convention |
| --- | --- |
| Route path | camelCase `verb`+`Noun`: `POST /createDhcpScope`, `DELETE /deleteDhcpScope`. New: `/updateDhcpScope`, `/createDhcpReservation`, … |
| `response_model` | **none** on write routes; handlers have no return annotation. |
| Auth | dhcp router registered **without** `verify_token` (main.py:68). Preserved for the new routes (see §6). |
| Spec fields | **PascalCase** matching the cmdlet params: `ScopeName`, `ScopeId`, `StartRange`, `DhcpServer`, … |
| Pydantic types | `IPvAnyAddress` (from `pydantic.networks`) for IPs; `str`/`int` otherwise. |
| Repository | `execute_script(resource="dhcp", psrp_server="dhcp", script="X.ps1", **kwargs)`; every `IPvAnyAddress` kwarg wrapped in `str(...)`. |
| PowerShell | `[CmdletBinding(SupportsShouldProcess=$true)]` + typed `param([type]$X = '{{ X }}')`; `DhcpServer` module guard; `-ComputerName $DhcpServer`; `try { … } catch { Write-Output $_.Exception.Message; throw }`. |
| Classes | `DhcpScopeService` (scope), `DhcpRepository` (single, shared). New services: `DhcpReservationService`, `DhcpOptionService`, `DhcpExclusionService`; all methods added to the one `DhcpRepository`. |
| Constants | `RESOURCE_NAME` per concern (`DHCP_SCOPE_OBJECT`, + `DHCP_RESERVATION_OBJECT`, `DHCP_OPTION_OBJECT`, `DHCP_EXCLUSION_OBJECT`). |

`execute_script` renders the `.ps1` Jinja template (`{{ X }}` → single-quoted PS
literal, `'`→`''` escaped), runs it via pypsrp, and returns
`OperationResponse(stdout=<output string>, …)` — or raises on `hadErrors` → 502.

## 3. Design — 14 new routes under `/api/v1/dhcp`

All cmdlets **verified against MS Learn (winserver2025-ps)**.

### 3.1 Scope

| Route | Method | Spec | Script | Cmdlet |
| --- | --- | --- | --- | --- |
| `/updateDhcpScope` | POST | `ScopeId, DhcpServer, Name?, Description?, LeaseDurationDays?, State?` | `Set-DhcpScope.ps1` | `Set-DhcpServerv4Scope` |

- `State` is an enum `Active`/`InActive` (note MS's capital-A `InActive`) — this is
  how activate/deactivate is done (no dedicated cmdlet). `LeaseDurationDays: int`
  → `-LeaseDuration (New-TimeSpan -Days N)`. A model-validator requires ≥1 mutable
  field. Only provided fields are passed (splatting). **Range-modification is out of
  scope** (separate mandatory `-StartRange`/`-EndRange` param set that also orphans
  out-of-range leases — deserves its own design).

### 3.2 Reservations (`DHCP_RESERVATION_OBJECT`)

| Route | Method | Spec | Script | Cmdlet |
| --- | --- | --- | --- | --- |
| `/createDhcpReservation` | POST | `ScopeId, IPAddress, ClientId, DhcpServer, Name?, Description?, Type?` | `Add-DhcpReservation.ps1` | `Add-DhcpServerv4Reservation` |
| `/updateDhcpReservation` | POST | `IPAddress, DhcpServer, ClientId?, Name?, Description?, Type?` | `Set-DhcpReservation.ps1` | `Set-DhcpServerv4Reservation` |
| `/deleteDhcpReservation` | DELETE | `IPAddress, DhcpServer` | `Remove-DhcpReservation.ps1` | `Remove-DhcpServerv4Reservation` |

- `ClientId` is a MAC, validated `^([0-9A-Fa-f]{2}[-:]?){5}[0-9A-Fa-f]{2}$`.
  `Type` enum `Dhcp`/`Bootp`/`Both` (default `Both`). Update/delete key on
  **`IPAddress`** (not `ScopeId`). **Delete never accepts a bare `ScopeId`** — the
  `-ScopeId`-alone form of `Remove-DhcpServerv4Reservation` wipes *all* reservations
  in a scope, so it is not exposed. Add guards against a duplicate IP/ClientId.

### 3.3 Options — "both" modeling (`DHCP_OPTION_OBJECT`)

| Route | Method | Spec | Script | Cmdlet |
| --- | --- | --- | --- | --- |
| `/setDhcpScopeOption` | POST | `ScopeId, DhcpServer` + (named **or** generic) | `Set-DhcpOptionValue.ps1` | `Set-DhcpServerv4OptionValue` |
| `/setDhcpServerOption` | POST | `DhcpServer` + (named **or** generic) | `Set-DhcpOptionValue.ps1` | `Set-DhcpServerv4OptionValue` |
| `/removeDhcpScopeOption` | DELETE | `ScopeId, OptionId, DhcpServer` | `Remove-DhcpOptionValue.ps1` | `Remove-DhcpServerv4OptionValue` |
| `/removeDhcpServerOption` | DELETE | `OptionId, DhcpServer` | `Remove-DhcpOptionValue.ps1` | `Remove-DhcpServerv4OptionValue` |

- **Named** fields: `DnsServers: list[IP]`, `Router: IP`, `DnsDomain: str`,
  `WinsServers: list[IP]` → cmdlet `-DnsServer/-Router/-DnsDomain/-WinsServer`.
  **Generic**: `OptionId: int` + `Value: list[str]` → `-OptionId -Value`. A
  model-validator requires **exactly one mode** (named XOR generic; ≥1 named field).
  `-DnsServer` is set with **`-Force`** (skips reachability — required on a closed
  network). **Scope vs server are distinct routes** (per MS guidance) so a missing
  `ScopeId` can never silently become a server-wide write. Both set routes share
  `Set-DhcpOptionValue.ps1` (it includes `-ScopeId` only when non-empty); both
  remove routes share `Remove-DhcpOptionValue.ps1`.

### 3.4 Exclusion ranges (`DHCP_EXCLUSION_OBJECT`)

| Route | Method | Spec | Script | Cmdlet |
| --- | --- | --- | --- | --- |
| `/addDhcpExclusionRange` | POST | `ScopeId, StartRange, EndRange, DhcpServer` | `Add-DhcpExclusionRange.ps1` | `Add-DhcpServerv4ExclusionRange` |
| `/removeDhcpExclusionRange` | DELETE | `ScopeId, StartRange, EndRange, DhcpServer` | `Remove-DhcpExclusionRange.ps1` | `Remove-DhcpServerv4ExclusionRange` |

- Add guards against re-adding an identical range (not idempotent server-side).

### 3.5 Reads (GET; `schemas/responses.py`)

| Route | Query | Script | Cmdlet | Response |
| --- | --- | --- | --- | --- |
| `/getDhcpScopes` | `DhcpServer` | `Get-DhcpScopes.ps1` | `Get-DhcpServerv4Scope` | `list[DhcpScopeResponse]` |
| `/getDhcpReservations` | `DhcpServer, ScopeId` | `Get-DhcpReservations.ps1` | `Get-DhcpServerv4Reservation` | `list[DhcpReservationResponse]` |
| `/getDhcpScopeOptions` | `DhcpServer, ScopeId?` | `Get-DhcpOptionValues.ps1` | `Get-DhcpServerv4OptionValue` | `list[DhcpOptionResponse]` |
| `/getDhcpExclusionRanges` | `DhcpServer, ScopeId` | `Get-DhcpExclusionRanges.ps1` | `Get-DhcpServerv4ExclusionRange` | `list[DhcpExclusionRangeResponse]` |

- Reads use **GET with query params** (no `OperationRequest`/metadata envelope —
  GET has no body), typed (`DhcpServer: str`, `ScopeId: IPvAnyAddress`). The read
  `.ps1` does `... | Select-Object <fields> | ConvertTo-Json -Depth 4`. The service
  parses `result.stdout` with `json.loads` and **normalises to a list** (PowerShell
  emits a bare object for a single row, `null`/empty for none) before returning —
  FastAPI validates against the `response_model`.

## 4. Files

- **Modify** `dhcp/constants.py` (add 3 RESOURCE_NAMEs), `schemas/specs.py` (11 new
  specs + enums + `ClientId`/`MacAddress` validators), `schemas/requests.py` (write
  request wrappers), `repository.py` (14 methods on `DhcpRepository`), `service.py`
  (4 service classes), `router.py` (14 routes).
- **New** `dhcp/schemas/responses.py` (4 response models).
- **New** 12 `.ps1` in `powershell_scripts/dhcp/`.
- **New** `tests/v1/dhcp/` (`constants.py`, `fixtures/specs.py`, `fixtures/requests.py`,
  `conftest.py`, `test_dhcp_crud.py`) — mirrors `tests/v1/dns/`; the dhcp resource
  has **no tests today**.
- **No** `main.py` change (same `dhcp_router`).

## 4.1 Multi-agent review outcome (2026-07-15)

A 6-lens adversarial workflow (conventions-wiring, schemas-validation, powershell-
mutations, options-and-reads, tests, injection-boundary; each finding refuted by an
independent skeptic) produced **3 confirmed defects**, all fixed + regression-tested;
behavioral pwsh harnesses (10/10) and the wiring check (16/16 methods 1:1) passed clean:

1. **SECURITY — Unicode-quote-homoglyph RCE (shared `psrp/script_handler.py`).**
   `escape_kwargs` doubled only ASCII `'` (U+0027), but PowerShell also treats U+2018/
   2019/201A/201B as single-quote delimiters — so a free-string field (`Name`,
   `Description`, `DnsDomain`, `DhcpServer`, generic `Value`, …) could close a
   `'{{ x }}'` literal and inject PowerShell. On the **no-auth** DHCP router that is an
   unauthenticated RCE. **Empirically verified** (`"x’; <code>; #"` executes `<code>`
   before the fix, is contained after). **Fixed** by normalising the homoglyphs to ASCII
   `'` before doubling. Pre-existing shared infra used by *every* resource; this DHCP
   expansion (7 new unauthenticated free-string fields) widened the exposure. The fix is
   additive (no effect on inputs lacking those chars).
2. **`getDhcpScopeOptions` 500 on numeric option values.** `DhcpOptionResponse.Value`
   was `list[str]`, but numeric DHCP options (lease time, etc.) serialise as JSON
   numbers → `ResponseValidationError` → 500 on a successful read. **Fixed:** a
   `field_validator` coerces any scalar/number to `list[str]`, and the read script
   stringifies values.
3. **Generic option `Value` comma corruption.** A `Value` element containing a comma was
   silently split by the `,`-join → PS `-split ','` transport. **Fixed:** rejected at
   the boundary (422). (Named IP-list fields are immune — IPs never contain commas.)

## 4.2 Second edge-case pass (2026-07-15)

An independent second discovery pass (completeness critic) found a cluster the first
review missed — all fixed + regression-tested:

- **None-vs-empty-string conflation** (same class as the OU whitespace fix). The
  `update-scope` / `update-reservation` / option validators gated on `is None`, while the
  repository (`or ""`) and `.ps1` (`-ne ''`) gate on non-empty — so an empty string/list
  slipped the "provide something" gate: `updateDhcpScope` with `Name=""` → silent no-op
  **200**; a set-option with `DnsDomain=""` or `Value=[]` → degenerate write / **500**.
  Validators now treat `""` / `"   "` / `[]` as absent, and the repository collapses
  whitespace-only strings so a blank value can't ride alongside a valid field.
- **Delete probe masking.** `Remove-Dhcp{Reservation,ExclusionRange,OptionValue}` used a
  `-ErrorAction SilentlyContinue` existence probe, so a server-unreachable / access-denied
  error was swallowed as "not found" → a false **200**. They now **throw** on not-found
  (matching the existing `Delete-DhcpScope.ps1`), so a genuine failure surfaces as 502.

(The failed 4th reviewer — reads-robustness — was covered by the first review's
options-and-reads lens, which found the numeric-value 500.)

## 4.3 Exhaustive loop-until-dry audit (2026-07-15)

A large loop-until-dry adversarial audit (6 lenses × multiple rounds, 3-skeptic
majority verification per finding; ~70 agents) plus a re-run of two lenses that had
hit a transient API error, plus deterministic behavioral harnesses executing every
script branch against stubbed cmdlets — surfaced **5 more defects** (all fixed + tested):

- **IPv6 accepted at the boundary.** All address fields were `IPvAnyAddress` (accepts
  IPv6), but every script calls Dhcp**v4** cmdlets → an IPv6 literal passed 422 then
  failed at the cmdlet (502). Switched to `IPv4Address` (new + existing specs + read
  query params) → fails closed at the boundary (422), matching the deferred-IPv6 design.
- **`OptionCode` off-by-one.** `le=255` accepted the reserved **End (255)** option → now
  `le=254` (0 Pad / 255 End are control codes, not settable).
- **`LeaseDurationDays` unbounded** → a huge value (e.g. a ms/seconds typo) overflowed the
  PS `[int]` cast / `New-TimeSpan` → 500/502; now `le=3650` → clean 422.
- **Reservation IP-only dup guard.** Reserving an IP already held by a **different** client
  returned a silent 200 no-op, discarding the caller's binding. Now compares `ClientId`
  (separator/case-normalised): same client → benign 200, different client → conflict 502.
- **Blank generic-option `Value` elements** (`[""]`, `["   "]`, `["a",""]`) slipped the
  length-only check → degenerate write; now rejected (422).

After these fixes, the branch harnesses (all 14 scripts), the validator sweep, the wiring
check (16/16 methods 1:1), and whole-tree compile are green.

## 5. Verification (and honest limits)

Runnable here: `py_compile`; `pwsh` AST parse of every `.ps1` (raw + rendered);
pydantic validator checks (MAC, enums, option XOR, IPs); a stubbed-cmdlet behavioral
harness for the mutating scripts (idempotency guards, option named/generic dispatch,
reservation-by-IP safety).

Not runnable here (reported as such): full `pytest` and live execution need the `t`
lib, `.env`, and a reachable DHCP server. The **read JSON-parse path** in particular
cannot be exercised without a live server; the parse/normalise logic is unit-tested
against sample JSON instead.

## 6. Out of scope / flags

- **Auth:** the dhcp router has **no `verify_token`** (only dhcp + certificate lack
  it). New routes match that for consistency; aligning the whole dhcp router to
  require auth is a separate, cross-cutting change.
- Scope **range** modification; DHCP **lease** management; option-definition
  creation; IPv6 (`Dhcpv6`) — all deferred.
- Existing create/delete-scope routes and their inconsistencies (mixed `str()`
  usage, differing catch payloads) are left untouched.
