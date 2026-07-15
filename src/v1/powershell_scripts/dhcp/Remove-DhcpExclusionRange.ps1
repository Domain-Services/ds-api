[CmdletBinding(SupportsShouldProcess = $true)]
param (
    [string]$ScopeId = '{{ ScopeId }}',
    [string]$StartRange = '{{ StartRange }}',
    [string]$EndRange = '{{ EndRange }}',
    [string]$DhcpServer = '{{ DhcpServer }}'
)

try {
    if (-not (Get-Module -ListAvailable -Name DhcpServer)) {
        throw "Required module 'DhcpServer' not found. Install RSAT: DHCP Server Tools."
    }
    Import-Module DhcpServer -ErrorAction Stop

    $existing = Get-DhcpServerv4ExclusionRange -ComputerName $DhcpServer -ScopeId $ScopeId -ErrorAction SilentlyContinue |
        Where-Object { $_.StartRange.IPAddressToString -eq $StartRange -and $_.EndRange.IPAddressToString -eq $EndRange }
    if (-not $existing) {
        # Throw (like Delete-DhcpScope) rather than a benign 200: a SilentlyContinue probe
        # cannot distinguish 'absent' from 'server unreachable / access denied'.
        throw "Exclusion range $StartRange-$EndRange does not exist in scope $ScopeId (or could not be queried)."
    }

    Remove-DhcpServerv4ExclusionRange -ComputerName $DhcpServer -ScopeId $ScopeId `
        -StartRange $StartRange -EndRange $EndRange -Confirm:$false -ErrorAction Stop
    Write-Output "Removed exclusion range $StartRange-$EndRange from scope $ScopeId on server $DhcpServer."
} catch {
    Write-Output $_.Exception.Message
    throw
}
