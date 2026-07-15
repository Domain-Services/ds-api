[CmdletBinding()]
param (
    [string]$DhcpServer = '{{ DhcpServer }}',
    [string]$ScopeId = '{{ ScopeId }}'
)

try {
    if (-not (Get-Module -ListAvailable -Name DhcpServer)) {
        throw "Required module 'DhcpServer' not found. Install RSAT: DHCP Server Tools."
    }
    Import-Module DhcpServer -ErrorAction Stop

    $reservations = Get-DhcpServerv4Reservation -ComputerName $DhcpServer -ScopeId $ScopeId -ErrorAction Stop |
        Select-Object `
            @{N = 'ScopeId'; E = { $_.ScopeId.IPAddressToString } }, `
            @{N = 'IPAddress'; E = { $_.IPAddress.IPAddressToString } }, `
            ClientId, Name, Description, Type

    @($reservations) | ConvertTo-Json -Depth 4
} catch {
    Write-Output $_.Exception.Message
    throw
}
