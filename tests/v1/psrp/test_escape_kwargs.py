from src.v1.psrp.script_handler import _escape_quotes


def test_ascii_quote_doubled():
    assert _escape_quotes("a'b") == "a''b"


def test_unicode_single_quote_homoglyphs_neutralised():
    # PowerShell treats these as single-quote string delimiters; each must become an
    # escaped '' so it cannot break out of a '{{ ... }}' literal and inject code (RCE).
    for homoglyph in "‘’‚‛":
        assert _escape_quotes(f"a{homoglyph}b") == "a''b"


def test_benign_unchanged():
    assert _escape_quotes("Normal Scope-Name_1") == "Normal Scope-Name_1"
