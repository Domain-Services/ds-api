[CmdletBinding(SupportsShouldProcess = $true)]
param (
    [string]$IPAddress = '{{ IPAddress }}',
    [string]$DhcpServer = '{{ DhcpServer }}',
    [string]$ClientId = '{{ ClientId }}',
    [string]$Name = '{{ Name }}',
    [string]$Description = '{{ Description }}',
    [string]$Type = '{{ Type }}'
)

try {
    if (-not (Get-Module -ListAvailable -Name DhcpServer)) {
        throw "Required module 'DhcpServer' not found. Install RSAT: DHCP Server Tools."
    }
    Import-Module DhcpServer -ErrorAction Stop

    $existing = Get-DhcpServerv4Reservation -ComputerName $DhcpServer -IPAddress $IPAddress -ErrorAction SilentlyContinue
    if (-not $existing) {
        throw "Reservation '$IPAddress' does not exist on server $DhcpServer."
    }

    $params = @{ ComputerName = $DhcpServer; IPAddress = $IPAddress }
    if ($ClientId -ne '') { $params['ClientId'] = $ClientId }
    if ($Name -ne '') { $params['Name'] = $Name }
    if ($Description -ne '') { $params['Description'] = $Description }
    if ($Type -ne '') { $params['Type'] = $Type }

    Set-DhcpServerv4Reservation @params -ErrorAction Stop
    Write-Output "Updated reservation '$IPAddress' on server $DhcpServer."
} catch {
    Write-Output $_.Exception.Message
    throw
}
