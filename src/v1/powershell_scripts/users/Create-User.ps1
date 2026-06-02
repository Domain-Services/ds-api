$samAccountName = '{{ samAccountName }}'
$OU = '{{ OU }}'
$passwordPlain = '{{ password }}'
$password = ConvertTo-SecureString $passwordPlain -AsPlainText -Force

try {
    if (Get-ADUser -Filter { SamAccountName -eq $samAccountName } -ErrorAction SilentlyContinue) {
        Write-Output "The account '$($samAccountName)' already exists. User not created."
        exit
    }

    try {
        $null = Get-ADOrganizationalUnit -Identity $OU -ErrorAction Stop
    }
    catch {
        Write-Output "The OU '$($OU)' does not exist. User not created."
        exit
    }

    New-ADUser `
        -SamAccountName $samAccountName `
        -Name $samAccountName `
        -Path $OU `
        -AccountPassword $password `
        -Enabled $true

    $null = Get-ADUser -Identity $samAccountName -ErrorAction Stop
    Write-Output "Successfully created user '$($samAccountName)' in OU '$($OU)'."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
