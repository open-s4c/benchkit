# Copyright (C) 2025 Vrije Universiteit Brussel. All rights reserved.
# SPDX-License-Identifier: MIT
"""
Arguments of a command, as typed objects (plain string, file path, executable).

This module is a sketch: it shows the direction for a structured representation of commands, meant
to replace the text-based `shell_out` function and its variants. Nothing in benchkit uses it yet,
and the implementation that will follow is expected to be rewritten from a clean state, not to
extend this code.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from benchkit.utils.types import PathType


class Arg(ABC):
    @abstractmethod
    def accept(self, visitor):
        pass


@dataclass
class StrArg(Arg):
    string: str

    def accept(self, visitor):
        return visitor.visit_str_arg(self)


@dataclass
class FilePathArg(Arg):
    path: PathType

    def accept(self, visitor):
        return visitor.visit_file_path_arg(self)


@dataclass
class ExecutableArg(Arg):
    name: PathType

    def accept(self, visitor):
        return visitor.visit_executable_arg(self)
