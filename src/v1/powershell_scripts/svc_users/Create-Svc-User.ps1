whoami
(Get-ADDomain).DNSRoot
$accountNamePlain = '{{ accountName }}'
$accountName= "svc-dev-$($accountNamePlain)"
$OUPlain = '{{ OU }}'
$OU = "OU=$($OUPlain),OU=Service Accounts,OU=_Management,$((Get-ADDomain).DistinguishedName)"
$description = '{{ description }}'
$passwordPlain ='{{ password }}'
$password = ConvertTo-SecureString $passwordPlain -AsPlainText -Force
$default= "DEV_Service_Accounts"

try {
    #Check if account name exists
    if (Get-ADUser -Filter { SamAccountName -eq $accountName } -ErrorAction SilentlyContinue) {
         Write-Output "the acount name '$($accountName)' already exists. user not created"
                exit
    }

    #Check if ou exists
    $ouObjectExists = Get-ADOrganizationalUnit -Filter * | Where-Object { $_.DistinguishedName -eq $OU}

    if (-not $ouObjectExists) {
         Write-Output "the OU '$($OUPlain)' does not exists. user not created"
                exit
    }

    #check if groups exists
    $missingGroups=@()
    ForEach ($group in $groups) {
            try {
                $adGroup = Get-ADGroup -Identity $group -ErrorAction SilentlyContinue
            } catch {
                $missingGroups += $group
            }
        }

    if ($missingGroups.Count -gt 0){
         Write-Output "The following groups does not exists: $($missingGroups -join ', ')user not created"
            exit
    }

        if (
        $passwordPlain.Length -lt 14 -or
        $passwordPlain -notmatch '[A-Z]' -or
        $passwordPlain -notmatch '[a-z]' -or
        $passwordPlain -notmatch '\d' 
        ){
          Write-Output "the password not in standart. user not created"
                exit           
        }

    #Create User
    try {
        New-ADUser `
        -SamAccountName $accountName `
        -Name $accountName `
        -Path $OU `
        -Enabled $true `
        -AccountPassword $password `
        -PasswordNeverExpires $isPasswordNeverExpires `
        -CannotChangePassword $true
    }
    catch{
         Write-Output "user create failed"
    }

    #add user to groups
     Add-ADGroupMember -Identity $default -Members $accountName

    ForEach ($group in $groups) {
        Add-ADGroupMember -Identity $group -Members $accountName
    }
    try{
        Get-ADUser -Identity $accountName -ErrorAction Stop
        Write-Output "successfully created svc user '$($accountName)' in OU '$($OU)'" # TODO: Check here
    }
        catch{
         Write-Output "user create failed"
    }
}

catch {
    $exception = $_
        Write-Output $exception
    throw $exception
}

