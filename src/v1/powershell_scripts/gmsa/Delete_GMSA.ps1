$accountName = '{{ accountName }}'

try {
    $gmsa = Get-ADServiceAccount -Filter "Name -eq '$accountName'"

    if ($gmsa) {
        Remove-ADServiceAccount -Identity $accountName -Confirm:$false
        Write-Output "GMSA $($accountName) deleted successfuly"
    }
    else {
        Write-Output "The gmsa object does not exist"
}
} 

catch {
        $exception = $_

        Write-Output $exception
        throw $exception
    }