$accountName = '{{ accountName }}'
$accountDescription = '{{ accountDescription }}'
$allowedPrincipals = '{{ allowedPrincipals }}'
$domain = '{{ domain }}'
$OUPath = '{{ OUPath }}'

$GMSA_BASE_OU = "OU=Group Managed Service Accounts,OU=_Management,$((Get-ADDomain).DistinguishedName)"

$accountOU = "OU=$($OUPath)," + $GMSA_BASE_OU

$logPreffix = "accountName- $($accountName), allowedPrincipals- $($allowedPrincipals), description- $($accountDescription), accountOU- $($accountOU)"

try {
    $computers_arr = $allowedPrincipals -split ',' | ForEach-Object {
        Get-ADComputer $_
    }
    New-ADServiceAccount -Name $accountName -DNSHostName $accountName -PrincipalsAllowedToRetrieveManagedPassword $computers_arr -Path $accountOU -Description $accountDescription -Verbose -Server $domain   
    Write-Output "GMSA create succeeded with following parameters: $($logPreffix)"

}
catch {
    Write-Output "Failed to Create GMSA  error: $($_) with the Following Parameters: $($logPreffix)"
    throw $_
}
