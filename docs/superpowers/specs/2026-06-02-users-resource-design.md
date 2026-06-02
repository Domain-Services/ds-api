# Design: `users` resource — full Active Directory account lifecycle

- **Date:** 2026-06-02
- **Status:** Approved (design), pending implementation
- **Author:** guy bernshtein (with Claude)

## 1. Problem

The `ds-api` service exposes Active Directory / Windows automation as FastAPI
resources backed by PowerShell scripts executed over PSRP/WinRM. There is a
`svc_users` resource for *service* accounts, but no resource for managing the
lifecycle of regular AD **user** accounts.

We need a new `users` resource. The primary requested capability is
**unlocking a locked-out AD account**; the agreed scope is the full account
lifecycle: create, delete, unlock, enable, disable, reset-password.

## 2. How the codebase works (context)

Every resource under `src/v1/resources/<name>/` follows an identical layered
pattern (canonical reference: `svc_users`):

| Layer | Responsibility |
| --- | --- |
| `router.py` | FastAPI `APIRouter`; parse `reqBody.spec`, build `PlatformLogger(RESOURCE_NAME, req.url.path, req.method)`, call the service inside `try/except` → `HTTPException(status_code=502, detail=str(e))`. `response_model=OperationResponse`. |
| `service.py` | Thin orchestration: log intent, delegate to the repository. |
| `repository.py` | Calls `execute_script(resource="<name>", script="X.ps1", **fields)`. |
| `schemas/requests.py` | `XRequest(OperationRequest)` with `spec: XSpecs`. The `OperationRequest` envelope (from the private `t` lib) also carries an optional `metadata` field. |
| `schemas/specs.py` | `XSpecs(BaseModel)` — the actual validated fields. |
| `schemas/responses.py` | Only when a custom response is needed (name generators). Not needed here. |
| `constants.py` | `RESOURCE_NAME` + limits. |
| `powershell_scripts/<name>/*.ps1` | **Jinja2 templates**, not `param()` scripts. Values are inlined as single-quoted PowerShell literals: `$x = '{{ x }}'`. |

`psrp/script_handler.py::execute_script` renders the template
(`jinja2.Template(...).render(**escape_kwargs(**kwargs))`), escapes `'`→`''`
to neutralise quote-injection, runs it via `pypsrp`, and returns
`OperationResponse(return_code=200, status="success", stdout=..., status_code=200)`
— or raises if the PowerShell run reports `hadErrors`.

Conventions worth preserving:

- **camelCase** method/field names (`createSvcUser`, `accountName`) — unusual
  for Python but consistent across the repo. Match it, don't "fix" it.
- **One explicit spec/request class per operation**, even when several are
  field-identical (e.g. delete/unlock/enable/disable all carry only an
  identifier). The repo duplicates rather than sharing a base; we follow suit
  so each endpoint contract can evolve independently.
- **No `__init__.py`** anywhere — implicit namespace packages; `pytest.ini` sets
  `pythonpath = .`.

## 3. Pre-existing blockers (discovered, must be neutralised for tests to run)

In *this local checkout* `from main import app` fails for two reasons — but the
handling differs because the two are not the same kind of problem:

1. `main.py:11` imports `src.v1.resources.certificate.router`. The `certificate/`
   package is absent **locally**, but it exists in the user's closed-network
   deployment. → **Keep the route as-is.** (An earlier draft proposed commenting
   it out; reverted per user — "file missing locally" ≠ "doesn't exist in prod".)
2. `src/v1/resources/dhcp/repository.py:42` has a genuine Python **syntax error**
   in committed code (`psrp_server=,`). → **Fix it minimally** to
   `psrp_server="dhcp"`, matching the `create` function's PSRP target on the line
   above, so the `dhcp` route is *kept* and the import chain resolves.

`main.py` therefore only **adds** the `users` router, registered with
`Depends(verify_token)` exactly like the other authenticated routes
(`dns`, `computers`, `svc_users`, `gmsa`).

