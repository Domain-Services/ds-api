$samAccountName = '{{ samAccountName }}'

try {
    $user = Get-ADUser -Identity $samAccountName -Properties LockedOut -ErrorAction SilentlyContinue
    if (-not $user) {
        Write-Output "User '$($samAccountName)' does not exist."
        exit
    }

    if (-not $user.LockedOut) {
        Write-Output "User '$($samAccountName)' is not locked. Nothing to do."
        exit
    }

    Unlock-ADAccount -Identity $samAccountName
    Write-Output "User '$($samAccountName)' unlocked successfully."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
