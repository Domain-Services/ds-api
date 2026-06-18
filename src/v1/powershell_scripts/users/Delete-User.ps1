$samAccountName = '{{ samAccountName }}'

try {
    $user = Get-ADUser -Identity $samAccountName -ErrorAction SilentlyContinue
    if (-not $user) {
        Write-Output "User '$($samAccountName)' does not exist."
        exit
    }

    Remove-ADUser -Identity $samAccountName -Confirm:$false
    Write-Output "User '$($samAccountName)' deleted successfully."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
