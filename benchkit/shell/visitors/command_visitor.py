# Copyright (C) 2025 Vrije Universiteit Brussel. All rights reserved.
# SPDX-License-Identifier: MIT
"""
Visitors of commands: resolve the executables, execute, or generate a shell script.

This module is a sketch: it shows the direction for a structured representation of commands, meant
to replace the text-based `shell_out` function and its variants. Nothing in benchkit uses it yet,
and the implementation that will follow is expected to be rewritten from a clean state, not to
extend this code.
"""

import shlex
from abc import ABC, abstractmethod

from benchkit.communication import CommunicationLayer
from benchkit.shell.commands import Command, SequenceCommand, SingleCommand


class CommandVisitor(ABC):
    @abstractmethod
    def visit_single_command(self, command: SingleCommand):
        pass

    @abstractmethod
    def visit_sequence_command(self, command: SequenceCommand):
        pass


class CommandResolver(CommandVisitor):
    def __init__(self, comm_layer: CommunicationLayer):
        self.comm_layer = comm_layer

    def visit_single_command(self, command: SingleCommand):
        from benchkit.shell.visitors.arg_visitor import ArgResolver

        arg_resolver = ArgResolver(self.comm_layer)
        return SingleCommand(
            program=command.program.accept(arg_resolver),
            args=[arg.accept(arg_resolver) for arg in command.args],
        )

    def visit_sequence_command(self, command: SequenceCommand):
        return SequenceCommand(commands=[c.accept(self) for c in command.commands])


class CommandExecutor(CommandVisitor):
    def __init__(self, comm_layer: CommunicationLayer):
        self.comm_layer = comm_layer

    def run(self, command: Command):
        return command.accept(self)

    def visit_single_command(
        self,
        command: SingleCommand,
    ):
        shlexed_cmd = command.to_list_str()
        output = self.comm_layer.shell(  # TODO Replace backend
            command=shlexed_cmd,
            current_dir=None,  # TODO
            environment=None,  # TODO
            output_is_log=False,  # TODO
        ).strip()
        return output

    def visit_sequence_command(self, command: SequenceCommand):
        # The commands run one after the other; the outputs are given one per line.
        return "\n".join(c.accept(self) for c in command.commands)


class CommandShellscriptor(CommandVisitor):
    def generate_shell_script_str(self, command: Command) -> str:
        return command.accept(self)

    def visit_single_command(self, command: SingleCommand) -> str:
        return shlex.join(command.to_list_str())

    def visit_sequence_command(self, command: SequenceCommand) -> str:
        return "\n".join(c.accept(self) for c in command.commands)
