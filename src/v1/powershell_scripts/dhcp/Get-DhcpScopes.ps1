[CmdletBinding()]
param (
    [string]$DhcpServer = '{{ DhcpServer }}'
)

try {
    if (-not (Get-Module -ListAvailable -Name DhcpServer)) {
        throw "Required module 'DhcpServer' not found. Install RSAT: DHCP Server Tools."
    }
    Import-Module DhcpServer -ErrorAction Stop

    $scopes = Get-DhcpServerv4Scope -ComputerName $DhcpServer -ErrorAction Stop |
        Select-Object `
            @{N = 'ScopeId'; E = { $_.ScopeId.IPAddressToString } }, `
            Name, `
            @{N = 'StartRange'; E = { $_.StartRange.IPAddressToString } }, `
            @{N = 'EndRange'; E = { $_.EndRange.IPAddressToString } }, `
            @{N = 'SubnetMask'; E = { $_.SubnetMask.IPAddressToString } }, `
            State, `
            @{N = 'LeaseDuration'; E = { $_.LeaseDuration.ToString() } }

    @($scopes) | ConvertTo-Json -Depth 4
} catch {
    Write-Output $_.Exception.Message
    throw
}
