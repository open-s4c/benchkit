#!/usr/bin/env python3
# Copyright (C) 2025 Vrije Universiteit Brussel. All rights reserved.
# SPDX-License-Identifier: MIT
"""
Campaign to run the LevelDB benchmark with the locks of the Reciprocating locks paper, using Tilt.

It follows `tutorials/leveldb-bench/campaign_leveldb_locks.py` and uses the LevelDB sources cloned
for that tutorial (see the README).
"""

from pathlib import Path
from typing import Iterable

from leveldb import leveldb_campaign

from benchkit.campaign import CampaignCartesianProduct, CampaignSuite, get_current_platform
from benchkit.sharedlibs import SharedLib
from benchkit.sharedlibs.precompiled import PrecompiledSharedLib
from benchkit.sharedlibs.tiltlib import TiltLib
from benchkit.utils.dir import caller_dir

campaign_dir = caller_dir()
tilt_locks_dir = campaign_dir / "locks"
leveldb_src_dir = (campaign_dir / "../../tutorials/leveldb-bench/deps/leveldb/").resolve()

NB_RUNS = 3
BENCHMARK_DURATION_SECONDS = 10
NB_THREADS = [1, 2, 4, 8, 16, 24, 32, 48, 64, 72, 96, 128, 138, 180, 200, 256]


def get_campaign(
    shared_libs: Iterable[SharedLib],
    mutex_constant: str,
) -> CampaignCartesianProduct:
    return leveldb_campaign(
        src_dir=leveldb_src_dir,
        bench_name=[
            "readrandom",
        ],
        shared_libs=shared_libs,
        constants={
            "mutex": mutex_constant,
        },
        nb_runs=NB_RUNS,
        benchmark_duration_seconds=BENCHMARK_DURATION_SECONDS,
        nb_threads=NB_THREADS,
    )


def get_baseline_campaign() -> CampaignCartesianProduct:
    return get_campaign(
        mutex_constant="pthread_mutex",
        shared_libs=[],
    )


def get_taslock_campaign(build_path: Path) -> CampaignCartesianProduct:
    taslocklib_path = (build_path / "libtaslock.so").resolve()
    return get_campaign(
        mutex_constant="TAS lock (std atomic)",
        shared_libs=[PrecompiledSharedLib(path=taslocklib_path, env_vars=None)],
    )


def get_caslock_campaign(build_path: Path) -> CampaignCartesianProduct:
    caslocklib_path = (build_path / "libcaslock.so").resolve()
    return get_campaign(
        mutex_constant="CAS lock (std atomic)",
        shared_libs=[PrecompiledSharedLib(path=caslocklib_path, env_vars=None)],
    )


def get_vcaslock_nolse_campaign(build_path: Path) -> CampaignCartesianProduct:
    vcaslocklib_path = (build_path / "libvcaslock-nolse.so").resolve()
    return get_campaign(
        mutex_constant="CAS lock (VSync, no LSE)",
        shared_libs=[PrecompiledSharedLib(path=vcaslocklib_path, env_vars=None)],
    )


def get_vcaslock_lse_campaign(build_path: Path) -> CampaignCartesianProduct:
    vcaslocklib_path = (build_path / "libvcaslock-lse.so").resolve()
    return get_campaign(
        mutex_constant="CAS lock (VSync, LSE)",
        shared_libs=[PrecompiledSharedLib(path=vcaslocklib_path, env_vars=None)],
    )


def get_clhlock_campaign(build_path: Path) -> CampaignCartesianProduct:
    clhlocklib_path = (build_path / "libclhlock.so").resolve()
    return get_campaign(
        mutex_constant="CLH lock",
        shared_libs=[PrecompiledSharedLib(path=clhlocklib_path, env_vars=None)],
    )


def get_hemlock_campaign(build_path: Path) -> CampaignCartesianProduct:
    hemlocklib_path = (build_path / "libhemlock.so").resolve()
    return get_campaign(
        mutex_constant="Hemlock",
        shared_libs=[PrecompiledSharedLib(path=hemlocklib_path, env_vars=None)],
    )


def get_mcslock_campaign(build_path: Path) -> CampaignCartesianProduct:
    mcslocklib_path = (build_path / "libmcslock.so").resolve()
    return get_campaign(
        mutex_constant="MCS lock",
        shared_libs=[PrecompiledSharedLib(path=mcslocklib_path, env_vars=None)],
    )


def get_reciplock_campaign(build_path: Path) -> CampaignCartesianProduct:
    reciplocklib_path = (build_path / "libreciplock.so").resolve()
    return get_campaign(
        mutex_constant="Reciprocating lock",
        shared_libs=[PrecompiledSharedLib(path=reciplocklib_path, env_vars=None)],
    )


def get_ticketlock_campaign(build_path: Path) -> CampaignCartesianProduct:
    ticketlocklib_path = (build_path / "libticketlock.so").resolve()
    return get_campaign(
        mutex_constant="Ticketlock",
        shared_libs=[PrecompiledSharedLib(path=ticketlocklib_path, env_vars=None)],
    )


def get_twalock_campaign(build_path: Path) -> CampaignCartesianProduct:
    twalocklib_path = (build_path / "libtwalock.so").resolve()
    return get_campaign(
        mutex_constant="TWA lock",
        shared_libs=[PrecompiledSharedLib(path=twalocklib_path, env_vars=None)],
    )


def main() -> None:
    platform = get_current_platform()
    hostname = platform.hostname

    tiltlib = TiltLib(tilt_locks_dir=tilt_locks_dir)
    tiltlib.build()
    build_path = tiltlib.build_dir

    campaigns = [
        get_baseline_campaign(),
        get_taslock_campaign(build_path=build_path),
        get_caslock_campaign(build_path=build_path),
        get_vcaslock_nolse_campaign(build_path=build_path),
        get_vcaslock_lse_campaign(build_path=build_path),
        # get_clhlock_campaign(build_path=build_path),  # TODO: fix Tilt implementation
        get_hemlock_campaign(build_path=build_path),
        get_mcslock_campaign(build_path=build_path),
        get_reciplock_campaign(build_path=build_path),
        get_ticketlock_campaign(build_path=build_path),
        get_twalock_campaign(build_path=build_path),
    ]
    suite = CampaignSuite(campaigns=campaigns)
    suite.print_durations()
    suite.run_suite()

    suite.generate_global_csv()

    title = f"LevelDB readrandom w/wo tilt locks - Host: {hostname}"
    suite.generate_graph(
        plot_name="lineplot",
        x="nb_threads",
        y="throughput",
        hue="mutex",
        style="mutex",
        markers=True,
        dashes=False,
        title=title,
    )


if __name__ == "__main__":
    main()
