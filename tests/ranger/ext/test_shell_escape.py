from __future__ import (absolute_import, division, print_function)

import pytest

from ranger.ext.shell_escape import shell_escape, shell_quote, shell_split

FAKE_HOME = "/fake/home/user"


def test_shell_escape_escapes_tilde_and_spaces(monkeypatch):
    monkeypatch.setenv("HOME", FAKE_HOME)
    assert shell_escape("~") == r"\~"
    assert shell_escape("foo~") == r"foo\~"
    assert shell_escape("my file.txt") == r"my\ file.txt"
    assert shell_split(shell_escape("~")) == ["~"]


@pytest.mark.parametrize("raw,expected", [
    ("~", [FAKE_HOME]),
    ("~/", [FAKE_HOME + "/"]),
    ("~/sub/file.txt", [FAKE_HOME + "/sub/file.txt"]),
    ('~/"dir with spaces"', [FAKE_HOME + "/dir with spaces"]),
    (r"~/escaped\ space", [FAKE_HOME + "/escaped space"]),
])
def test_shell_split_expands_unquoted_tilde(monkeypatch, raw, expected):
    monkeypatch.setenv("HOME", FAKE_HOME)
    assert shell_split(raw) == expected


@pytest.mark.parametrize("raw,expected", [
    ("'~'", ["~"]),
    ('"~"', ["~"]),
    (r"\~", ["~"]),
    ("'~'/sub", ["~/sub"]),
    (r"~\/sub", ["~/sub"]),
    ("~''", ["~"]),
    ("''~", ["~"]),
    (shell_quote("~"), ["~"]),
    (shell_quote("~/sub"), ["~/sub"]),
])
def test_shell_split_preserves_quoted_tilde(monkeypatch, raw, expected):
    monkeypatch.setenv("HOME", FAKE_HOME)
    assert shell_split(raw) == expected


def test_shell_split_mixed_args(monkeypatch):
    monkeypatch.setenv("HOME", FAKE_HOME)
    assert not shell_split("")
    assert shell_split(r"~ '~' ~/a\ b '~/a b' ./~") == [
        FAKE_HOME, "~", FAKE_HOME + "/a b", "~/a b", "./~",
    ]


def test_shell_split_unclosed_quote():
    with pytest.raises(ValueError):
        shell_split("'unclosed")
