$samAccountName = '{{ samAccountName }}'

try {
    $user = Get-ADUser -Identity $samAccountName -Properties Enabled -ErrorAction SilentlyContinue
    if (-not $user) {
        Write-Output "User '$($samAccountName)' does not exist."
        exit
    }

    if ($user.Enabled) {
        Write-Output "User '$($samAccountName)' is already enabled. Nothing to do."
        exit
    }

    Enable-ADAccount -Identity $samAccountName
    Write-Output "User '$($samAccountName)' enabled successfully."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
