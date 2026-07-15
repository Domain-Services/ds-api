$ou = '{{ ou }}'
$newName = '{{ newName }}'

try {
    $target = Get-ADOrganizationalUnit -Identity $ou -ErrorAction SilentlyContinue
    if (-not $target) {
        Write-Output "OU '$($ou)' does not exist."
        exit
    }

    Rename-ADObject -Identity $ou -NewName $newName
    Write-Output "OU '$($ou)' renamed to '$($newName)'."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
