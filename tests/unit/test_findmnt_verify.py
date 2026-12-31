from utils.helpers import findmnt_verify_ok

SWAP_WARN = """/
   [ ] target specified multiple times
none
   [W] none is not a valid mountpoint
0 parse errors, 0 errors, 2 warnings
"""


def test_warnings_only_is_ok():
    assert findmnt_verify_ok(1, "Success, no errors or warnings detected") is True
    assert findmnt_verify_ok(1, "0 parse errors, 0 errors, 2 warnings") is True
    assert findmnt_verify_ok(1, SWAP_WARN) is True


def test_real_errors_fail():
    assert findmnt_verify_ok(1, "0 parse errors, 1 error, 0 warnings") is False
    assert findmnt_verify_ok(1, "0 parse errors, 2 errors, 1 warning") is False


def test_unparseable_falls_back_to_returncode():
    assert findmnt_verify_ok(0, "") is True
    assert findmnt_verify_ok(1, "boom") is False

def test_parse_errors_fail():
    assert findmnt_verify_ok(1, "1 parse error, 0 errors, 0 warnings") is False
