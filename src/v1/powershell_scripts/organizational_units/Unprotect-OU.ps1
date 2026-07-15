$ou = '{{ ou }}'

try {
    $target = Get-ADOrganizationalUnit -Identity $ou -ErrorAction SilentlyContinue
    if (-not $target) {
        Write-Output "OU '$($ou)' does not exist."
        exit
    }

    Set-ADOrganizationalUnit -Identity $ou -ProtectedFromAccidentalDeletion $false
    Write-Output "OU '$($ou)' is no longer protected from accidental deletion."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