Environmental limits (not code bugs): the private `t`
(`tashtiot-apis-library`) package is not installed locally, there is no `.env`,
and `psrp/constants.py` hard-`assert`s `PSRP_USER/PASSWORD/SERVER`. Therefore
"valid → 200" tests require a live AD/PSRP target (true of *every* existing
test); only "invalid → 422" validation tests pass without one.

## 4. Design

### 4.1 Endpoint contract — all under `/api/v1/users`, behind `verify_token`

Uniform action sub-paths (generalises the approved `POST /unlock` choice; with
six operations this is the least ambiguous layout):

| Operation | Method | Path | Spec fields | PowerShell script | AD cmdlet |
| --- | --- | --- | --- | --- | --- |
| Create | `POST` | `/create` | `samAccountName, OU, password` | `Create-User.ps1` | `New-ADUser` |
| Delete | `DELETE` | `/delete` | `samAccountName` | `Delete-User.ps1` | `Remove-ADUser` |
| Unlock | `POST` | `/unlock` | `samAccountName` | `Unlock-User.ps1` | `Unlock-ADAccount` |
| Enable | `POST` | `/enable` | `samAccountName` | `Enable-User.ps1` | `Enable-ADAccount` |
| Disable | `POST` | `/disable` | `samAccountName` | `Disable-User.ps1` | `Disable-ADAccount` |
| Reset password | `POST` | `/reset-password` | `samAccountName, newPassword` | `Reset-User-Password.ps1` | `Set-ADAccountPassword` |

All return `OperationResponse`; all wrap errors as `HTTPException(502)`.

### 4.2 Identifier & OU semantics

- **`samAccountName`** identifies the account (maps to `-Identity`). Constrained
  via `StringConstraints` to `max_length = 20` (the real AD `sAMAccountName`
  limit) **and** charset `^[A-Za-z0-9._-]+$` — rejecting hostile identifiers
  (quotes, `;`, backticks, spaces) at the API boundary (422) as defense-in-depth.
- **Injection note:** PowerShell-injection via single quotes is independently
  neutralised by `psrp/script_handler.escape_kwargs` (`'`→`''`) before Jinja
  render, and PowerShell single-quoted literals have no other escape. Verified by
  AST inspection: the raw payload `evil'; Remove-Item -Recurse C:\…` parses
  `Remove-Item` as a *command*, but the `escape_kwargs`-escaped payload stays an
  *inert string literal*. `password`/`newPassword` are deliberately **not**
  charset-restricted (they must allow special chars incl. `'`; AD enforces
  complexity server-side) but carry a `min_length=1` guard (added post-review) so
  an empty password is rejected at the boundary (422) instead of failing
  downstream as a 502. `OU` is left as a free string (a DN with `=,` spaces)
  validated for existence at runtime.

### 4.6 Multi-agent review outcome (2026-06-02)

A 6-lens workflow (conventions, wiring, schemas, PowerShell, tests, security; 27
agents) with adversarial verification of every finding produced **10 confirmed /
11 dismissed**. No real defect in the new code: the only `critical` is the
pre-existing missing `certificate` module (kept by design — see §3). Applied
fixes: `min_length=1` on `password`/`newPassword`; added negative tests
exercising the `samAccountName` charset/length whitelist (previously uncovered);
suppressed a stray `Get-ADUser` object on `Create-User.ps1`'s success path
(`$null = …`). Deferred as optional: an `OU` DN-shape validator, a complexity
floor beyond non-empty, and an autouse PSRP mock to make `valid→200` runnable
offline (the whole repo currently relies on a live target for those).
- **`OU`** (create only) is treated as a **full distinguished name** supplied by
  the caller and used directly as `-Path`. The resource makes no assumption
  about the org's OU tree (unlike `svc_users`, which hardcodes a
  `Service Accounts/_Management` parent).

### 4.3 Files

Create `src/v1/resources/users/`:

