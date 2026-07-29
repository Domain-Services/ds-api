$ou = '{{ ou }}'
$description = '{{ description }}'
$managedBy = '{{ managedBy }}'

try {
    $target = Get-ADOrganizationalUnit -Identity $ou -ErrorAction SilentlyContinue
    if (-not $target) {
        throw "OU '$($ou)' does not exist."
    }

    $params = @{ Identity = $ou }
    if ($description -ne '') {
        $params['Description'] = $description
    }
    if ($managedBy -ne '') {
        $params['ManagedBy'] = $managedBy
    }

    Set-ADOrganizationalUnit @params
    Write-Output "Updated properties on OU '$($ou)'."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
