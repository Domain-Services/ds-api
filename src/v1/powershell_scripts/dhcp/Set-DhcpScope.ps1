[CmdletBinding(SupportsShouldProcess = $true)]
param (
    [string]$ScopeId = '{{ ScopeId }}',
    [string]$DhcpServer = '{{ DhcpServer }}',
    [string]$Name = '{{ Name }}',
    [string]$Description = '{{ Description }}',
    [string]$LeaseDurationDays = '{{ LeaseDurationDays }}',
    [string]$State = '{{ State }}'
)

try {
    if (-not (Get-Module -ListAvailable -Name DhcpServer)) {
        throw "Required module 'DhcpServer' not found. Install RSAT: DHCP Server Tools."
    }
    Import-Module DhcpServer -ErrorAction Stop

    $existing = Get-DhcpServerv4Scope -ComputerName $DhcpServer -ScopeId $ScopeId -ErrorAction SilentlyContinue
    if (-not $existing) {
        throw "Scope '$ScopeId' does not exist on server $DhcpServer."
    }

    $params = @{ ComputerName = $DhcpServer; ScopeId = $ScopeId }
    if ($Name -ne '') { $params['Name'] = $Name }
    if ($Description -ne '') { $params['Description'] = $Description }
    if ($LeaseDurationDays -ne '') { $params['LeaseDuration'] = (New-TimeSpan -Days ([int]$LeaseDurationDays)) }
    if ($State -ne '') { $params['State'] = $State }

    Set-DhcpServerv4Scope @params -ErrorAction Stop
    Write-Output "Updated scope '$ScopeId' on server $DhcpServer."
} catch {
    Write-Output $_.Exception.Message
    throw
}