```
constants.py          RESOURCE_NAME = "USER_OBJECT"; SAM_ACCOUNT_NAME_MAX_LENGTH = 20
repository.py         class UserRepository: createUser/deleteUser/unlockUser/
                      enableUser/disableUser/resetUserPassword  → execute_script(resource="users", ...)
service.py            class UserService: same six @staticmethods, log + delegate
router.py             six endpoints per §4.1
schemas/specs.py      CreateUserSpecs, DeleteUserSpecs, UnlockUserSpecs,
                      EnableUserSpecs, DisableUserSpecs, ResetUserPasswordSpecs
schemas/requests.py   matching *Request(OperationRequest) wrappers
```

Create `src/v1/powershell_scripts/users/`: the six `.ps1` Jinja2 templates above.

Create `tests/v1/users/` (mirrors `tests/v1/svc_users/`):

```
conftest.py           re-export fixtures (from tests.v1.users.fixtures.* import *)
constants.py          TEST_SAM_ACCOUNT_NAME, TEST_OU, TEST_PASSWORD, TEST_NEW_PASSWORD
fixtures/specs.py     valid + invalid *Specs fixtures
fixtures/requests.py  valid + invalid *Request fixtures (spec + metadata)
test_users_crud.py    valid→200 / invalid→422 for each operation
```

Modify `main.py`: comment out `certificate` + `dhcp` (TODOs); add
`users_router` import and
`include_router(users_router, prefix="/api/v1/users", tags=["Users - v1"], dependencies=[Depends(verify_token)])`.

### 4.4 PowerShell behaviour

Each script mirrors the existing style: existence check, idempotent guards where
meaningful, `Write-Output` status messages, and `try { ... } catch { $exception = $_; Write-Output $exception; throw $exception }`
so that a real failure surfaces as `hadErrors` → `execute_script` raises → router
returns `502`, while benign "already in target state / does not exist" cases
`Write-Output ... ; exit` cleanly → `200`.

Core script (`Unlock-User.ps1`):

```powershell
$samAccountName = '{{ samAccountName }}'
try {
    $user = Get-ADUser -Identity $samAccountName -Properties LockedOut -ErrorAction SilentlyContinue
    if (-not $user) { Write-Output "User '$($samAccountName)' does not exist."; exit }
    if (-not $user.LockedOut) { Write-Output "User '$($samAccountName)' is not locked. Nothing to do."; exit }
    Unlock-ADAccount -Identity $samAccountName
    Write-Output "User '$($samAccountName)' unlocked successfully."
}
catch { $exception = $_; Write-Output $exception; throw $exception }
```

### 4.5 Validation strategy in tests

- **Invalid fixtures** use `XSpecs.model_construct(<wrong/partial fields>)` so the
  serialized body omits a required field; FastAPI re-validation → `422`. (Same
  technique as `tests/v1/svc_users/fixtures/specs.py`.) This is the offline-safe
  path.
- **Valid fixtures** build well-formed requests; `valid → 200` exercises the full
  PSRP path and requires a live target, consistent with the rest of the suite.

## 5. Verification plan (and honest limits)

Runnable here:
- `python3 -m py_compile` on every new `.py` and on `main.py`.
- `pwsh` (7.4.5 present) AST/syntax parse of each `.ps1`
  (`[System.Management.Automation.Language.Parser]::ParseInput`). The
  `ActiveDirectory` module is absent on macOS, so this validates **syntax only**,
  not live execution.
- Jinja-render sanity check: substitute sample values for `{{ ... }}` and confirm
  the rendered PowerShell still parses.

Not runnable here (will be reported as such, never claimed as passing):
- `pytest` end-to-end — needs the private `t` library, a `.env`, and a live
  AD/PSRP server.

## 6. Out of scope

- Fixing `dhcp`'s logic or restoring `certificate` (only neutralised in `main.py`).
- Group membership, OU creation, name-generation, or any non-lifecycle user op.
- Adding `__init__.py` files (against repo convention).
