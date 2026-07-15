[CmdletBinding(SupportsShouldProcess = $true)]
param (
    [string]$ScopeId = '{{ ScopeId }}',
    [string]$OptionId = '{{ OptionId }}',
    [string]$DhcpServer = '{{ DhcpServer }}'
)

try {
    if (-not (Get-Module -ListAvailable -Name DhcpServer)) {
        throw "Required module 'DhcpServer' not found. Install RSAT: DHCP Server Tools."
    }
    Import-Module DhcpServer -ErrorAction Stop

    $getParams = @{ ComputerName = $DhcpServer; OptionId = [int]$OptionId }
    if ($ScopeId -ne '') { $getParams['ScopeId'] = $ScopeId }

    $existing = Get-DhcpServerv4OptionValue @getParams -ErrorAction SilentlyContinue
    if (-not $existing) {
        Write-Output "Option $OptionId is not configured. Nothing to remove."
        return
    }

    $rmParams = @{ ComputerName = $DhcpServer; OptionId = [int]$OptionId }
    if ($ScopeId -ne '') { $rmParams['ScopeId'] = $ScopeId }
    Remove-DhcpServerv4OptionValue @rmParams -Confirm:$false -ErrorAction Stop

    if ($ScopeId -ne '') { $level = "scope $ScopeId" } else { $level = "server $DhcpServer" }
    Write-Output "Removed DHCP option $OptionId at $level."
} catch {
    Write-Output $_.Exception.Message
    throw
}
