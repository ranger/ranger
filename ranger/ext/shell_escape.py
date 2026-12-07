# This file is part of ranger, the console file manager.
# License: GNU GPL version 3, see the file "AUTHORS" for details.

"""Functions to escape and split arguments for shell commands."""

from __future__ import (absolute_import, division, print_function)

import os
import shlex


META_CHARS = (' ', "'", '"', '`', '&', '|', ';', '#',
              '$', '!', '(', ')', '[', ']', '<', '>', '\t', '~')
UNESCAPABLE = set(map(chr, list(range(9)) + list(range(10, 32)) + list(range(127, 256))))
# pylint: disable=consider-using-dict-comprehension
# COMPAT Dictionary comprehensions didn't exist before 2.7
META_DICT = dict([(mc, '\\' + mc) for mc in META_CHARS])


def shell_quote(string):
    """Escapes by quoting"""
    return "'" + str(string).replace("'", "'\\''") + "'"


def shell_escape(arg):
    """Escapes by adding backslashes"""
    arg = str(arg)
    if UNESCAPABLE & set(arg):
        return shell_quote(arg)
    arg = arg.replace('\\', '\\\\')  # make sure this comes at the start
    for key, value in META_DICT.items():
        arg = arg.replace(key, value)
    return arg


def shell_split(string):
    """Splits a shell-like argument string, expanding unquoted leading tildes."""
    lex = shlex.shlex(string, posix=True)
    lex.whitespace_split = True
    lex.commenters = ''
    result = []
    while True:
        start = lex.instream.tell()
        token = lex.get_token()
        if token is None:
            break
        # Expand '~' only if its tilde-prefix (up to '/') was completely unquoted.
        raw = string[start:lex.instream.tell()].lstrip(lex.whitespace)
        tilde_prefix = raw.split('/', 1)[0]
        if (
            tilde_prefix.startswith('~')
            and not any(char in tilde_prefix for char in lex.quotes + lex.escape)
        ):
            token = os.path.expanduser(token)
        result.append(token)
    return result
