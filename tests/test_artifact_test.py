"""helper_scripts/artifact_test.py: which collection log lines count as errors."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "helper_scripts"))
from artifact_test import is_error_line  # noqa: E402


def test_real_errors_count():
    assert is_error_line({"message": "Compile regexp: error parsing regexp: invalid character class range: `a-Z`"})
    assert is_error_line({"message": 'ERROR:yara: invalid field name "sha256"'})
    assert is_error_line({"level": "ERROR", "message": "something failed"})
    assert is_error_line({"message": "goroutine panic: runtime error"})


def test_error_in_a_file_name_is_not_an_error():
    # real lines of CI run 49836712683: progress messages about files whose path contains "error"
    assert not is_error_line({"message": r"Checking file c:\program files\git\usr\bin\gpg-error.exe"})
    assert not is_error_line({"message": r"Collecting file C:\Windows\System32\Tasks\Microsoft\Windows\Windows Error Reporting\QueueReporting into /uploads/auto/C%3A/Windows/System32/Tasks/x"})
    assert not is_error_line({"message": "Collecting file /var/log/nginx/error.log into /uploads/auto/var/log/nginx/error.log (0 bytes)"})


def test_expected_noise_is_not_an_error():
    assert not is_error_line({"message": "open /x: permission denied: error"})
