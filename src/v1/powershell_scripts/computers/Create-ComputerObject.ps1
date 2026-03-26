$computerName = '{{ computerName }}'
$OU = '{{ OU }}'

try {
    New-ADComputer -Name $computerName -Path $OU
    Write-Output "created computer object '$($computerName)' in OU '$($OU)'"
}
catch {
    $exception = $_

    if ($exception.CategoryInfo.Category -eq "ResourceExists") {
        $isCompInOU = $null -ne (Get-ADComputer -Filter { Name -eq $computerName } -SearchBase $OU -ErrorAction SilentlyContinue)

        if ($isCompInOU) {
            Write-Output "the computer object '$($computerName)' already exists in '$($OU)'"
            exit
        }
    }

    Write-Output $exception
    throw $exception
}