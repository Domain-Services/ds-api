[CmdletBinding(SupportsShouldProcess = $true)]
param (
    [string]$ScopeName = '{{ ScopeName }}',
    [ipaddress]$StartRange = '{{ StartRange }}',
    [ipaddress]$EndRange = '{{ EndRange }}',
    [string]$SubnetMask = '{{ SubnetMask }}',
    [ipaddress]$Router = '{{ Router }}',
    [string]$DhcpServer = '{{ DhcpServer }}'
)

try {
    # Ensure the DHCP module exists
    if (-not (Get-Module -ListAvailable -Name DhcpServer)) {
        throw "Required module 'DhcpServer' not found. Install RSAT: DHCP Server Tools."
    }
    Import-Module DhcpServer -ErrorAction Stop

    # Calculate the ScopeId to check if it already exists
    $startBytes = $StartRange.GetAddressBytes()
    $maskBytes = ([ipaddress]$SubnetMask).GetAddressBytes()
    $netBytes = 0..3 | ForEach-Object { $startBytes[$_] -band $maskBytes[$_] }
    $scopeId = [ipaddress]::new($netBytes).IPAddressToString

    $existing = Get-DhcpServerv4Scope -ComputerName $DhcpServer -ErrorAction SilentlyContinue | Where-Object { $_.ScopeId.IPAddressToString -eq $scopeId }

    if ($existing) {
        Write-Output "Scope $scopeId already exists on the server $DhcpServer. No new scope created."
        return
    }

    Add-DhcpServerv4Scope -Name $ScopeName `
        -StartRange $StartRange -EndRange $EndRange `
        -SubnetMask $SubnetMask -State Active -ComputerName $DhcpServer -ErrorAction Stop

    # Set the default gateway (router) option for the scope
    Set-DhcpServerv4OptionValue -ComputerName $DhcpServer -ScopeId $scopeId `
        -Router $Router -ErrorAction Stop

    Write-Output "Created Scope '$ScopeName' [$scopeId] on server $DhcpServer. Range: $StartRange - $EndRange, Mask: $SubnetMask"

} catch {
    Write-Output $_
    throw
}