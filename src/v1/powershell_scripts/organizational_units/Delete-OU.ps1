$ou = '{{ ou }}'
# ponytail: bool marshaled as str ("True"/"False"); template layer only handles strings.
$recursive = '{{ recursive }}' -eq 'True'

try {
    $target = Get-ADOrganizationalUnit -Identity $ou -Properties ProtectedFromAccidentalDeletion -ErrorAction SilentlyContinue
    if (-not $target) {
        Write-Output "OU '$($ou)' does not exist."
        exit
    }

    $children = Get-ADObject -SearchBase $ou -SearchScope OneLevel -Filter * -ErrorAction SilentlyContinue
    $hasChildren = @($children).Count -gt 0

    if (-not $recursive) {
        if ($target.ProtectedFromAccidentalDeletion) {
            throw "OU '$($ou)' is protected from accidental deletion. Pass recursive=true to force, or call /unprotect first."
        }
        if ($hasChildren) {
            throw "OU '$($ou)' is not empty. Pass recursive=true to delete it and its contents."
        }
        Remove-ADOrganizationalUnit -Identity $ou -Confirm:$false
        Write-Output "OU '$($ou)' deleted successfully."
        exit
    }

    # recursive: clear ProtectedFromAccidentalDeletion on the OU and every descendant
    # (the flag is a synthetic ACL property, not a filterable attribute — so clear it
    # unconditionally on all objects; it is idempotent on unprotected ones), then remove.
    # -ErrorAction Stop on the clear is critical: if clearing protection on any
    # descendant fails, abort (terminating -> caught -> 502) BEFORE the destructive
    # Remove runs, rather than half-stripping protection and then force-deleting.
    Get-ADObject -SearchBase $ou -SearchScope Subtree -Filter * -ErrorAction Stop |
        Set-ADObject -ProtectedFromAccidentalDeletion $false -ErrorAction Stop
    Remove-ADOrganizationalUnit -Identity $ou -Recursive -Confirm:$false
    Write-Output "OU '$($ou)' and its contents deleted successfully."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
