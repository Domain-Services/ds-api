$samAccountName = '{{ samAccountName }}'
$newPasswordPlain = '{{ newPassword }}'
$newPassword = ConvertTo-SecureString $newPasswordPlain -AsPlainText -Force

try {
    $user = Get-ADUser -Identity $samAccountName -ErrorAction SilentlyContinue
    if (-not $user) {
        Write-Output "User '$($samAccountName)' does not exist."
        exit
    }

    Set-ADAccountPassword -Identity $samAccountName -Reset -NewPassword $newPassword
    Write-Output "Password for user '$($samAccountName)' reset successfully."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
