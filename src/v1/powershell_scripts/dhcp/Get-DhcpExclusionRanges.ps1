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

    $exclusions = Get-DhcpServerv4ExclusionRange -ComputerName $DhcpServer -ScopeId $ScopeId -ErrorAction Stop |
        Select-Object `
            @{N = 'ScopeId'; E = { $ScopeId } }, `
            @{N = 'StartRange'; E = { $_.StartRange.IPAddressToString } }, `
            @{N = 'EndRange'; E = { $_.EndRange.IPAddressToString } }

    @($exclusions) | ConvertTo-Json -Depth 4
} catch {
    Write-Output $_.Exception.Message
    throw
}
