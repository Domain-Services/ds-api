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

    New-ADOrganizationalUnit @params

    $ouDN = "OU=$($name),$($path)"
    $null = Get-ADOrganizationalUnit -Identity $ouDN -ErrorAction Stop
    Write-Output "Successfully created OU '$($ouDN)'."
}
catch {
    $exception = $_
    Write-Output $exception
    throw $exception
}
