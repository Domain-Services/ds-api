$accountName = '{{ accountName }}'

try {

    #Check if user exists
        try {
            $user = Get-ADUser -Identity $accountName -ErrorAction SilentlyContinue
        } catch {
            Write-Output "User '$($accountName)' does not exist. try again"
            exit
        }

    #delete user
    Remove-ADUser -Identity $accountName -Confirm:$false
    Write-Output "User '$($accountName)'deleted successfully"
}

catch {
    $exception = $_
        Write-Output $exception
    throw $exception
}