$recordsB64 = '{{ recordsB64 }}'

try {
    # base64 -> JSON -> objects. base64's alphabet has no quotes, so the value cannot
    # break out of this single-quoted literal (injection-safe transport).
    $json = [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($recordsB64))
    $records = $json | ConvertFrom-Json

    $results = @()
    foreach ($r in $records) {
        try {
            $params = @{ Name = $r.name; ZoneName = $r.zone; ErrorAction = 'Stop' }
            if ($null -ne $r.ttl -and "$($r.ttl)" -ne '') {
                $params['TimeToLive'] = [TimeSpan]::FromSeconds([int]$r.ttl)
            }

            switch ($r.type) {
                'A'     { Add-DnsServerResourceRecordA @params -IPv4Address $r.data -CreatePtr:([bool]$r.createPTR) }
                'CNAME' { Add-DnsServerResourceRecordCName @params -HostNameAlias $r.data }
                'PTR'   { Add-DnsServerResourceRecordPtr @params -PtrDomainName $r.data }
                'TXT'   { Add-DnsServerResourceRecord @params -Txt -DescriptiveText $r.data }
                'MX'    { Add-DnsServerResourceRecordMX @params -MailExchange $r.data -Preference ([int]$r.preference) }
                default { throw "Unsupported record type '$($r.type)'" }
            }

            $results += [pscustomobject]@{ row = $r.row; name = $r.name; type = $r.type; status = 'created' }
        }
        catch {
            $results += [pscustomobject]@{ row = $r.row; name = $r.name; type = $r.type; status = 'error'; reason = $_.Exception.Message }
        }
    }

    @($results) | ConvertTo-Json -Depth 4
}
catch {
    # a failure here (bad base64 / unparseable JSON) is a whole-batch error -> 502
    Write-Output "Failed to process bulk DNS CSV: $($_)"
    throw $_
}
