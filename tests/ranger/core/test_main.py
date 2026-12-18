from __future__ import absolute_import
import collections
import os

from ranger.core import main


def test_get_paths():
    args_tuple = collections.namedtuple('args', 'paths')
    args = args_tuple(paths=None)

    paths = main.get_paths(args)

    for path in paths:
        assert os.path.exists(path)


def test_helper_functions_are_not_commands():
    from ranger.api.commands import CommandContainer
    from ranger.core.actions import Actions

    include = [name for name in dir(Actions)
               if name not in main.COMMANDS_EXCLUDE]
    container = CommandContainer()
    container.load_commands_from_object(Actions(), include)

    for helper in ('get_macros', 'substitute_macros', 'get_preview',
                   'read_text_file', 'sha512_encode', 'get_tab_list',
                   'fm_set', 'settings_set'):
        assert helper not in container.commands
    # actual commands are still there
    assert 'cd' in container.commands


if __name__ == '__main__':
    test_get_paths()
