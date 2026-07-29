$ou = '{{ ou }}'
$principal = '{{ principal }}'

try {
    $null = Get-ADObject -Identity $ou -ErrorAction Stop

    # /R removes every ACE for the principal from the OU's ACL.
    & dsacls $ou '/R' $principal

    # dsacls signals failure via exit code, not the PowerShell error stream.
    if ($LASTEXITCODE -ne 0) {
        throw "dsacls failed (exit $($LASTEXITCODE)) revoking permissions for '$($principal)' on '$($ou)'."
    }

    Write-Output "Revoked all delegated permissions for '$($principal)' on OU '$($ou)'."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
