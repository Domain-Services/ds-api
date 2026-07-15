[CmdletBinding(SupportsShouldProcess = $true)]
param (
    [string]$IPAddress = '{{ IPAddress }}',
    [string]$DhcpServer = '{{ DhcpServer }}'
)

try {
    if (-not (Get-Module -ListAvailable -Name DhcpServer)) {
        throw "Required module 'DhcpServer' not found. Install RSAT: DHCP Server Tools."
    }
    Import-Module DhcpServer -ErrorAction Stop

    $existing = Get-DhcpServerv4Reservation -ComputerName $DhcpServer -IPAddress $IPAddress -ErrorAction SilentlyContinue
    if (-not $existing) {
        Write-Output "Reservation '$IPAddress' does not exist on server $DhcpServer. Nothing to remove."
        return
    }

    Remove-DhcpServerv4Reservation -ComputerName $DhcpServer -IPAddress $IPAddress -Confirm:$false -ErrorAction Stop
    Write-Output "Removed reservation '$IPAddress' from server $DhcpServer."
} catch {
    Write-Output $_.Exception.Message
    throw
}
