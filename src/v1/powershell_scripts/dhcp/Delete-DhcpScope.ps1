[CmdletBinding(SupportsShouldProcess = $true)]
param (
    [string]$ScopeId = '{{ ScopeId }}',  # The ScopeID (subnet address) to delete
    [string]$ScopeName = '{{ ScopeName }}',  # The Scope Name to delete
    [string]$DhcpServer = '{{ DhcpServer }}'  # DHCP server name or IP
)

try {
    # Ensure the DHCP module exists
    if (-not (Get-Module -ListAvailable -Name DhcpServer)) {
        throw "Required module 'DhcpServer' not found. Install RSAT: DHCP Server Tools."
    }
    Import-Module DhcpServer -ErrorAction Stop

    # If ScopeId is provided, use it; otherwise, try to find ScopeId by ScopeName
    if ([string]::IsNullOrWhiteSpace($ScopeId)) {
        if ([string]::IsNullOrWhiteSpace($ScopeName)) {
            throw "Either ScopeId or ScopeName must be provided."
        }

        # Find ScopeId by ScopeName
        $existingScope = Get-DhcpServerv4Scope -ComputerName $DhcpServer -WarningAction SilentlyContinue |
            Where-Object { $_.Name -eq $ScopeName }

        if (-not $existingScope) {
            throw "Scope with name '$ScopeName' not found on server $DhcpServer."
        }

        $ScopeId = $existingScope.ScopeId.IPAddressToString
    }

    # Check if the scope exists on the server
    $existingScope = Get-DhcpServerv4Scope -ComputerName $DhcpServer -ScopeId $ScopeId -ErrorAction SilentlyContinue
    if (-not $existingScope) {
        throw "Scope with ID $ScopeId does not exist on server $DhcpServer."
    }

    # Remove the DHCP scope
    Remove-DhcpServerv4Scope -ComputerName $DhcpServer -ScopeId $ScopeId -ErrorAction Stop
    Write-Output "Scope '$ScopeId' removed from server $DhcpServer."

} catch {
    Write-Output $_.Exception.Message
    throw
}