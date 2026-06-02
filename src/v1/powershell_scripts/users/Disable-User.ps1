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
