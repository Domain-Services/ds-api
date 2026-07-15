$ou = '{{ ou }}'
$principal = '{{ principal }}'
$task = '{{ task }}'

try {
    $null = Get-ADObject -Identity $ou -ErrorAction Stop

    # Extended rights (e.g. Reset Password) are referenced by their well-known
    # rightsGuid rather than a display name, which is locale-dependent on the DC.
    switch ($task) {
        'reset-user-passwords' {
            & dsacls $ou '/I:S' '/G' "$($principal):CA;{00299570-246d-11d0-a768-00aa006e0529};user"
        }
        'create-delete-users' {
            & dsacls $ou '/I:T' '/G' "$($principal):CCDC;user"
        }
        'create-delete-groups' {
            & dsacls $ou '/I:T' '/G' "$($principal):CCDC;group"
        }
        'create-delete-computers' {
            & dsacls $ou '/I:T' '/G' "$($principal):CCDC;computer"
        }
        'manage-group-membership' {
            & dsacls $ou '/I:S' '/G' "$($principal):WP;member;group"
        }
        'link-gpo' {
            & dsacls $ou '/G' "$($principal):WP;gPLink" '/G' "$($principal):WP;gPOptions"
        }
        'full-control' {
            & dsacls $ou '/I:T' '/G' "$($principal):GA"
        }
        default {
            throw "Unknown delegation task '$($task)'."
        }
    }

    # dsacls reports failure via a non-zero exit code, NOT the PowerShell error
    # stream — so hadErrors would stay false and a failed delegation would look
    # like a 200. Convert it into a real exception.
    if ($LASTEXITCODE -ne 0) {
        throw "dsacls failed (exit $($LASTEXITCODE)) delegating '$($task)' to '$($principal)' on '$($ou)'."
    }

    Write-Output "Delegated '$($task)' to '$($principal)' on OU '$($ou)'."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
