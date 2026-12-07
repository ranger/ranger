from __future__ import (absolute_import, division, print_function)

import pytest

from ranger.api.commands import _split_last_arg


@pytest.mark.parametrize("line,expected", [
    ("trash ", ("trash ", "")),
    ("trash first ", ("trash first ", "")),
    ("trash file", ("trash ", "file")),
    (r"trash my\ dir/n", ("trash ", r"my\ dir/n")),
    (r"trash first my\ dir/n", ("trash first ", r"my\ dir/n")),
    (r"trash my\\ dir", (r"trash my\\ ", "dir")),
    ("trash 'a b'", ("trash ", "'a b'")),
    (r"trash 'a\' b", (r"trash 'a\' ", "b")),
    (r'trash "a \"b\" c"', ("trash ", r'"a \"b\" c"')),
    ("trash", ("", "trash")),
])
def test_split_last_arg(line, expected):
    assert _split_last_arg(line) == expected
