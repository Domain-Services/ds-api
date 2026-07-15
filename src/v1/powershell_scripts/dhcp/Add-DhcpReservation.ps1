[CmdletBinding(SupportsShouldProcess = $true)]
param (
    [string]$ScopeId = '{{ ScopeId }}',
    [string]$IPAddress = '{{ IPAddress }}',
    [string]$ClientId = '{{ ClientId }}',
    [string]$DhcpServer = '{{ DhcpServer }}',
    [string]$Name = '{{ Name }}',
    [string]$Description = '{{ Description }}',
    [string]$Type = '{{ Type }}'
)

try {
    if (-not (Get-Module -ListAvailable -Name DhcpServer)) {
        throw "Required module 'DhcpServer' not found. Install RSAT: DHCP Server Tools."
    }
    Import-Module DhcpServer -ErrorAction Stop

    $existing = Get-DhcpServerv4Reservation -ComputerName $DhcpServer -ScopeId $ScopeId -ErrorAction SilentlyContinue |
        Where-Object { $_.IPAddress.IPAddressToString -eq $IPAddress }
    if ($existing) {
        # Same client -> idempotent no-op (benign 200). DIFFERENT client -> the caller's
        # binding would be silently discarded, so surface the conflict as an error (502).
        $existingMac = ($existing.ClientId -replace '[-:]', '').ToLower()
        $requestedMac = ($ClientId -replace '[-:]', '').ToLower()
        if ($existingMac -eq $requestedMac) {
            Write-Output "Reservation for '$IPAddress' already exists for the same client in scope $ScopeId. No change."
            return
        }
        throw "IP '$IPAddress' is already reserved for a different client ($($existing.ClientId)) in scope $ScopeId."
    }

    $params = @{ ComputerName = $DhcpServer; ScopeId = $ScopeId; IPAddress = $IPAddress; ClientId = $ClientId }
    if ($Name -ne '') { $params['Name'] = $Name }
    if ($Description -ne '') { $params['Description'] = $Description }
    if ($Type -ne '') { $params['Type'] = $Type }

    Add-DhcpServerv4Reservation @params -ErrorAction Stop
    Write-Output "Created reservation '$IPAddress' for '$ClientId' in scope $ScopeId on server $DhcpServer."
} catch {
    Write-Output $_.Exception.Message
    throw
}
