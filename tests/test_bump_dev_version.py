from __future__ import (absolute_import, division, print_function, unicode_literals)

import os
import sys

import pytest

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(__file__), '..', 'doc', 'tools')))
import bump_dev_version  # NOQA pylint: disable=import-error,wrong-import-position


@pytest.mark.parametrize('tag,current,expected', [
    ('v1.9.5', '1.9.4.post0.dev0', '1.9.5.post0.dev0'),
    ('v2.0.0', '2.0.0', '2.0.0.post0.dev0'),
    ('v1.9.4', '1.9.4.post0.dev0', '1.9.4.post0.dev0'),
    ('v1.9.3', '1.9.4.post0.dev0', '1.9.4.post0.dev0'),
    ('v2.0.0b1', '1.9.4.post0.dev0', '1.9.4.post0.dev0'),
    ('not-a-tag', '1.9.4.post0.dev0', '1.9.4.post0.dev0'),
])
def test_next_dev_version(tag, current, expected):
    result = bump_dev_version.next_dev_version(tag, current)
    assert result == expected
    assert bump_dev_version.next_dev_version(tag, result) == result


def test_main_updates_files(tmpdir, monkeypatch):
    init = tmpdir.join('__init__.py')
    out = tmpdir.join('out')
    init.write("__version__ = '1.9.4.post0.dev0'\n")
    monkeypatch.setenv('GITHUB_OUTPUT', str(out))

    assert bump_dev_version.main(['v1.9.5', str(init)]) == 0
    assert init.read() == "__version__ = '1.9.5.post0.dev0'\n"
    assert out.read() == 'changed=true\ntag=v1.9.5\nnext_dev=1.9.5.post0.dev0\n'
