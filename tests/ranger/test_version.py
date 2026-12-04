from __future__ import (absolute_import, division, print_function)

import subprocess

import pytest

import ranger
from ranger.ext import rifle


class _FakePopen(object):
    def __init__(self, stdout, returncode=0):
        self._stdout = stdout
        self.returncode = returncode

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def communicate(self):
        return (self._stdout, '')


def _raise(exc):
    def _fn(*_args, **_kwargs):
        raise exc
    return _fn


@pytest.mark.parametrize('version,popen,expected', [
    ('1.9.4', _raise(AssertionError('git called on release')), 'ranger 1.9.4'),
    ('1.9.4.post0.dev0', lambda *a, **k: _FakePopen('4bd20bb0\n'),
     'ranger 1.9.4.post0.dev0+g4bd20bb0'),
    ('1.9.4.post0.dev0', _raise(OSError('no git')), 'ranger 1.9.4.post0.dev0'),
    ('1.9.4.post0.dev0', lambda *a, **k: _FakePopen('', 128), 'ranger 1.9.4.post0.dev0'),
])
def test_version_helper(monkeypatch, version, popen, expected):
    monkeypatch.setattr(ranger, '__version__', version)
    monkeypatch.setattr(subprocess, 'Popen', popen)
    assert ranger.version_helper() == expected


def test_rifle_version_matches_ranger():
    assert rifle.__version__ == 'rifle {0}'.format(ranger.__version__)
