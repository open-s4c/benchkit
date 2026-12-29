# Copyright (C) 2025 Vrije Universiteit Brussel. All rights reserved.
# SPDX-License-Identifier: MIT
"""
Tests of the sketch of structured commands (`benchkit/shell/commands.py`), on the local platform.
"""

from pathlib import Path

from benchkit.platforms import get_current_platform
from benchkit.shell.args import ExecutableArg, StrArg
from benchkit.shell.commands import (
    SequenceCommand,
    SingleCommand,
    command_from_liststr,
    command_from_str,
)
from benchkit.shell.visitors.command_visitor import CommandShellscriptor


def test_command_from_str():
    command = command_from_str(command="echo hello 'big world'")

    assert command == SingleCommand(
        program=ExecutableArg(name="echo"),
        args=[StrArg(string="hello"), StrArg(string="big world")],
    )
    assert command.to_list_str() == ["echo", "hello", "big world"]
    assert command.to_str() == "echo hello big world"


def test_run():
    platform = get_current_platform()
    command = command_from_str(command="echo hello")

    assert command.run_with(comm_layer=platform.comm) == "hello"


def test_resolve():
    platform = get_current_platform()
    command = command_from_str(command="echo hello")

    resolved_command = command.resolve(comm_layer=platform.comm)

    program = Path(resolved_command.to_list_str()[0])
    assert program.is_absolute()
    assert program.name == "echo"
    assert resolved_command.run_with(comm_layer=platform.comm) == "hello"


def test_sequence():
    platform = get_current_platform()
    sequence = SequenceCommand(
        commands=[
            command_from_str(command="echo one"),
            command_from_liststr(command=["echo", "two words"]),
        ]
    )

    assert sequence.run_with(comm_layer=platform.comm) == "one\ntwo words"

    script = CommandShellscriptor().generate_shell_script_str(command=sequence)
    assert script == "echo one\necho 'two words'"
