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
    if ($existing) {
        Write-Output "Exclusion range $StartRange-$EndRange already exists in scope $ScopeId."
        return
    }

    Add-DhcpServerv4ExclusionRange -ComputerName $DhcpServer -ScopeId $ScopeId `
        -StartRange $StartRange -EndRange $EndRange -ErrorAction Stop
    Write-Output "Added exclusion range $StartRange-$EndRange to scope $ScopeId on server $DhcpServer."
} catch {
    Write-Output $_.Exception.Message
    throw
}
