$recordType = '{{ recordType }}'
$name = '{{ name }}'
$FQDNAddress = '{{ FQDNAddress }}'
$IPv4Address = '{{ IPv4Address }}'
$zone = '{{ zone }}'
$createPTR = [bool] '{{ createPTR }}'

try {
    $finalCreatePTR = $createPTR
    $existing = Get-DnsServerResourceRecord -Name $name -ZoneName $zone -RRType $recordType -ErrorAction SilentlyContinue

    if ($existing) {
        $currentValue = if ($recordType -eq 'A') { $existing.RecordData.IPv4Address.IPAddressToString }
                        else { $existing.RecordData.HostNameAlias.trimEnd('.') }

        if ($recordType -eq 'A' -and $currentValue -eq $IPv4Address) { Write-Output "$recordType record for $name already exists with the correct IP Address ($IPv4Address)." }
        elseif ($recordType -eq 'CNAME' -and $currentValue -eq $FQDNAddress) { Write-Output "$recordType record for $name already exists with the correct target ($FQDNAddress)." }
    }
    
    else {
        if ($recordType -eq 'A' -and $createPTR) {
            try {
                $existingPTR = Resolve-DnsName -Name $IPv4Address -Type PTR -ErrorAction Stop -QuickTimeout
                
                if ($existingPtr -and $existingPtr.NameHost) {
                    $foundHost = $existingPTR.NameHost.TrimEnd('.')
                    $expectedHost = "$name.$zone"

                    if ($foundHost -eq $expectedHost) {
                        $finalCreatePTR = $false
                        Write-Output "Correct PTR record already exists for $IPv4Address. Skipping PTR creation."
                    }
                    else {
                        throw "A PTR record for $IPv4Address already exists but points it '$foundHost' instead of '$expectedHost'."
                    }
                }
            } catch {
                # Meaning no PTR exists - the script proceeds.
            }
        }

        switch ($recordType) {
            "A" { Add-DnsServerResourceRecordA -Name $name -ZoneName $zone -IPv4Address $IPv4Address -CreatePtr:$finalCreatePTR -ErrorAction Stop }
            "CNAME" { Add-DnsServerResourceRecordCName -Name $name -ZoneName $zone -HostNameAlias $FQDNAddress }
        }
        Write-Output "$($recordType) DNS record created successfully for $($name).$($zone)"
    }
}
catch {
    Write-Output "Failed to create DNS record with error: $($_)"
    throw $_
}