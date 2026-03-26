$computerName = '{{ computerName }}'
$OU = '{{ OU }}'

try {
    $comp2delete = Get-ADComputer -Filter { Name -eq $computerName }

    if ($null -eq $comp2delete) {
        Write-Output "The computer object does not exist"
    }
    elseif ($comp2delete.DistinguishedName -eq "CN=$($computerName),$($OU)") {
        Remove-ADComputer -Identity $comp2delete -Confirm:$false
        Write-Output "Removed computer object '$($computerName)' from OU '$($OU)'"
    }
    else {
        throw "The computer object '$($computerName)' exist in a different OU: '$($comp2delete.DistinguishedName)'"
    }
}
catch {
    $exception = $_

    Write-Output $exception
    throw $exception
}