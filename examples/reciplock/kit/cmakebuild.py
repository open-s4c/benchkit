# Copyright (C) 2025 Vrije Universiteit Brussel. All rights reserved.
# SPDX-License-Identifier: MIT

import pathlib
from typing import Iterable

from benchkit.platforms import Platform


def cmake_configure_build(
    platform: Platform,
    src_dir: pathlib.Path,
    build_dir: pathlib.Path,
    debug: bool,
    make_suffix: str,
    arg_list: Iterable[str] = (),
) -> None:
    """Configure `src_dir` with CMake in `build_dir`, with `arg_list` as extra arguments, and
    build it."""
    platform.comm.makedirs(path=build_dir, exist_ok=True)

    cmake_build_type = "Debug" if debug else "Release"
    command = ["cmake", f"-DCMAKE_BUILD_TYPE={cmake_build_type}", f"{src_dir}"]

    platform.comm.shell(
        command=command + list(arg_list),
        current_dir=build_dir,
        output_is_log=True,
    )
    platform.comm.shell(
        command=f"make{make_suffix}",
        current_dir=build_dir,
        output_is_log=True,
    )
