$ou = '{{ ou }}'

try {
    $target = Get-ADOrganizationalUnit -Identity $ou -ErrorAction SilentlyContinue
    if (-not $target) {
        throw "OU '$($ou)' does not exist."
    }

    Set-ADOrganizationalUnit -Identity $ou -ProtectedFromAccidentalDeletion $true
    Write-Output "OU '$($ou)' is now protected from accidental deletion."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
