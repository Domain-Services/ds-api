[CmdletBinding(SupportsShouldProcess = $true)]
param (
    [string]$ScopeId = '{{ ScopeId }}',
    [string]$DhcpServer = '{{ DhcpServer }}',
    [string]$DnsServers = '{{ DnsServers }}',
    [string]$Router = '{{ Router }}',
    [string]$DnsDomain = '{{ DnsDomain }}',
    [string]$WinsServers = '{{ WinsServers }}',
    [string]$OptionId = '{{ OptionId }}',
    [string]$Value = '{{ Value }}'
)

try {
    if (-not (Get-Module -ListAvailable -Name DhcpServer)) {
        throw "Required module 'DhcpServer' not found. Install RSAT: DHCP Server Tools."
    }
    Import-Module DhcpServer -ErrorAction Stop

    $params = @{ ComputerName = $DhcpServer }
    # -ScopeId present => scope level; absent => server level. The API keeps these on
    # separate routes so a missing ScopeId can never be an accidental server-wide write.
    if ($ScopeId -ne '') { $params['ScopeId'] = $ScopeId }

    if ($OptionId -ne '') {
        # generic: any option by numeric id
        $params['OptionId'] = [int]$OptionId
        $params['Value'] = ($Value -split ',')
    } else {
        # named convenience options
        if ($DnsServers -ne '') {
            # -Force skips DNS-server reachability validation (required on a closed network)
            $params['DnsServer'] = ($DnsServers -split ',')
            $params['Force'] = $true
        }
        if ($Router -ne '') { $params['Router'] = $Router }
        if ($DnsDomain -ne '') { $params['DnsDomain'] = $DnsDomain }
        if ($WinsServers -ne '') { $params['WinsServer'] = ($WinsServers -split ',') }
    }

    Set-DhcpServerv4OptionValue @params -ErrorAction Stop
    if ($ScopeId -ne '') { $level = "scope $ScopeId" } else { $level = "server $DhcpServer" }
    Write-Output "Set DHCP option(s) at $level."
} catch {
    Write-Output $_.Exception.Message
    throw
}
