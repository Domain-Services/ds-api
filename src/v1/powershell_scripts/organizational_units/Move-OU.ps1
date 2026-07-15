$ou = '{{ ou }}'
$targetPath = '{{ targetPath }}'

try {
    $target = Get-ADOrganizationalUnit -Identity $ou -ErrorAction SilentlyContinue
    if (-not $target) {
        Write-Output "OU '$($ou)' does not exist."
        exit
    }

    try {
        $null = Get-ADObject -Identity $targetPath -ErrorAction Stop
    }
    catch {
        Write-Output "The target path '$($targetPath)' does not exist. OU not moved."
        exit
    }

    # A protected OU cannot be moved (ProtectedFromAccidentalDeletion denies the
    # parent's Delete Child right). We deliberately do NOT silently toggle it — the
    # AD error surfaces as a 502 and the caller is expected to /unprotect first.
    Move-ADObject -Identity $ou -TargetPath $targetPath
    Write-Output "OU '$($ou)' moved to '$($targetPath)'."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
