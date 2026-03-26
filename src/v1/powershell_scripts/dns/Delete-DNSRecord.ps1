$recordType = '{{ recordType }}'
$name = '{{ name }}'
$zone = '{{ zone }}'

try {
    $existing = Get-DnsServerResourceRecord -Name $name -ZoneName $zone -RRType $recordType -ErrorAction SilentlyContinue

    if (!$existing) { Write-Output "$recordType record for $name doesn't exist." }

    else {
        switch ($recordType) {
            "A" { Remove-DnsServerResourceRecord -ZoneName $zone -Name $name -RRType $recordType -Force }
            "CNAME" { Remove-DnsServerResourceRecord -ZoneName $zone -Name $name -RRType $recordType -Force }
        }
        Write-Output "$($recordType) record deleted successfully for $($name).$($zone)"
    }
}
catch {
    Write-Output "Failed to Delete $($recordType) record  error: $($_)"
    throw $_
}