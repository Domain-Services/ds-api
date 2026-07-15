$name = '{{ name }}'
$path = '{{ path }}'
$description = '{{ description }}'
# ponytail: bool marshaled as str ("True"/"False"); template layer only handles strings.
$protected = '{{ protected }}' -eq 'True'

try {
    try {
        $null = Get-ADObject -Identity $path -ErrorAction Stop
    }
    catch {
        Write-Output "The parent path '$($path)' does not exist. OU not created."
        exit
    }

    if (Get-ADOrganizationalUnit -Filter "Name -eq '$name'" -SearchBase $path -SearchScope OneLevel -ErrorAction SilentlyContinue) {
        Write-Output "An OU named '$($name)' already exists under '$($path)'. OU not created."
        exit
    }

    $params = @{
        Name                            = $name
        Path                            = $path
        ProtectedFromAccidentalDeletion = $protected
    }
    if ($description -ne '') {
        $params['Description'] = $description
    }

    # -PassThru returns the created object so we report AD's actual DistinguishedName
    # rather than reconstructing "OU=$name,$path" (which would mismatch any AD-side
    # normalisation). New-ADOrganizationalUnit throws on failure -> caught -> 502.
    $created = New-ADOrganizationalUnit @params -PassThru
    Write-Output "Successfully created OU '$($created.DistinguishedName)'."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
