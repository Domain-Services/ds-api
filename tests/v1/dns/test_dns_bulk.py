"""Client tests for the bulk-DNS upload route.

valid CSV -> 200 needs a live DNS server (like every valid-path test here); an invalid
row -> 422 is pure validation and runs offline in the maintainer env (needs the `t` lib).
"""

headers = {"Authorization": "Bearer ihatetomergol"}
URL = "/api/v1/dns/record/bulk"


def _upload(client, csv_text):
    return client.post(
        URL,
        files={"file": ("records.csv", csv_text, "text/csv")},
        headers=headers,
    )


def test_bulk_valid_csv_returns_summary(client):
    csv_text = (
        "type,name,zone,data,createPTR,preference,ttl\n"
        "A,web01,corp.local,10.0.0.5,true,,\n"
        "CNAME,www,corp.local,web01.corp.local,,,\n"
        "MX,@,corp.local,mail.corp.local,,10,3600\n"
    )
    response = _upload(client, csv_text)
    assert response.status_code == 200


def test_bulk_invalid_ip_row_rejected(client):
    # one bad IP -> the whole batch is rejected (validate-all-then-create) with 422
    csv_text = "type,name,zone,data\nA,web01,corp.local,not-an-ip\n"
    response = _upload(client, csv_text)
    assert response.status_code == 422


def test_bulk_mx_missing_preference_rejected(client):
    csv_text = "type,name,zone,data\nMX,@,corp.local,mail.corp.local\n"
    response = _upload(client, csv_text)
    assert response.status_code == 422


def test_bulk_unknown_type_rejected(client):
    csv_text = "type,name,zone,data\nSRV,_x,corp.local,foo\n"
    response = _upload(client, csv_text)
    assert response.status_code == 422


def test_bulk_non_utf8_upload_rejected(client):
    # a binary / non-UTF-8 file is a client error (422), not a gateway error (502)
    response = client.post(
        URL,
        files={"file": ("records.csv", b"\xff\xfe\x00\x01bad", "text/csv")},
        headers=headers,
    )
    assert response.status_code == 422


def test_bulk_oversized_cell_rejected(client):
    # a CSV field over the csv module's limit is a client error (422), not a 502
    csv_text = "type,name,zone,data\nTXT,h,corp.local," + "a" * 200000 + "\n"
    response = _upload(client, csv_text)
    assert response.status_code == 422


def test_bulk_trailing_comma_only_row_not_aborted(client):
    # a trailing comma-only line (common from spreadsheet exports) must NOT abort the
    # batch with 422 — it is skipped like a blank line.
    csv_text = "type,name,zone,data\nA,web01,corp.local,10.0.0.5\n,,,\n"
    response = _upload(client, csv_text)
    assert response.status_code != 422
