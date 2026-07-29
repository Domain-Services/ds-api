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

    $getParams = @{ ComputerName = $DhcpServer }
    # -ScopeId present => scope-level options; absent => server-level defaults.
    if ($ScopeId -ne '') { $getParams['ScopeId'] = $ScopeId }

    $options = Get-DhcpServerv4OptionValue @getParams -ErrorAction Stop |
        Select-Object `
            OptionId, `
            Name, `
            @{N = 'Value'; E = { @($_.Value | ForEach-Object { "$_" }) } }, `
            @{N = 'ScopeId'; E = { $ScopeId } }

    @($options) | ConvertTo-Json -Depth 4
} catch {
    Write-Output $_.Exception.Message
    throw
}
