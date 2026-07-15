# `organizational_units` Resource Implementation Plan

> **For agentic workers:** implement task-by-task; each task ends with a
> syntax/verification check and an atomic commit. Full field/route/cmdlet detail
> lives in the design: `docs/superpowers/specs/2026-07-15-organizational-units-design.md`.

**Goal:** Add an `organizational_units` FastAPI resource managing the full AD OU
lifecycle + delegation of control, by executing PowerShell over PSRP — mirroring
the `users` resource pattern exactly.

**Architecture:** `router → service → repository → execute_script(resource="organizational_units", script="X.ps1", **fields)`.
Scripts are Jinja2 templates rendering single-quoted PowerShell literals.
Requests use the `OperationRequest` envelope; responses are `OperationResponse`.

**Tech Stack:** Python 3.12+, FastAPI, Pydantic v2, `pypsrp`, Jinja2, pytest,
PowerShell 7 (`ActiveDirectory` cmdlets + `dsacls` on the PSRP target at runtime).

---

## Environment caveat (read first)

Full `pytest` **cannot run in this checkout**: the private `t`
(`tashtiot-apis-library`) package isn't installed, there's no `.env`, and
`psrp/constants.py` hard-`assert`s PSRP creds. In-session verification uses:
`python3 -m py_compile <file>` and `pwsh` AST parse of `.ps1`. `invalid→422`
tests are pure Pydantic (pass offline); `valid→200` needs a live AD/PSRP target
(true of every existing test).

---

## The 10 routes (all `/api/v1/ou`, `→ OperationResponse`, errors → 502)

`POST /create` · `DELETE /delete` · `POST /rename` · `POST /move` ·
`POST /set-properties` · `POST /protect` · `POST /unprotect` ·
`POST /delegate` · `POST /delegate-ace` · `POST /revoke`.

---

## Task 0: Branch + wire `main.py`

- [ ] Branch `feat/organizational-units` (off current HEAD, which carries `users`).
- [ ] `main.py`: add `from src.v1.resources.organizational_units.router import router as ou_router`
  and one registration block:

```python
app.include_router(
    ou_router,
    prefix="/api/v1/ou",
    tags=["OU - v1"],
    dependencies=[Depends(verify_token)],
)
```

- [ ] Verify `python3 -m py_compile main.py` → exit 0. Commit.

## Task 1: `constants.py`

```python
RESOURCE_NAME = "OU_OBJECT"
OU_NAME_MAX_LENGTH = 64
```
Verify + commit.

## Task 2: `schemas/specs.py`

Enums (`str, Enum`): `DelegationTask` (7 presets, §3.4), `AccessControlType`
(`Allow`/`Deny`), `InheritanceType` (`None`/`All`/`Descendents`/
`SelfAndChildren`/`Children`), `ADRights` (`GenericAll`/`GenericRead`/
`WriteProperty`/`ReadProperty`/`CreateChild`/`DeleteChild`/`Self`/
`WriteDacl`/`WriteOwner`).

`OuName = Annotated[str, StringConstraints(min_length=1, max_length=OU_NAME_MAX_LENGTH, pattern=r"^[A-Za-z0-9 ._-]+$")]`.

Ten specs: `Create/Delete/Rename/Move/SetProperties/Protect/Unprotect/Delegate/DelegateAce/Revoke` +
`OrganizationalUnitSpecs`. Notable fields:
- `CreateOrganizationalUnitSpecs`: `name: OuName`, `path: str`, `description: Optional[str] = None`, `protected: bool = True`.
- `DeleteOrganizationalUnitSpecs`: `ou: str`, `recursive: bool = False`.
- `SetOrganizationalUnitPropertiesSpecs`: `ou: str`, `description: Optional[str] = None`, `managedBy: Optional[str] = None` + `@model_validator(mode="after")` requiring ≥1 set.
- `DelegateAceOrganizationalUnitSpecs`: `ou, principal, rights: ADRights, accessControlType: AccessControlType = Allow, objectType: Optional[str] = None, inheritanceType: InheritanceType = All, inheritedObjectType: Optional[str] = None`.

