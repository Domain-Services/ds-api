$ou = '{{ ou }}'
$description = '{{ description }}'
$managedBy = '{{ managedBy }}'

try {
    $target = Get-ADOrganizationalUnit -Identity $ou -ErrorAction SilentlyContinue
    if (-not $target) {
        Write-Output "OU '$($ou)' does not exist."
        exit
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
