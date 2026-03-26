from src.v1.naming_standard.generator import generate_computer_name


def test_valid_computer_name_generation():
    hostname, domain = generate_computer_name(
        project="dom",
        role="tuf",
        number="1",
        region="florida",
        environment="prod",
        island="noIsland",
        network="horizon",
    )

    assert hostname == "dom-hlp-tuf1"
