$ou = '{{ ou }}'
$principal = '{{ principal }}'
$rights = '{{ rights }}'
$accessControlType = '{{ accessControlType }}'
$objectType = '{{ objectType }}'
$inheritanceType = '{{ inheritanceType }}'
$inheritedObjectType = '{{ inheritedObjectType }}'

try {
    Import-Module ActiveDirectory -ErrorAction Stop

    $null = Get-ADObject -Identity $ou -ErrorAction Stop

    # Resolve the principal (DOMAIN\name or name) to a SecurityIdentifier.
    $ntAccount = New-Object System.Security.Principal.NTAccount($principal)
    $sid = $ntAccount.Translate([System.Security.Principal.SecurityIdentifier])

    $adRights = [System.DirectoryServices.ActiveDirectoryRights]$rights
    $acType = [System.Security.AccessControl.AccessControlType]$accessControlType
    $inherit = [System.DirectoryServices.ActiveDirectorySecurityInheritance]$inheritanceType

    # Pick the ActiveDirectoryAccessRule overload matching which optional GUIDs
    # (objectType / inheritedObjectType) the caller supplied.
    if ($objectType -ne '' -and $inheritedObjectType -ne '') {
        $rule = New-Object System.DirectoryServices.ActiveDirectoryAccessRule($sid, $adRights, $acType, ([Guid]$objectType), $inherit, ([Guid]$inheritedObjectType))
    }
    elseif ($objectType -ne '') {
        $rule = New-Object System.DirectoryServices.ActiveDirectoryAccessRule($sid, $adRights, $acType, ([Guid]$objectType), $inherit)
    }
    elseif ($inheritedObjectType -ne '') {
        # inheritedObjectType alone scopes an inheriting ACE to one descendant
        # class; without this branch it would fall through and be silently dropped,
        # over-granting to ALL descendant classes.
        $rule = New-Object System.DirectoryServices.ActiveDirectoryAccessRule($sid, $adRights, $acType, $inherit, ([Guid]$inheritedObjectType))
    }
    else {
        $rule = New-Object System.DirectoryServices.ActiveDirectoryAccessRule($sid, $adRights, $acType, $inherit)
    }

    $aclPath = "AD:\$ou"
    $acl = Get-Acl -Path $aclPath
    $acl.AddAccessRule($rule)
    Set-Acl -Path $aclPath -AclObject $acl

    Write-Output "Applied $($acType) $($rights) ACE for '$($principal)' on OU '$($ou)'."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
