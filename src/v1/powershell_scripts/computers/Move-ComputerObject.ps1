$computerName = '{{ computerName }}'
$srcOU = '{{ srcOU }}'
$dstOU = '{{ dstOU }}'

try {
    $comp2move = Get-ADComputer -Filter { Name -eq $computerName }

    if ($comp2move.DistinguishedName -eq "CN=$($computerName),$($dstOU)") {
        Write-Output "The computer object '$($computerName)' is already in the OU '$($dstOU)'"
    }
    elseif ($comp2move.DistinguishedName -eq "CN=$($computerName),$($srcOU)") {
        Move-ADObject -Identity $comp2move.DistinguishedName -TargetPath $dstOU
        Write-Output "Moved computer object '$($computerName)' from OU '$($srcOU)' to OU '$($dstOU)'"
    }
    elseif ($null -ne $comp2move) {
        throw "The computer object exists in an OU different than the source OU: '$($comp2delete.DistinguishedName)'"
    }
    else {
        throw "The computer object does not exist"
    }
}
catch {
    $exception = $_

    Write-Output $exception
    throw $exception
}