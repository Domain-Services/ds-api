# `users` Resource Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a `users` FastAPI resource that manages the full Active Directory user-account lifecycle (create, delete, unlock, enable, disable, reset-password) by executing PowerShell scripts over PSRP — mirroring the existing `svc_users` resource exactly.

**Architecture:** Standard per-resource layered pattern: `router → service → repository → execute_script(resource="users", script="X.ps1", **fields)`. Scripts are Jinja2 templates rendering single-quoted PowerShell literals. Requests use the `OperationRequest` envelope; responses are `OperationResponse`.

**Tech Stack:** Python 3.12+, FastAPI, Pydantic v2, `pypsrp`, Jinja2, pytest, PowerShell 7 (`ActiveDirectory` cmdlets at runtime on the PSRP target).

---

## Environment caveat (read first)

In *this* dev environment the full `pytest` suite **cannot run**: the private `t`
(`tashtiot-apis-library`) package is not installed, there is no `.env`, and
`psrp/constants.py` hard-`assert`s PSRP credentials. So the plan lists the
canonical `pytest` commands for the **maintainer's** environment, but the
*in-session* verification for each task uses tools that work here:

- `python3 -m py_compile <file>` — syntax check without resolving imports.
- `pwsh` AST parse for `.ps1` syntax.

`valid → 200` tests additionally require a live AD/PSRP target (true of every
existing test in the repo). `invalid → 422` tests are pure Pydantic validation.

---

## File structure

**New — `src/v1/resources/users/`**
- `constants.py` — `RESOURCE_NAME`, `SAM_ACCOUNT_NAME_MAX_LENGTH`.
- `schemas/specs.py` — six `*Specs(BaseModel)`.
- `schemas/requests.py` — six `*Request(OperationRequest)`.
- `repository.py` — `UserRepository`, six `execute_script` wrappers.
- `service.py` — `UserService`, six log-and-delegate methods.
- `router.py` — six endpoints.

**New — `src/v1/powershell_scripts/users/`** — six `.ps1` Jinja2 templates.

**New — `tests/v1/users/`** — `constants.py`, `fixtures/specs.py`,
`fixtures/requests.py`, `conftest.py`, `test_users_crud.py`.

**Modified — `main.py`** — neutralise broken `certificate` + `dhcp` imports;
register `users_router`.

No `__init__.py` files (repo uses implicit namespace packages).

---

## Task 0: Branch + wire `main.py`

**Files:** Modify `main.py`, `src/v1/resources/dhcp/repository.py`

> **UPDATE (post-approval, per user):** Do **not** comment out `certificate`/`dhcp`.
> The `certificate` route is kept (the module exists in the closed-network
> deployment). The `dhcp` route is kept by **fixing** its syntax error
> (`src/v1/resources/dhcp/repository.py:42`: `psrp_server=,` → `psrp_server="dhcp"`).
> `main.py` only *adds* the `users_router` (with `Depends(verify_token)`), leaving
> every existing route untouched. The commented-out snippet in Step 2 below is
> superseded by this note.

- [ ] **Step 1: Create a feature branch**

```bash
git checkout -b feat/users-resource
```

- [ ] **Step 2: Edit `main.py`** — comment out the two broken imports and their
`include_router` calls, and register `users`. Resulting import block + router
registrations:

```python
import src.v1.config       # ← this line *must* be first
import os



from fastapi import Depends, FastAPI
from t.auth import verify_token
from t.metrics import setup_metrics
from t.swagger import swagger_initialize

# TODO: `certificate` resource module is missing — restore the package or remove this line.
# from src.v1.resources.certificate.router import router as certificate_router
from src.v1.resources.computers.router import router as computers_router
# TODO: `dhcp/repository.py` has a syntax error (`psrp_server=,`) that breaks import.
#       Fix that line (or remove the bad kwarg so it defaults to PSRP_SERVER) to re-enable.
# from src.v1.resources.dhcp.router import router as dhcp_router
from src.v1.resources.dns.router import router as dns_router
from src.v1.resources.gmsa.router import router as gmsa_router
from src.v1.resources.svc_users.router import router as svc
from src.v1.resources.users.router import router as users_router
```

Then in the router-registration section, comment out the `certificate` and
`dhcp` blocks and add `users`:

