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
        Write-Output "Exclusion range $StartRange-$EndRange does not exist in scope $ScopeId. Nothing to remove."
        return
    }

    Remove-DhcpServerv4ExclusionRange -ComputerName $DhcpServer -ScopeId $ScopeId `
        -StartRange $StartRange -EndRange $EndRange -Confirm:$false -ErrorAction Stop
    Write-Output "Removed exclusion range $StartRange-$EndRange from scope $ScopeId on server $DhcpServer."
} catch {
    Write-Output $_.Exception.Message
    throw
}
