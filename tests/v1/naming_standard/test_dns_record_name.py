from src.v1.naming_standard.generator import generate_dns_record_name


def test_noIsland_dns_generation():
    cname, zone = generate_dns_record_name(
        project="tst",
        environment="prod",
        island="noIsland",
        region="bla",
        network="ua",
        number="1",
        role="tst",
        space="operational",
    )

    assert cname == "tst-opr-tst-1.tst" or cname == "tst-opr-tst-1"