```python
app.include_router(
    svc,
    prefix="/api/v1/svc_users",
    tags=["SVC - v1"],
    dependencies=[Depends(verify_token)],
)
app.include_router(
    users_router,
    prefix="/api/v1/users",
    tags=["Users - v1"],
    dependencies=[Depends(verify_token)],
)

# TODO: re-enable once dhcp/repository.py syntax error is fixed.
# app.include_router(dhcp_router, prefix="/api/v1/dhcp", tags=["Dhcp - v1"])
app.include_router(gmsa_router, prefix="/api/v1/gmsa", tags=["GMSA - v1"], dependencies=[Depends(verify_token)])
```

Also comment out the `certificate` `include_router` block (the one with
`prefix="/api/v1/certificate"`).

- [ ] **Step 3: Verify syntax**

Run: `python3 -m py_compile main.py`
Expected: no output (exit 0).

- [ ] **Step 4: Commit**

```bash
git add main.py
git commit -m "fix: neutralise broken certificate/dhcp imports, register users router"
```

---

## Task 1: Constants

**Files:** Create `src/v1/resources/users/constants.py`

- [ ] **Step 1: Write the file**

```python
RESOURCE_NAME = "USER_OBJECT"
SAM_ACCOUNT_NAME_MAX_LENGTH = 20
```

- [ ] **Step 2: Verify** — `python3 -m py_compile src/v1/resources/users/constants.py` → exit 0.

- [ ] **Step 3: Commit** — `git add src/v1/resources/users/constants.py && git commit -m "feat(users): add constants"`

---

## Task 2: Specs schemas

**Files:** Create `src/v1/resources/users/schemas/specs.py`

- [ ] **Step 1: Write the file**

```python
from typing import Annotated

from pydantic import BaseModel, StringConstraints

from ..constants import SAM_ACCOUNT_NAME_MAX_LENGTH

SamAccountName = Annotated[
    str, StringConstraints(max_length=SAM_ACCOUNT_NAME_MAX_LENGTH)
]


class CreateUserSpecs(BaseModel):
    samAccountName: SamAccountName
    OU: str
    password: str


class DeleteUserSpecs(BaseModel):
    samAccountName: SamAccountName


class UnlockUserSpecs(BaseModel):
    samAccountName: SamAccountName


class EnableUserSpecs(BaseModel):
    samAccountName: SamAccountName


class DisableUserSpecs(BaseModel):
    samAccountName: SamAccountName


class ResetUserPasswordSpecs(BaseModel):
    samAccountName: SamAccountName
    newPassword: str
```

> Note: a shared `SamAccountName` type alias is a small DRY win that does **not**
> collapse the per-operation classes (the repo's one-class-per-op convention is
> preserved); each model can still diverge later.

- [ ] **Step 2: Verify** — `python3 -m py_compile src/v1/resources/users/schemas/specs.py` → exit 0.

- [ ] **Step 3: Commit** — `git add src/v1/resources/users/schemas/specs.py && git commit -m "feat(users): add spec schemas"`

---

## Task 3: Request schemas

**Files:** Create `src/v1/resources/users/schemas/requests.py`

- [ ] **Step 1: Write the file**

```python
from t.schemas import OperationRequest

from .specs import (
    CreateUserSpecs,
    DeleteUserSpecs,
    DisableUserSpecs,
    EnableUserSpecs,
    ResetUserPasswordSpecs,
    UnlockUserSpecs,
)


class CreateUserRequest(OperationRequest):
    spec: CreateUserSpecs


class DeleteUserRequest(OperationRequest):
    spec: DeleteUserSpecs


class UnlockUserRequest(OperationRequest):
    spec: UnlockUserSpecs


class EnableUserRequest(OperationRequest):
    spec: EnableUserSpecs


class DisableUserRequest(OperationRequest):
    spec: DisableUserSpecs


class ResetUserPasswordRequest(OperationRequest):
    spec: ResetUserPasswordSpecs
```

- [ ] **Step 2: Verify** — `python3 -m py_compile src/v1/resources/users/schemas/requests.py` → exit 0.

- [ ] **Step 3: Commit** — `git add src/v1/resources/users/schemas/requests.py && git commit -m "feat(users): add request schemas"`

---

## Task 4: Repository