Verify + commit.

## Task 3: `schemas/requests.py`

Ten `*Request(OperationRequest)` with `spec: *Specs`. Verify + commit.

## Task 4: `repository.py`

`class OrganizationalUnitRepository`, 10 `@staticmethod`s → `execute_script(resource="organizational_units", script=..., **fields)`.
Booleans marshaled as strings: `recursive=str(spec.recursive)`,
`protected=str(spec.protected)`. Optional fields default to `""` when `None`
(e.g. `description=spec.description or ""`). Verify + commit.

## Task 5: `service.py`

`class OrganizationalUnitService`, 10 log-and-delegate `@staticmethod`s. Verify + commit.

## Task 6: `router.py`

10 endpoints per the table; identical handler shape to `users`
(`spec = reqBody.spec`; `logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)`;
`try: return OrganizationalUnitService.x(...) except Exception as e: logger.error(...); raise HTTPException(502, str(e))`).
Verify + commit.

## Task 7: PowerShell scripts (10)

Each mirrors repo style: `$x = '{{ x }}'` header, existence/idempotency guards,
`Write-Output` status, `try { ... } catch { $exception = $_; Write-Output $exception; throw $exception }`.
Special handling:
- **Delete-OU.ps1** — parse `$recursive = '{{ recursive }}' -eq 'True'`; protected/non-empty guard; recursive path clears protection on subtree then `Remove-ADOrganizationalUnit -Recursive -Confirm:$false` (design §3.5).
- **Create-OU.ps1** — `$protected = '{{ protected }}' -eq 'True'`; skip `-Description` when `'{{ description }}'` empty; existence guard on `$path`.
- **Delegate-OU.ps1** — `switch ($task)` → `dsacls` per §3.4; **check `$LASTEXITCODE` and `throw` on non-zero**.
- **Delegate-OU-Ace.ps1** — build `ActiveDirectoryAccessRule`; `Set-Acl AD:\$ou`.
- **Revoke-OU.ps1** — `dsacls $ou /R "$principal"`; `$LASTEXITCODE` check.
- **Move-OU.ps1** — `Move-ADObject`; surface protection error, don't toggle.

Verify: `pwsh` AST parse of each raw template **and** each rendered output
(sample values incl. `recursive/protected` = `"True"/"False"`). Commit.

## Task 8: Test constants + spec fixtures

`tests/v1/organizational_units/constants.py` + `fixtures/specs.py` (valid + invalid
per op; invalid via `model_construct` omitting required fields; plus a bad-charset
name and a bad-enum `task`). Verify + commit.

## Task 9: Request fixtures + conftest

`fixtures/requests.py` (`*Request(metadata=valid_metadata, spec=...)`) + `conftest.py`
(`from ...fixtures.specs import *` / `.requests import *`). Verify + commit.

## Task 10: CRUD tests

`test_ou_crud.py`: per route, `valid→200` (POST, or `client.request(method="DELETE")`
for delete) and `invalid→422`; plus charset/enum negative tests. `headers = {"Authorization": "Bearer ..."}`.
Verify (`py_compile`); full `pytest` = maintainer env only. Commit.

## Task 11: Final verification

- [ ] `python3 -m py_compile $(find src tests main.py -name '*.py')` → exit 0.
- [ ] `pwsh` parse all 10 scripts (raw + rendered) → OK.
- [ ] Multi-lens adversarial review workflow (conventions/wiring/schemas/PowerShell/
  delegation-correctness/tests/security) → apply confirmed findings → commit.
- [ ] App-import smoke test (MAINTAINER ENV): `python -c "from main import app; print([r.path for r in app.routes if '/ou' in r.path])"` → 10 paths.

---

## Self-review checklist

Route↔script↔repository-kwarg↔spec-field names consistent across Tasks 2–10;
delegation `$LASTEXITCODE` checked (else silent-failure 200); delete force-flag
semantics per §3.5; boolean marshaling per §3.6; `set-properties` no-op rejected;
charset whitelist on `name`; verification limits documented honestly.
