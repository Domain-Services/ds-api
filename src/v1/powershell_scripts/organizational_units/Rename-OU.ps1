$ou = '{{ ou }}'
$newName = '{{ newName }}'

try {
    $target = Get-ADOrganizationalUnit -Identity $ou -ErrorAction SilentlyContinue
    if (-not $target) {
        # Can't rename a missing OU — surface it as an error (502), not a benign 200.
        throw "OU '$($ou)' does not exist."
    }

    Rename-ADObject -Identity $ou -NewName $newName
    Write-Output "OU '$($ou)' renamed to '$($newName)'."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