**Files:** Create `src/v1/resources/users/repository.py`

- [ ] **Step 1: Write the file**

```python
from t.logger import PlatformLogger

from src.v1.psrp.script_handler import execute_script

from .schemas.specs import (
    CreateUserSpecs,
    DeleteUserSpecs,
    DisableUserSpecs,
    EnableUserSpecs,
    ResetUserPasswordSpecs,
    UnlockUserSpecs,
)


class UserRepository:
    @staticmethod
    def createUser(spec: CreateUserSpecs, logger: PlatformLogger):
        script = "Create-User.ps1"
        logger.info(
            f"Executing script {script} to create '{spec.samAccountName}' in '{spec.OU}'"
        )
        return execute_script(
            resource="users",
            script=script,
            samAccountName=spec.samAccountName,
            OU=spec.OU,
            password=spec.password,
        )

    @staticmethod
    def deleteUser(spec: DeleteUserSpecs, logger: PlatformLogger):
        script = "Delete-User.ps1"
        logger.info(f"Executing script {script} to delete '{spec.samAccountName}'")
        return execute_script(
            resource="users",
            script=script,
            samAccountName=spec.samAccountName,
        )

    @staticmethod
    def unlockUser(spec: UnlockUserSpecs, logger: PlatformLogger):
        script = "Unlock-User.ps1"
        logger.info(f"Executing script {script} to unlock '{spec.samAccountName}'")
        return execute_script(
            resource="users",
            script=script,
            samAccountName=spec.samAccountName,
        )

    @staticmethod
    def enableUser(spec: EnableUserSpecs, logger: PlatformLogger):
        script = "Enable-User.ps1"
        logger.info(f"Executing script {script} to enable '{spec.samAccountName}'")
        return execute_script(
            resource="users",
            script=script,
            samAccountName=spec.samAccountName,
        )

    @staticmethod
    def disableUser(spec: DisableUserSpecs, logger: PlatformLogger):
        script = "Disable-User.ps1"
        logger.info(f"Executing script {script} to disable '{spec.samAccountName}'")
        return execute_script(
            resource="users",
            script=script,
            samAccountName=spec.samAccountName,
        )

    @staticmethod
    def resetUserPassword(spec: ResetUserPasswordSpecs, logger: PlatformLogger):
        script = "Reset-User-Password.ps1"
        logger.info(
            f"Executing script {script} to reset password for '{spec.samAccountName}'"
        )
        return execute_script(
            resource="users",
            script=script,
            samAccountName=spec.samAccountName,
            newPassword=spec.newPassword,
        )
```

- [ ] **Step 2: Verify** — `python3 -m py_compile src/v1/resources/users/repository.py` → exit 0.

- [ ] **Step 3: Commit** — `git add src/v1/resources/users/repository.py && git commit -m "feat(users): add repository"`

---

## Task 5: Service

**Files:** Create `src/v1/resources/users/service.py`

- [ ] **Step 1: Write the file**

```python
from t.logger import PlatformLogger

from .repository import UserRepository
from .schemas.specs import (
    CreateUserSpecs,
    DeleteUserSpecs,
    DisableUserSpecs,
    EnableUserSpecs,
    ResetUserPasswordSpecs,
    UnlockUserSpecs,
)


class UserService:
    @staticmethod
    def createUser(spec: CreateUserSpecs, logger: PlatformLogger):
        logger.info(f"Creating user '{spec.samAccountName}' in '{spec.OU}'")
        return UserRepository.createUser(spec=spec, logger=logger)

    @staticmethod
    def deleteUser(spec: DeleteUserSpecs, logger: PlatformLogger):
        logger.info(f"Deleting user '{spec.samAccountName}'")
        return UserRepository.deleteUser(spec=spec, logger=logger)

    @staticmethod
    def unlockUser(spec: UnlockUserSpecs, logger: PlatformLogger):
        logger.info(f"Unlocking user '{spec.samAccountName}'")
        return UserRepository.unlockUser(spec=spec, logger=logger)

    @staticmethod
    def enableUser(spec: EnableUserSpecs, logger: PlatformLogger):
        logger.info(f"Enabling user '{spec.samAccountName}'")
        return UserRepository.enableUser(spec=spec, logger=logger)

    @staticmethod
    def disableUser(spec: DisableUserSpecs, logger: PlatformLogger):
        logger.info(f"Disabling user '{spec.samAccountName}'")
        return UserRepository.disableUser(spec=spec, logger=logger)

    @staticmethod
    def resetUserPassword(spec: ResetUserPasswordSpecs, logger: PlatformLogger):
        logger.info(f"Resetting password for user '{spec.samAccountName}'")
        return UserRepository.resetUserPassword(spec=spec, logger=logger)
```

