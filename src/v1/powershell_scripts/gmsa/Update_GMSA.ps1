$accountName = read-host
$allowedPrincipals = read-host

$gmsa = Get-ADServiceAccount -Identity $accountName -ErrorAction SilentlyContinue

if ($gmsa) {
    $currentPrincipals = Get-ADServiceAccount -Identity $accountName -Properties PrincipalsAllowedToRetrieveManagedPassword
    Write-Host $currentPrincipals
    $updatedPrincipals = $currentPrincipals.PrincipalsAllowedToRetrieveManagedPassword + $allowedPrincipals

    try {
        Set-ADServiceAccount -Identity $accountName -PrincipalsAllowedToRetrieveManagedPassword $updatePrincipals
        Write-Output "GMSA $($accountName) updated successfuly with following allowed principals: $($updatePrincipals)"
    }
    catch {
        Write-Output $_
        throw $_
    }
}

