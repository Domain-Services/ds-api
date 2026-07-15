# Design: `organizational_units` resource — AD OU lifecycle + delegation

- **Date:** 2026-07-15
- **Status:** Approved (design), pending implementation
- **Author:** guy bernshtein (with Claude)

## 1. Problem

`ds-api` exposes Active Directory automation as FastAPI resources backed by
PowerShell scripts executed over PSRP/WinRM. There are resources for `users`,
`svc_users`, `computers`, `dns`, `dhcp`, and `gmsa`, but **no resource for
managing Organizational Units** — the containers those objects live in.

We need a new `organizational_units` resource covering the full OU lifecycle
(create, delete, rename, move), property edits, the accidental-deletion safety
flag, and — the primary explicit ask — **delegation of control** ("giving
permissions" over an OU to a security principal).

## 2. How the codebase works (context)

Every resource under `src/v1/resources/<name>/` follows an identical layered
pattern (canonical reference here: `users`):

| Layer | Responsibility |
| --- | --- |
| `router.py` | FastAPI `APIRouter`; parse `reqBody.spec`, build `PlatformLogger(RESOURCE_NAME, req.url.path, req.method)`, call the service inside `try/except` → `HTTPException(status_code=502, detail=str(e))`. `response_model=OperationResponse`. |
| `service.py` | Thin orchestration: log intent, delegate to the repository. `@staticmethod` only. |
| `repository.py` | Pick a `.ps1` filename, call `execute_script(resource="<name>", script="X.ps1", **fields)`. `@staticmethod` only. |
| `schemas/requests.py` | `XRequest(OperationRequest)` with `spec: XSpecs`. The `OperationRequest` envelope (private `t` lib) also carries an optional `metadata` field. |
| `schemas/specs.py` | `XSpecs(BaseModel)` — the validated fields (Pydantic v2). |
| `constants.py` | `RESOURCE_NAME` + limits. |
| `powershell_scripts/<name>/*.ps1` | **Jinja2 templates**, not `param()` scripts. Values are inlined as single-quoted PowerShell literals: `$x = '{{ x }}'`. |

`psrp/script_handler.py::execute_script(resource, script, psrp_server=PSRP_SERVER, **kwargs)`
renders the template (`jinja2.Template(...).render(**escape_kwargs(**kwargs))`),
escapes `'`→`''` to neutralise quote-injection, runs it via `pypsrp`
(`Client(..., ssl=False).execute_ps(script)` → `(output, streams, hadErrors)`),
and returns `OperationResponse(return_code=200, status="success", stdout=output,
status_code=200)` — or `raise Exception(output)` if the run reports `hadErrors`.

Conventions preserved (from the `users` design):

- **camelCase** service/repository methods and spec/JSON fields
  (`createUser`, `samAccountName`) — unusual for Python but consistent
  repo-wide. Match it, don't "fix" it.
- **One explicit spec/request class per operation**, even when field-identical.
- **No `__init__.py`** anywhere — implicit PEP-420 namespace packages;
  `pytest.ini` sets `pythonpath = .`.
- Router functions are `snake_case`; classes `PascalCase`; request body param is
  named `reqBody`.

### 2.1 Route-style precedent

Two styles coexist: **action sub-paths** (`users`, `svc_users`:
`POST /create`, `POST /unlock`) and **REST verbs on the bare path**
(`computers`: `POST ""`, `PUT ""`). OU has the most operations of any resource
(ten), so the action-sub-path style is the least ambiguous — same choice the
`users` design made for the same reason.

## 3. Design

### 3.1 Endpoint contract — all under `/api/v1/ou`, behind `verify_token`

| # | Operation | Method | Path | Spec fields | PowerShell script | AD mechanism |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Create | `POST` | `/create` | `name, path, description?, protected=True` | `Create-OU.ps1` | `New-ADOrganizationalUnit` |
| 2 | Delete | `DELETE` | `/delete` | `ou, recursive=False` | `Delete-OU.ps1` | `Remove-ADOrganizationalUnit` |
| 3 | Rename | `POST` | `/rename` | `ou, newName` | `Rename-OU.ps1` | `Rename-ADObject` |
| 4 | Move | `POST` | `/move` | `ou, targetPath` | `Move-OU.ps1` | `Move-ADObject` |
| 5 | Set properties | `POST` | `/set-properties` | `ou, description?, managedBy?` | `Set-OU-Properties.ps1` | `Set-ADOrganizationalUnit` |
| 6 | Protect | `POST` | `/protect` | `ou` | `Protect-OU.ps1` | `Set-ADOrganizationalUnit -ProtectedFromAccidentalDeletion $true` |
| 7 | Unprotect | `POST` | `/unprotect` | `ou` | `Unprotect-OU.ps1` | `Set-ADOrganizationalUnit -ProtectedFromAccidentalDeletion $false` |
| 8 | Delegate (preset) | `POST` | `/delegate` | `ou, principal, task` | `Delegate-OU.ps1` | `dsacls` preset |
| 9 | Delegate (raw ACE) | `POST` | `/delegate-ace` | `ou, principal, rights, accessControlType=Allow, objectType?, inheritanceType=All, inheritedObjectType?` | `Delegate-OU-Ace.ps1` | `ActiveDirectoryAccessRule` + `Set-Acl AD:` |
| 10 | Revoke | `POST` | `/revoke` | `ou, principal` | `Revoke-OU.ps1` | `dsacls /R` |

All return `OperationResponse`; all wrap downstream errors as `HTTPException(502)`.

Router functions: `create_ou`, `delete_ou`, `rename_ou`, `move_ou`,
`set_ou_properties`, `protect_ou`, `unprotect_ou`, `delegate_ou`,
`delegate_ou_ace`, `revoke_ou`. Service/repository class:
`OrganizationalUnitService` / `OrganizationalUnitRepository`, methods
`createOu`, `deleteOu`, `renameOu`, `moveOu`, `setOuProperties`, `protectOu`,
`unprotectOu`, `delegateOu`, `delegateOuAce`, `revokeOu`.

### 3.2 Identifier & DN semantics

- **`ou`** identifies an *existing* OU and is its full distinguished name
  (`OU=Sales,DC=corp,DC=com`), used directly as `-Identity`. Free `str`
  (`min_length=1`); AD validates existence at runtime.
- **Create** takes `name` (the RDN leaf, e.g. `Sales`) + `path` (parent DN,
  e.g. `DC=corp,DC=com`) — mirroring `New-ADOrganizationalUnit -Name -Path` and
  the `users` create split (`samAccountName` + `OU`).
- **`principal`** (delegate/revoke) is the security principal *receiving* rights:
  `DOMAIN\Group`, a bare name, or a DN. Free `str` (`min_length=1`).

### 3.3 Validation strategy (defense-in-depth, mirrors `users`)

- **`name`** (create RDN): `StringConstraints(min_length=1, max_length=64,
  pattern=r"^[A-Za-z0-9 ._-]+$")`. Allows spaces (real OU names like
  `Service Accounts`) but rejects RDN-special/injection chars (`, \ # + < > ; " =`
  and quotes/backticks/semicolons) at the boundary → 422. (`ou`/`path`/
  `targetPath` are DNs containing `= , space` and cannot be tightly whitelisted;
  they stay free strings, exactly as `users` treats its `OU` field.)
- **Injection** is independently neutralised: `escape_kwargs` turns `'`→`''`
  before Jinja render, and every value lands inside a single-quoted PowerShell
  literal (`$x = '{{ x }}'`), which has no further escape — a hostile
  `evil'; Remove-Item …` stays an inert string. External-tool args (`dsacls`,
  `Set-Acl`) receive PowerShell *string variables*, never re-parsed as code.
- **`set-properties`**: a `@model_validator(mode="after")` requires at least one
  of `description`/`managedBy` — a no-op edit is rejected at the boundary (422)
  rather than silently doing nothing.
- **Enums** (`task`, `accessControlType`, `inheritanceType`, `rights`): typed as
  `str, Enum` subclasses → an out-of-set value is a 422 automatically.

### 3.4 Delegation model ("giving permissions")

Two endpoints (chosen: preset **and** raw), plus revoke.

**`/delegate` — preset `task` enum** (`DelegationTask`), each mapped in
`Delegate-OU.ps1` to a `dsacls` invocation on the OU DN. Display names for
extended rights are locale-sensitive, so extended rights use their well-known
`rightsGuid` (e.g. Reset Password = `{00299570-246d-11d0-a768-00aa006e0529}`):

| `task` | Effect | dsacls (sketch; `$ou`, `$principal` are PS variables) |
| --- | --- | --- |
| `reset-user-passwords` | Reset passwords on descendant users | `dsacls $ou /I:S /G "$($principal):CA;{00299570-246d-11d0-a768-00aa006e0529};user"` |
| `create-delete-users` | Create/delete user objects | `dsacls $ou /I:T /G "$($principal):CCDC;user"` |
| `create-delete-groups` | Create/delete groups | `dsacls $ou /I:T /G "$($principal):CCDC;group"` |
| `create-delete-computers` | Create/delete computers | `dsacls $ou /I:T /G "$($principal):CCDC;computer"` |
| `manage-group-membership` | Modify group membership | `dsacls $ou /I:S /G "$($principal):WP;member;group"` |
| `link-gpo` | Link/unlink GPOs on the OU | `dsacls $ou /G "$($principal):WP;gPLink" /G "$($principal):WP;gPOptions"` |
| `full-control` | Generic All over the subtree | `dsacls $ou /I:T /G "$($principal):GA"` |

`dsacls` reports failure via a non-zero `$LASTEXITCODE` (not the PowerShell
error stream), so each script checks `$LASTEXITCODE` after the call and
`throw`s on non-zero — otherwise a failed delegation would masquerade as a 200.

**`/delegate-ace` — raw ACE.** Builds a
`System.DirectoryServices.ActiveDirectoryAccessRule` from
`principal` (resolved to a `SecurityIdentifier`/`NTAccount`), `rights`
(`ActiveDirectoryRights` enum: `GenericAll`, `WriteProperty`, `CreateChild`,
`ReadProperty`, …), `accessControlType` (`Allow`/`Deny`),
`inheritanceType` (`ActiveDirectorySecurityInheritance`: `None`/`All`/
`Descendents`/`SelfAndChildren`/`Children`), and optional `objectType` /
`inheritedObjectType` GUIDs; applies it via `Get-Acl`/`Set-Acl` on the
`AD:\<ou>` provider path.

**`/revoke`** removes *all* of a principal's ACEs on the OU
(`dsacls $ou /R "$principal"` → also `$LASTEXITCODE`-checked). Unambiguous and
safe; per-task revoke is deferred (YAGNI).

### 3.5 Delete safety (explicit force flags)

`Delete-OU.ps1` receives `ou` + `recursive` (default `false`).
`ProtectedFromAccidentalDeletion` blocks removal, and a non-empty OU needs
`-Recursive`:

- `recursive=false` **and** the OU is protected or non-empty → `Write-Output`
  a clear message and `throw` → 502. Nothing is deleted.
- `recursive=true` → clear `ProtectedFromAccidentalDeletion` on the OU **and its
  descendants** (`Get-ADObject -SearchBase $ou -Filter {ProtectedFromAccidentalDeletion -eq $true} | Set-ADObject -ProtectedFromAccidentalDeletion $false`),
  then `Remove-ADOrganizationalUnit -Identity $ou -Recursive -Confirm:$false`.

Protection also blocks `move`; `Move-OU.ps1` does **not** silently toggle it —
it surfaces AD's error and the message directs the caller to `/unprotect` first.

### 3.6 Boolean marshaling (known ceiling)

`escape_kwargs` only escapes *string* values; a Python `bool` renders through
Jinja as `True`/`False`, which is **not** valid PowerShell (`$true`/`$false`).
No existing script templates a bool. So `recursive` (delete) and `protected`
(create) are passed from the repository as `str(spec.recursive)` and evaluated
in PowerShell: `$recursive = '{{ recursive }}' -eq 'True'`. Marked with a
`ponytail:` comment. (Upgrade path if this spreads: a typed marshaling helper in
`script_handler`, or `bool`-aware `escape_kwargs`.)

### 3.7 Files

Create `src/v1/resources/organizational_units/`:

```
constants.py          RESOURCE_NAME = "OU_OBJECT"; OU_NAME_MAX_LENGTH = 64
schemas/specs.py      10 *Specs(BaseModel) + DelegationTask/ADRights/AccessControlType/InheritanceType enums
schemas/requests.py   10 *Request(OperationRequest) wrappers
repository.py         class OrganizationalUnitRepository: 10 execute_script wrappers (resource="organizational_units")
service.py            class OrganizationalUnitService: 10 log-and-delegate @staticmethods
router.py             10 endpoints per §3.1
```

Create `src/v1/powershell_scripts/organizational_units/`: the 10 `.ps1` Jinja2
templates above.

Create `tests/v1/organizational_units/` (mirrors `tests/v1/users/`):

```
constants.py          TEST_OU_NAME, TEST_OU_PATH, TEST_OU_DN, TEST_PRINCIPAL, ...
fixtures/specs.py     valid + invalid *Specs fixtures
fixtures/requests.py  valid + invalid *Request fixtures (spec + metadata)
conftest.py           re-export fixtures
test_ou_crud.py       valid→200 / invalid→422 per operation + charset/enum negatives
```

Modify `main.py`: add `organizational_units` router import + one
`include_router(ou_router, prefix="/api/v1/ou", tags=["OU - v1"],
dependencies=[Depends(verify_token)])`. Every existing route untouched.

No `__init__.py` (repo uses implicit namespace packages).

## 4. Verification plan (and honest limits)

Runnable in this checkout:
- `python3 -m py_compile` on every new `.py` and on `main.py`.
- `pwsh` (7.4.5 present) AST parse of each `.ps1`
  (`[System.Management.Automation.Language.Parser]::ParseFile/ParseInput`).
  The `ActiveDirectory` module and `dsacls` are absent on macOS, so this
  validates **syntax only**, not live execution.
- Jinja-render sanity: substitute sample values (incl. `recursive`/`protected`
  bools as `"True"/"False"`) and confirm the rendered PowerShell still parses.

Not runnable here (reported as such, never claimed passing):
- `pytest` end-to-end — needs the private `t` library, a `.env`, and a live
  AD/PSRP target. Consistent with every existing test: `invalid→422` cases are
  pure Pydantic and pass offline; `valid→200` needs a live target.

## 4.1 Multi-agent review outcome (2026-07-15)

A 6-lens adversarial workflow (conventions-wiring, schemas-validation,
powershell-correctness, delegation-security, tests, injection-boundary; each
finding refuted by an independent skeptic before counting) produced **2 confirmed
defects** — both in the genuinely novel logic, not the template-mirrored parts
(conventions-wiring / tests / injection-boundary each returned **zero**):

1. *(low)* `set-properties` no-op guard checked only `is None`, so an empty-string
   `description`/`managedBy` slipped past the promised 422 (§3.3) into a silent
   200 no-op. **Fixed:** the validator now treats empty/whitespace-only values as
   absent; regression test added.
2. *(high)* `Delegate-OU-Ace.ps1` dropped `inheritedObjectType` when `objectType`
   was empty (the inheritedObjectType-only case fell through to the 4-arg ACE
   overload), silently over-granting the ACE to **all** descendant object classes.
   **Fixed:** added the `inheritedObjectType`-only branch using the 5-arg
   `ActiveDirectoryAccessRule` overload.

Deterministic cross-checks also passed: whole-tree `py_compile`; `pwsh` AST parse
of all 10 scripts (raw + rendered, all four GUID combinations); pydantic validator
behaviour; and an AST check that every repository `execute_script` kwarg matches
the `{{ … }}` placeholders in the script it names (1:1, no drift).

## 4.2 Behavioral edge-case audit (2026-07-15)

A second, independent edge-case sweep (6-area discovery workflow) plus deterministic
harnesses that actually **execute** the PowerShell logic against stubbed AD cmdlets
(delete safety matrix, bool round-trip, dsacls dispatch, injection) surfaced four
fixes beyond §4.1:

1. **SECURITY — `principal` dsacls injection.** `principal` was only `min_length=1`.
   A value like `DOMAIN\bob:GA` renders into the dsacls `"trustee:permission"` spec;
   dsacls splits on the first `:`, so the caller could smuggle `GA` (full control)
   in place of the intended grant. **Fixed:** `principal` is now whitelisted to
   `^[A-Za-z0-9 ._\\-]+$` (rejects `: ; /` and DNs). Also corrects the contract —
   the ACE path (`NTAccount.Translate`) never accepted DNs anyway. + regression tests.
2. **`OuName` leading/trailing/all-whitespace.** `" "` / `"Sales "` passed the charset
   (space is allowed) but AD trims stored RDNs, defeating the idempotency guard and
   the post-create DN reconstruction. **Fixed:** an `AfterValidator` rejects edge/all
   whitespace (create `name` + rename `newName`). + tests.
3. **Whitespace-only `description`/`managedBy` written to AD.** The set-properties
   validator's comment promised whitespace counts as absent, but the repository only
   did `or ""`, so `"   "` reached AD and overwrote the real attribute. **Fixed:** a
   `_blank_to_empty` collapse in the repository (create + set-properties).
4. **Non-transactional recursive delete.** The recursive protection-clear
   (`Set-ADObject`) lacked `-ErrorAction Stop`, so a failed clear was non-terminating
   and the destructive `Remove -Recursive` still ran. **Fixed:** `-ErrorAction Stop`
   aborts (→502) before any removal. Also `Create-OU` now uses `-PassThru` for the
   real DN instead of reconstructing it.

## 4.3 Remaining edge-case fixes (2026-07-15)

A follow-up pass ("fix all") resolved the rest of the deferred items:

- **Not-found → 502 (chosen: "502 for OU + flag the rest").** `rename`/`move`/
  `set-properties`/`protect`/`unprotect` on a missing OU, and `create` under a missing
  parent, now `throw` → 502 instead of a benign 200 that masked the failure.
  `delete`-not-found and `create`-duplicate stay benign 200 (the desired end state is
  reached — idempotent). **Follow-up:** `users`/`svc_users`/`computers` still return
  200 on not-found (the convention this OU work originally mirrored); align them in a
  later pass.
- **Boundary hardening (422 instead of a runtime 502):** `objectType`/
  `inheritedObjectType` are GUID-format-validated; `ou`/`path`/`targetPath` reject
  blank/whitespace-only values; `protected`/`recursive` are **`StrictBool`** (only a
  real JSON boolean — `"yes"`/`"true"`/`1` are 422, closing the "stringy truthy
  silently escalates a recursive delete" footgun); OU `name` must contain ≥1
  alphanumeric (blocks `.`/`..`/`._-`).

**Still deferred by design (documented, not defects):**

- `recursive=true` is an unconditional force (unprotect subtree + recursive delete) —
  the approved "explicit force flags" behaviour (§3.5). It *is* the force flag.
- `revoke` (`dsacls /R`) removes *all* of a principal's ACEs and reports success even
  when the principal had none — best-effort by design (§3.4).
- Bare (domainless) `principal` may resolve to a BUILTIN/well-known account on the raw
  ACE path; callers should domain-qualify (`DOMAIN\name`).
- Raw-ACE `inheritanceType` defaults to `All` (the common "delegate over the subtree"
  intent); the caller sends `rights` explicitly, so this is a documented default.
- Recursive delete is non-transactional (AD cannot atomically clear-then-remove); the
  `-ErrorAction Stop` on the clear (§4.2) aborts before the destructive remove, which
  is the best available mitigation.

## 5. Out of scope

- Reads (`GET /get`, `/list`) — deferred; the API is write-only today.
- Per-task revoke (revoke removes all of a principal's ACEs).
- GPO *creation* (only linking), OU-tree discovery, nested-OU bulk ops.
- Fixing unrelated pre-existing issues (`dhcp`, `certificate`) — untouched here;
  those blockers were already addressed on the `users` branch this builds atop.
- Adding `__init__.py` files (against repo convention).