- [ ] **Step 2: Verify** — `python3 -m py_compile src/v1/resources/users/service.py` → exit 0.

- [ ] **Step 3: Commit** — `git add src/v1/resources/users/service.py && git commit -m "feat(users): add service"`

---

## Task 6: Router

**Files:** Create `src/v1/resources/users/router.py`

- [ ] **Step 1: Write the file**

```python
from fastapi import APIRouter, Depends, HTTPException, Request
from t.logger import PlatformLogger
from t.schemas import OperationResponse

from .constants import RESOURCE_NAME
from .schemas.requests import (
    CreateUserRequest,
    DeleteUserRequest,
    DisableUserRequest,
    EnableUserRequest,
    ResetUserPasswordRequest,
    UnlockUserRequest,
)
from .service import UserService

router = APIRouter()


@router.post("/create", response_model=OperationResponse)
def create_user(reqBody: CreateUserRequest, req: Request) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return UserService.createUser(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to create user: {spec.samAccountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.delete("/delete", response_model=OperationResponse)
def delete_user(reqBody: DeleteUserRequest, req: Request) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return UserService.deleteUser(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to delete user: {spec.samAccountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/unlock", response_model=OperationResponse)
def unlock_user(reqBody: UnlockUserRequest, req: Request) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return UserService.unlockUser(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to unlock user: {spec.samAccountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/enable", response_model=OperationResponse)
def enable_user(reqBody: EnableUserRequest, req: Request) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return UserService.enableUser(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to enable user: {spec.samAccountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/disable", response_model=OperationResponse)
def disable_user(reqBody: DisableUserRequest, req: Request) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return UserService.disableUser(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to disable user: {spec.samAccountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))


@router.post("/reset-password", response_model=OperationResponse)
def reset_user_password(
    reqBody: ResetUserPasswordRequest, req: Request
) -> OperationResponse:
    spec = reqBody.spec
    logger = PlatformLogger(RESOURCE_NAME, req.url.path, req.method)
    try:
        return UserService.resetUserPassword(spec=spec, logger=logger)
    except Exception as e:
        logger.error(
            f"Failed to reset password for user: {spec.samAccountName} with error: {str(e)}"
        )
        raise HTTPException(status_code=502, detail=str(e))
```

- [ ] **Step 2: Verify** — `python3 -m py_compile src/v1/resources/users/router.py` → exit 0.

- [ ] **Step 3: Commit** — `git add src/v1/resources/users/router.py && git commit -m "feat(users): add router with 6 lifecycle endpoints"`

---

## Task 7: PowerShell scripts

**Files:** Create six files in `src/v1/powershell_scripts/users/`.

- [ ] **Step 1: `Create-User.ps1`**

```powershell
$samAccountName = '{{ samAccountName }}'
$OU = '{{ OU }}'
$passwordPlain = '{{ password }}'
$password = ConvertTo-SecureString $passwordPlain -AsPlainText -Force

try {
    if (Get-ADUser -Filter { SamAccountName -eq $samAccountName } -ErrorAction SilentlyContinue) {
        Write-Output "The account '$($samAccountName)' already exists. User not created."
        exit
    }

    try {
        $null = Get-ADOrganizationalUnit -Identity $OU -ErrorAction Stop
    }
    catch {
        Write-Output "The OU '$($OU)' does not exist. User not created."
        exit
    }

    New-ADUser `
        -SamAccountName $samAccountName `
        -Name $samAccountName `
        -Path $OU `
        -AccountPassword $password `
        -Enabled $true

    Get-ADUser -Identity $samAccountName -ErrorAction Stop
    Write-Output "Successfully created user '$($samAccountName)' in OU '$($OU)'."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
```

- [ ] **Step 2: `Delete-User.ps1`**

```powershell
$samAccountName = '{{ samAccountName }}'

try {
    $user = Get-ADUser -Identity $samAccountName -ErrorAction SilentlyContinue
    if (-not $user) {
        Write-Output "User '$($samAccountName)' does not exist."
        exit
    }

    Remove-ADUser -Identity $samAccountName -Confirm:$false
    Write-Output "User '$($samAccountName)' deleted successfully."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
```

- [ ] **Step 3: `Unlock-User.ps1`**

```powershell
$samAccountName = '{{ samAccountName }}'

try {
    $user = Get-ADUser -Identity $samAccountName -Properties LockedOut -ErrorAction SilentlyContinue
    if (-not $user) {
        Write-Output "User '$($samAccountName)' does not exist."
        exit
    }

    if (-not $user.LockedOut) {
        Write-Output "User '$($samAccountName)' is not locked. Nothing to do."
        exit
    }

    Unlock-ADAccount -Identity $samAccountName
    Write-Output "User '$($samAccountName)' unlocked successfully."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
```

- [ ] **Step 4: `Enable-User.ps1`**

```powershell
$samAccountName = '{{ samAccountName }}'

try {
    $user = Get-ADUser -Identity $samAccountName -Properties Enabled -ErrorAction SilentlyContinue
    if (-not $user) {
        Write-Output "User '$($samAccountName)' does not exist."
        exit
    }

    if ($user.Enabled) {
        Write-Output "User '$($samAccountName)' is already enabled. Nothing to do."
        exit
    }

    Enable-ADAccount -Identity $samAccountName
    Write-Output "User '$($samAccountName)' enabled successfully."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
```

- [ ] **Step 5: `Disable-User.ps1`**

```powershell
$samAccountName = '{{ samAccountName }}'

try {
    $user = Get-ADUser -Identity $samAccountName -Properties Enabled -ErrorAction SilentlyContinue
    if (-not $user) {
        Write-Output "User '$($samAccountName)' does not exist."
        exit
    }

    if (-not $user.Enabled) {
        Write-Output "User '$($samAccountName)' is already disabled. Nothing to do."
        exit
    }

    Disable-ADAccount -Identity $samAccountName
    Write-Output "User '$($samAccountName)' disabled successfully."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
```

- [ ] **Step 6: `Reset-User-Password.ps1`**

```powershell
$samAccountName = '{{ samAccountName }}'
$newPasswordPlain = '{{ newPassword }}'
$newPassword = ConvertTo-SecureString $newPasswordPlain -AsPlainText -Force

try {
    $user = Get-ADUser -Identity $samAccountName -ErrorAction SilentlyContinue
    if (-not $user) {
        Write-Output "User '$($samAccountName)' does not exist."
        exit
    }

    Set-ADAccountPassword -Identity $samAccountName -Reset -NewPassword $newPassword
    Write-Output "Password for user '$($samAccountName)' reset successfully."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
```

- [ ] **Step 7: Verify each script parses** (syntax-only; AD cmdlets need not exist)

```bash
for f in src/v1/powershell_scripts/users/*.ps1; do
  pwsh -NoProfile -Command "
    \$errors = \$null
    [System.Management.Automation.Language.Parser]::ParseFile('$f', [ref]\$null, [ref]\$errors) | Out-Null
    if (\$errors) { Write-Host 'PARSE ERRORS in $f'; \$errors | ForEach-Object { \$_.Message }; exit 1 }
    else { Write-Host 'OK: $f' }
  " || exit 1
done
```

Expected: `OK: ...` for all six.

> The raw template parses as valid PowerShell because every `{{ ... }}` sits
> inside a single-quoted string literal. Step 8 also confirms the *rendered*
> output parses.

- [ ] **Step 8: Verify the rendered output parses** (substitute sample values)

```bash
python3 - <<'PY'
import re, subprocess, glob, sys
samples = {"samAccountName": "test-user", "OU": "OU=Users,DC=example,DC=com",
           "password": "P@ssw0rd123!", "newPassword": "N3wP@ssw0rd!"}
def render(t): return re.sub(r"{{\s*(\w+)\s*}}", lambda m: samples.get(m.group(1), ""), t)
bad = False
for path in glob.glob("src/v1/powershell_scripts/users/*.ps1"):
    rendered = render(open(path, encoding="utf-8-sig").read())
    script = ("$e=$null;"
              "[System.Management.Automation.Language.Parser]::ParseInput(@'\n"
              + rendered + "\n'@,[ref]$null,[ref]$e)|Out-Null;"
              "if($e){$e|%{$_.Message};exit 1}else{'OK'}")
    r = subprocess.run(["pwsh","-NoProfile","-Command",script], capture_output=True, text=True)
    print(path, "->", r.stdout.strip() or r.stderr.strip())
    bad = bad or r.returncode != 0
sys.exit(1 if bad else 0)
PY
```

Expected: `... -> OK` for all six.

- [ ] **Step 9: Commit** — `git add src/v1/powershell_scripts/users && git commit -m "feat(users): add AD lifecycle PowerShell scripts"`

---

## Task 8: Test constants + spec fixtures

**Files:** Create `tests/v1/users/constants.py`, `tests/v1/users/fixtures/specs.py`

- [ ] **Step 1: `tests/v1/users/constants.py`**

```python
TEST_SAM_ACCOUNT_NAME = "test-user"
TEST_OU = "OU=Users,DC=example,DC=com"
TEST_PASSWORD = "TestPassw0rd!"
TEST_NEW_PASSWORD = "NewPassw0rd!"
```

- [ ] **Step 2: `tests/v1/users/fixtures/specs.py`**

```python
import pytest

from src.v1.resources.users.schemas.specs import (
    CreateUserSpecs,
    DeleteUserSpecs,
    DisableUserSpecs,
    EnableUserSpecs,
    ResetUserPasswordSpecs,
    UnlockUserSpecs,
)
from tests.v1.users.constants import (
    TEST_NEW_PASSWORD,
    TEST_OU,
    TEST_PASSWORD,
    TEST_SAM_ACCOUNT_NAME,
)


@pytest.fixture
def valid_create_user_specs():
    return CreateUserSpecs(
        samAccountName=TEST_SAM_ACCOUNT_NAME, OU=TEST_OU, password=TEST_PASSWORD
    )


@pytest.fixture
def invalid_create_user_specs():
    # omits required OU + password → 422 when FastAPI re-validates
    return CreateUserSpecs.model_construct(notSamAccountName="oops")


@pytest.fixture
def valid_delete_user_specs():
    return DeleteUserSpecs(samAccountName=TEST_SAM_ACCOUNT_NAME)


@pytest.fixture
def invalid_delete_user_specs():
    return DeleteUserSpecs.model_construct(notSamAccountName="oops")


@pytest.fixture
def valid_unlock_user_specs():
    return UnlockUserSpecs(samAccountName=TEST_SAM_ACCOUNT_NAME)


@pytest.fixture
def invalid_unlock_user_specs():
    return UnlockUserSpecs.model_construct(notSamAccountName="oops")


@pytest.fixture
def valid_enable_user_specs():
    return EnableUserSpecs(samAccountName=TEST_SAM_ACCOUNT_NAME)


@pytest.fixture
def invalid_enable_user_specs():
    return EnableUserSpecs.model_construct(notSamAccountName="oops")


@pytest.fixture
def valid_disable_user_specs():
    return DisableUserSpecs(samAccountName=TEST_SAM_ACCOUNT_NAME)


@pytest.fixture
def invalid_disable_user_specs():
    return DisableUserSpecs.model_construct(notSamAccountName="oops")


@pytest.fixture
def valid_reset_user_password_specs():
    return ResetUserPasswordSpecs(
        samAccountName=TEST_SAM_ACCOUNT_NAME, newPassword=TEST_NEW_PASSWORD
    )


@pytest.fixture
def invalid_reset_user_password_specs():
    # omits required newPassword → 422
    return ResetUserPasswordSpecs.model_construct(samAccountName=TEST_SAM_ACCOUNT_NAME)
```

- [ ] **Step 3: Verify** — `python3 -m py_compile tests/v1/users/constants.py tests/v1/users/fixtures/specs.py` → exit 0.

- [ ] **Step 4: Commit** — `git add tests/v1/users/constants.py tests/v1/users/fixtures/specs.py && git commit -m "test(users): add constants and spec fixtures"`

---

## Task 9: Request fixtures + conftest

**Files:** Create `tests/v1/users/fixtures/requests.py`, `tests/v1/users/conftest.py`

- [ ] **Step 1: `tests/v1/users/fixtures/requests.py`**

```python
import pytest

from src.v1.resources.users.schemas.requests import (
    CreateUserRequest,
    DeleteUserRequest,
    DisableUserRequest,
    EnableUserRequest,
    ResetUserPasswordRequest,
    UnlockUserRequest,
)


@pytest.fixture
def valid_create_user_request(valid_create_user_specs, valid_metadata):
    return CreateUserRequest(metadata=valid_metadata, spec=valid_create_user_specs)


@pytest.fixture
def invalid_create_user_request(invalid_create_user_specs, valid_metadata):
    return CreateUserRequest(metadata=valid_metadata, spec=invalid_create_user_specs)


@pytest.fixture
def valid_delete_user_request(valid_delete_user_specs, valid_metadata):
    return DeleteUserRequest(metadata=valid_metadata, spec=valid_delete_user_specs)


@pytest.fixture
def invalid_delete_user_request(invalid_delete_user_specs, valid_metadata):
    return DeleteUserRequest(metadata=valid_metadata, spec=invalid_delete_user_specs)


@pytest.fixture
def valid_unlock_user_request(valid_unlock_user_specs, valid_metadata):
    return UnlockUserRequest(metadata=valid_metadata, spec=valid_unlock_user_specs)


@pytest.fixture
def invalid_unlock_user_request(invalid_unlock_user_specs, valid_metadata):
    return UnlockUserRequest(metadata=valid_metadata, spec=invalid_unlock_user_specs)


@pytest.fixture
def valid_enable_user_request(valid_enable_user_specs, valid_metadata):
    return EnableUserRequest(metadata=valid_metadata, spec=valid_enable_user_specs)


@pytest.fixture
def invalid_enable_user_request(invalid_enable_user_specs, valid_metadata):
    return EnableUserRequest(metadata=valid_metadata, spec=invalid_enable_user_specs)


@pytest.fixture
def valid_disable_user_request(valid_disable_user_specs, valid_metadata):
    return DisableUserRequest(metadata=valid_metadata, spec=valid_disable_user_specs)


@pytest.fixture
def invalid_disable_user_request(invalid_disable_user_specs, valid_metadata):
    return DisableUserRequest(metadata=valid_metadata, spec=invalid_disable_user_specs)


@pytest.fixture
def valid_reset_user_password_request(valid_reset_user_password_specs, valid_metadata):
    return ResetUserPasswordRequest(
        metadata=valid_metadata, spec=valid_reset_user_password_specs
    )


@pytest.fixture
def invalid_reset_user_password_request(
    invalid_reset_user_password_specs, valid_metadata
):
    return ResetUserPasswordRequest(
        metadata=valid_metadata, spec=invalid_reset_user_password_specs
    )
```

- [ ] **Step 2: `tests/v1/users/conftest.py`**

```python
from tests.v1.users.fixtures.specs import *
from tests.v1.users.fixtures.requests import *
```

- [ ] **Step 3: Verify** — `python3 -m py_compile tests/v1/users/fixtures/requests.py tests/v1/users/conftest.py` → exit 0.

- [ ] **Step 4: Commit** — `git add tests/v1/users/fixtures/requests.py tests/v1/users/conftest.py && git commit -m "test(users): add request fixtures and conftest"`

---

## Task 10: CRUD tests

**Files:** Create `tests/v1/users/test_users_crud.py`

- [ ] **Step 1: Write the file**

```python
from fastapi.encoders import jsonable_encoder

# Authorization header for the mock API calls
headers = {"Authorization": "Bearer ihatetomergol"}


# ---------------------------------------------------------------- create
def test_valid_create_user_request(client, valid_create_user_request):
    response = client.post(
        url="/api/v1/users/create",
        json=jsonable_encoder(valid_create_user_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_create_user_request(client, invalid_create_user_request):
    response = client.post(
        url="/api/v1/users/create",
        json=jsonable_encoder(invalid_create_user_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------------- delete
def test_valid_delete_user_request(client, valid_delete_user_request):
    response = client.request(
        url="/api/v1/users/delete",
        method="DELETE",
        json=jsonable_encoder(valid_delete_user_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_delete_user_request(client, invalid_delete_user_request):
    response = client.request(
        url="/api/v1/users/delete",
        method="DELETE",
        json=jsonable_encoder(invalid_delete_user_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------------- unlock
def test_valid_unlock_user_request(client, valid_unlock_user_request):
    response = client.post(
        url="/api/v1/users/unlock",
        json=jsonable_encoder(valid_unlock_user_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_unlock_user_request(client, invalid_unlock_user_request):
    response = client.post(
        url="/api/v1/users/unlock",
        json=jsonable_encoder(invalid_unlock_user_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------------- enable
def test_valid_enable_user_request(client, valid_enable_user_request):
    response = client.post(
        url="/api/v1/users/enable",
        json=jsonable_encoder(valid_enable_user_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_enable_user_request(client, invalid_enable_user_request):
    response = client.post(
        url="/api/v1/users/enable",
        json=jsonable_encoder(invalid_enable_user_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------------- disable
def test_valid_disable_user_request(client, valid_disable_user_request):
    response = client.post(
        url="/api/v1/users/disable",
        json=jsonable_encoder(valid_disable_user_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_disable_user_request(client, invalid_disable_user_request):
    response = client.post(
        url="/api/v1/users/disable",
        json=jsonable_encoder(invalid_disable_user_request),
        headers=headers,
    )
    assert response.status_code == 422


# ---------------------------------------------------------- reset-password
def test_valid_reset_user_password_request(client, valid_reset_user_password_request):
    response = client.post(
        url="/api/v1/users/reset-password",
        json=jsonable_encoder(valid_reset_user_password_request),
        headers=headers,
    )
    assert response.status_code == 200


def test_invalid_reset_user_password_request(
    client, invalid_reset_user_password_request
):
    response = client.post(
        url="/api/v1/users/reset-password",
        json=jsonable_encoder(invalid_reset_user_password_request),
        headers=headers,
    )
    assert response.status_code == 422
```

- [ ] **Step 2: Verify (syntax)** — `python3 -m py_compile tests/v1/users/test_users_crud.py` → exit 0.

- [ ] **Step 3: Verify (full suite, MAINTAINER ENV ONLY)**

Run (requires `poetry install` with the private index + a `.env` with PSRP creds + a reachable AD/PSRP host):
```bash
poetry run pytest tests/v1/users -v
```
Expected: `invalid_*` tests PASS offline; `valid_*` tests PASS only against a live AD target.

- [ ] **Step 4: Commit** — `git add tests/v1/users/test_users_crud.py && git commit -m "test(users): add lifecycle CRUD tests"`

---

## Task 11: Final integration verification

- [ ] **Step 1: Compile the whole tree**

```bash
python3 -m py_compile $(find src tests main.py -name '*.py')
```
Expected: no output (exit 0). (Confirms no syntax regressions; the pre-existing
`dhcp/repository.py` error remains but is no longer in the import path.)

- [ ] **Step 2: App-import smoke test (MAINTAINER ENV ONLY)**

```bash
poetry run python -c "from main import app; print([r.path for r in app.routes if '/users' in r.path])"
```
Expected: the six `/api/v1/users/*` paths printed.

- [ ] **Step 3: Final commit if anything outstanding** — `git status` should be clean.

---

## Self-review

**Spec coverage:** create ✔ (Task 7.1 + 2/4/5/6), delete ✔, **unlock ✔ (primary)**,
enable ✔, disable ✔, reset-password ✔; `samAccountName` max-length 20 ✔ (Task 2);
OU-as-full-DN ✔ (Create-User.ps1 uses `-Path $OU` directly); `main.py` blockers
neutralised ✔ (Task 0); tests mirror `svc_users` ✔ (Tasks 8–10); verification
limits documented ✔.

**Placeholder scan:** none — every step has concrete code/commands.

**Type consistency:** spec class names, request class names, `UserRepository`/
`UserService` method names (`createUser`, `deleteUser`, `unlockUser`,
`enableUser`, `disableUser`, `resetUserPassword`), script filenames, and fixture
names are identical across Tasks 2–10. Endpoint paths (`/create`, `/delete`,
`/unlock`, `/enable`, `/disable`, `/reset-password`) match between router (Task 6)
and tests (Task 10).
