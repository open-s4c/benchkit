# benchkit: Performance Evaluation Framework

[![Website](https://img.shields.io/badge/website-benchkit.dev-1e5fd6)](https://benchkit.dev)
[![PyPI - Version](https://img.shields.io/pypi/v/pybenchkit)](https://pypi.org/project/pybenchkit)
[![GitHub License](https://img.shields.io/github/license/open-s4c/benchkit)](LICENSE)
[![PyPI - Downloads](https://img.shields.io/pypi/dm/pybenchkit)](https://pypi.org/project/pybenchkit)
[![DOI](https://img.shields.io/badge/DOI-10.1145%2F3777884.3796997-blue)](https://doi.org/10.1145/3777884.3796997)

`benchkit` provides a push-button end-to-end performance evaluation
pipeline, which includes platform stabilization, benchmark configuration
& build, and an execution engine capable of exploring the specified
parameter space of the problem.
Project website: [benchkit.dev](https://benchkit.dev).

Around a given benchmark, the user can define a set of experiments
called **a campaign**.  Running the campaign within `benchkit` allows to
run the defined experiments, collect results, aggregate them, and
visualize the different variables and how they affect the overall system
performance. `benchkit` provides additional tools for fine grain
performance debugging and monitoring.


## Main principles

The project was born from the need to apply a systematic method to
evaluate computer systems. Indeed, the landscape of benchmarks is really
heterogeneous: each benchmark program tends to define its own
performance metrics and its own way of configuring, compiling, running
and collecting results. In addition, there is a great deal of duplicated
efforts occurring when a researcher or a programmer is generating charts
and tables to communicate results.

Performance evaluation and benchmarks are typically conducted when one
wishes to understand how their software is performing, by comparing
different variant implementations of the same interface or API (possibly
together with other variables). In that context, `benchkit` provides a
method to conduct benchmarks that is simple, efficient and extensible,
raising the abstraction level of how one thinks about performance
evaluation, and allows to design a set of experiments to gain knowledge
on the observed system.

In `benchkit`, the programmer defines a set of `campaigns` attached to a
`benchmark`. Each of these campaigns will explore a `parameter space`
that defines all the values that will be explored for each variable of
the `benchmark`. A campaign script define the variables and the
parameter space, allowing the experiment to be reproducible, as the
specification of the benchmark campaigns is _source code_, making it
self-documenting, executable, reproducible, and easily shareable with
other programmers.

The `benchkit` flow is illustrated by the following figure:
```
                     Benchmark
                         |
                         ▼
                  ┌─────────────┐
  Parameters ────▶│ Campaign Run│────────────────▶ Build
                  └───────┬─────┘            ▲       ▼
                          │   │              │──▶── Run
                          │   ▲              ▲       ▼
                          │   └────────◀─────└─◀── Collect
                          │
                          ▼
                  ┌─────────────┐                               ┌───────────────┐
                  │ CSV Results │ ─▶ Filter, Aggregate, Plot ─▶ │ Chart, Report │
                  └─────────────┘                               └───────────────┘
```

`benchkit` is ideally suited for the following use cases:
- investigating a performance issue in an application, a design, a data
  structure, etc.;
- getting precise, reliable and reproducible measurements;
- running custom benchmark programs;
- running common or existing benchmark programs;
- visualizing different dimensions of the studied problem;
- reproduce the results of a prior measurement and tracking the hidden
  parameters (OS version, compiler version, operating frequency, etc.);
- reduce the variance of experiment results.

In summary, it allows to tackle the high complexity of performance
evaluation initiatives.

`benchkit` allows to avoid common pitfalls like "the bash scripts of
death", unstable or unreproducible results, uncontrolled configuration,
undocumented environment (OS version, compiler version, etc.). It
provides a unified approach to save datasets holding both the experiment
results and the configuration of the environment. It optionally
generates data visualization for the stored results. It reduces the
duplication efforts and provides tooling allowing to set up a
performance regression pipeline for applications.

`benchkit` increases credibility and confidence in the results, enables
a tighter feedback loop allowing for an easy "fix and retry" flow.
Eventually, automating and running campaigns of experiment allow
programmers to gain a deeper knowledge of how their systems perform and
lead to curated insights captured with less time.

The approach is lightweight in the sense that `benchkit` can support any
benchmark by plugging it in the engine.

A **campaign** of experiments is composed of:
- a set of **variables** to observe;
- the **values** to explore for these variables;
- **one** benchmark to run.

A **benchmark** defines methods to do the following:
- configure the benchmark;
- build the benchmark;
- perform a single run of the benchmark experiment;
- collect the result of this single run.
The build & run steps takes variables as input whose values can be
defined at the **campaign** level.

Once assembling the campaign with its benchmark, `benchkit` will then
iterate over the variables and their values using the cartesian product
(or other supported or custom methods), run the benchmark and output the
results in a format that is friendly with plotting tools.

For further documentation, see the [documentation](docs/README.md)

## Quick start

Install from PyPI:

```bash
pip install pybenchkit
```

Then describe an experiment once as a campaign and run it. The following
campaign benchmarks two LevelDB workloads across thread counts; it is
the runnable version of Listing 1 of the ICPE 2026 paper (see the
[reproduction artifact](https://github.com/softwarelanguageslab/icpe26-benchkit-ae)):

```python
from benchkit import CampaignCartesianProduct
from benchkit.benches.leveldb import LevelDBBench

campaign = CampaignCartesianProduct(
    name="leveldb_quickstart",
    benchmark=LevelDBBench(),
    variables={
        "bench_name": ["readrandom", "seekrandom"],
        "nb_threads": [2, 4, 8],
    },
    nb_runs=3,
    duration_s=10,
)

campaign.run()
campaign.generate_graph(
    plot_name="lineplot",
    x="nb_threads",
    y="throughput",
    hue="bench_name",
)
```

Running this script fetches and builds LevelDB, sweeps the parameter
space (3 runs of 10 seconds per configuration), collects the results
into a self-documenting CSV, and generates the throughput chart. The
packaged benchmarks live in the `benchkit.benches` module (see
[Supported benchmarks](#supported-benchmarks) below).


## Quick start with sugars

If you want to rapidly evaluate command-line programs without writing full
benchmark definitions, `benchkit` offers a minimal interface via the
`benchkit.quick` module.

For example, you can benchmark `dd` with 2 parameters:

```python
from benchkit.quick import quick_cmd_campaign

def dd_cmd(optpt):
    return f"dd if=/dev/zero of=/tmp/tempfile bs={optpt['bs']} count={optpt['count']}"

optspace = {
    "bs": ["4K", "16K", "64K"],
    "count": [1000, 5000, 10000],
}

if __name__ == "__main__":
    campaign = quick_cmd_campaign("dd_disk_io", optspace, dd_cmd, nb_runs=3)
    campaign.run()
```

This uses a stripped-down benchmark wrapper that:
- takes a function that generates a shell command given a dictionary of
  parameter values,
- builds a Cartesian product of all parameter combinations,
- executes the command and records its runtime.

From there, you can use all `benchkit` tooling (CSV export, visualizations,
etc.) on the resulting `campaign`.

This is especially useful for:
- testing custom scripts, interpreters, shell pipelines,
- wrapping existing Linux utilities (`dd`, `openssl`, `fio`, etc.),
- doing smoke tests or minimal evaluations without boilerplate.

See [`examples/cmdbench/dd.py`](examples/cmdbench/dd.py) for a full example.


## Getting Started

The best starting point after the quick start above is the
[ICPE 2026 reproduction artifact](https://github.com/softwarelanguageslab/icpe26-benchkit-ae):
it contains 9 runnable, self-contained example campaigns matching the
listings of the paper (LevelDB, SPEC CPU, CPU placement, locks,
schedulers, `perf stat`, flame graphs), plus the full experiments that
regenerate the paper figures. All of them use the current campaign API
and were verified on both x86 and ARM platforms (the artifact received
the ICPE 2026 Artifact Available, Functional, and Reusable badges).

The repository additionally provides benchmark integrations as
[examples](examples/) (including locktorture, postgresql and rocksdb)
and more extensive "[tutorials](tutorials/)" that also include the whole
execution and scripting infrastructure.

> **Note:** the tutorials below and the `examples/` integrations use the
> legacy campaign API. They remain functional, and their migration to
> the new engine API is in progress.

### Tutorial 1: simple evaluation of VSync spinlocks

The first tutorial uses `benchkit`'s sibling project: `libvsync`.
We provide a simple client code that benchmarks various VSync
spinlocks, and use it in a benchkit campaigns with various contention
levels (i.e. number of threads).

The campaign evaluates the throughput of different spinlock
implementations defined in `libvsync` using a small microbenchmark,
similar to the "client code" test cases used when model checking the
code. The explored parameter space is composed of different spinlock
variants and contention levels (i.e. number of threads).
See the [README](tutorials/libvsync-locks/README.md) of the libvsync
lock tutorial for more information of how to run that campaign.

### Tutorial 2: LevelDB benchmark

We evaluate [LevelDB](https://github.com/google/leveldb), a well-known
key-value store engine. We use the benchmarks defined in the source code
of LevelDB. To run the campaigns, follow the instructions in the
[README](tutorials/leveldb-bench/README.md) of the LevelDB tutorial.


## How to design experiments

Within `benchkit`, designing experiments require to articulate a
campaign.

The first step is **to define the parameter space**, by defining:
- **what is varying?** For example, the number of threads, varying
  algorithm implementations, build options.
  This defines the **variables**
- **what is the values for each variable?** List the different
  **values** you want each variable to take.
- **how to iterate over the multiple variables?** Do you use the
  cartesian product? Do you have a list of records defining
  variable-values? Do you want a custom way of exploring the space?

`benchkit` provides various types of support for parameter space
exploration according to the chosen `Campaign` type.

The second step is to **choose or implement a benchmark**.
A benchmark is always composed of 3 steps: (1) configure, (2) build and
(3) run. The variables defined in the parameter space can be used as
parameters of the build and run. `benchkit` provides an API for
a benchmark to defines these 3 steps.

Campaigns are initialized with **one** benchmark. The benchmark can be
seen as a moving part that can be interchanged if the parameters are
compatible (see the figure above).
In the future, a campaign might support running several benchmarks,
either in parallel or in sequence.

In summary, a **campaign of experiments** is
**1 benchmark + N variables**.
Once ran, it provides a dataset of results (in a unified CSV format,
also documenting the environment in comments in the header) and
associated visualizations.

The reason to articulate campaigns is the following: it is our
contention that this exercise help to **raise the abstraction level** of
how to think about benchmarks. When thinking about parameter space,
compatible benchmarks and campaign results, it offers a new perspective
that leads to better understanding and gained knowledge. It allows to
easily generate new information that the user can exploit, navigate,
discuss and build upon. It also allows to write experiments to answer
performance questions on specific platforms, like for example:
- what is the real impact/cost of adding an atomic to collect run-time
  concurrent statistics?
- what is better: protecting a sequential data structure with a lock or
  use a lock-free version of the same data structure? In what situation
  is it better? According to different payloads (e.g. high contention,
  oversubscription, fastpath, etc.)?

The user can build a campaign to answer each of these questions. Writing
campaigns is a quick method to obtain that level of information for the
platform used.


## Reproducible research

`benchkit` enables users to evaluate their designs predictably: once the
campaign script is written, the reproducibility of results is inherently
supported: the user just needs to re-run the campaign script.

By stabilizing platforms (using `benchkit` extensions) and scripting the
campaigns, reproducible research can be attained.


## Supported benchmarks

Benchmark integrations come in two flavors.

Packaged in the `benchkit.benches` module, directly importable:

- **SPEC CPU 2017 and SPEC CPU 2026**, driven non-intrusively through
  SPEC's own `runcpu` harness, without modifying or redistributing SPEC
  (requires a SPEC license and ISO image)
- LevelDB
- RocksDB
- Kyoto Cabinet
- NAS Parallel Benchmarks (NPB)
- Graph500
- Splash-4
- VolanoMark
- Will-It-Scale
- microbenchmarks (heater, small utility benches)

Provided as [examples](examples/) integrations:

- benchmarksql
- sysbench (MySQL, PostgreSQL)
- locktorture (Linux kernel)
- STREAM

We will add more in the future, so stay tuned!
Also, contributions are welcome, so if you added the support for an
existing benchmark or your own custom benchmark, feel free to submit it
for review by the `benchkit` [maintainer](MAINTAINERS).


## High-level source organization

The source code of this repository is organized as follows:
```
benchkit
├── benchkit            core directory of the framework
│   ├── adb                 automation of ADB (Android Debug Bridge)
│   ├── benchmark.py        engine for running evaluations
│   ├── campaign.py         model experiments, parameter space, and results
│   ├── charts              plotting tools, depending on matplotlib & pandas
│   ├── commandwrappers     wrappers to extend benchmark commands
│   ├── communication       channels (shell, file system) between host & local/remote targets (phones, ssh, etc.)
│   ├── dependencies        encode dependencies (packages, binaries) of benchmarks
│   ├── helpers             various helper features to automate routine tasks (e.g. building Linux build, sending SQL queries, etc.)
│   ├── lwchart.py          light-weight way to generate charts after experiments (with pandas & seaborn)
│   ├── platforms           encode all information about servers & various target machines
│   ├── remote              allow running remote experiment using tmux
│   ├── sharedlibs          shared libraries to load when running benchmark to customize executions (e.g. LD_PRELOAD)
│   ├── shell               functions to call shell synchronously & asynchronously
│   └── utils               misc functions to assist with directories, gdb, network, etc.
├── examples            directly usable examples of benchmarks using the benchkit
│   ├── benchmarksql        support for benchmarsql payload for a SQL DBMS server
│   ├── kyotocabinet        support for kyotocabinet benchmark
│   ├── leveldb             support for the benchmarks of the key-value store
│   ├── locktorture         support for the so called kernel module
│   ├── mysql               support for MySQL DBMS in benchkit with sample campaign (using sysbench)
│   ├── postgresql          support for postgres DBMS in benchkit with sample campaign (using sysbench)
│   ├── rocksdb             support for rocksdb benchmark
│   ├── stream              support for STREAM benchmark
│   ├── sysbench            support for sysbench, payload of a DBMS SQL server
│   └── willitscale         support for Will-it-Scale benchmark
├── plotbench           webgui to display results (independent from benchkit but draw from CSV results)
├── scripts             various helper scripts
├── tests               pytests
└── tutorials           guides to learn how to use the benchkit
    ├── leveldb-bench       running a campaign that runs LevelDB benchmarks
    └── libvsync-locks      running a campaign that evaluates VSync locks
```


## Success Stories

`benchkit` is described in a paper published at ICPE 2026 (see
[Citing benchkit](#citing-benchkit)).
Its artifact received the three ACM badges (Artifacts Available,
Artifacts Evaluated: Functional, Artifacts Evaluated: Reusable), and
`benchkit` is listed in the
[tools repository of the SPEC Research Group](https://research.spec.org/tools/overview/benchkit/).

`benchkit` has been used to evaluate the performance of system software
in 10 published papers [1-3,5-11].
Together with the ICPE 2026 paper, these works obtained 9 ACM artifact
badges of reproducible research [1,3,11].
Before its open-source release, it was used in 6 Huawei internal
projects.
It has also been used to provide some performance evidence on the Linux
Kernel Mailing List [4].

[1] [Push-Button Verification and Optimization for Synchronization Primitives on Weak Memory Models. ASPLOS'2021.](https://dl.acm.org/doi/10.1145/3445814.3446748)

[2] [Verifying and Optimizing the HMCS Lock for Arm Servers. NETYS'2021.](https://dl.acm.org/doi/10.1007/978-3-030-91014-3_17)

[3] [CLoF: A Compositional Lock Framework for Multi-level NUMA Systems. SOSP'2021.](https://dl.acm.org/doi/10.1145/3477132.3483557)

[4] [lock_torture results for different patches. LKML, 2023.](https://lkml.org/lkml/2023/3/1/603)

[5] [A Preliminary Assessment of the real-time capabilities of Real-Time Linux on Raspberry Pi 5. OSPERT@ECRTS'2024.](https://antonio.paolillo.be/publications.html#pub-dewit-rtlinux-ospert24)

[6] [Exact schedulability test for sporadic mixed-criticality real-time systems using antichains and oracles. RTNS'2024.](https://doi.org/10.1145/3696355.3699702)

[7] [FORCES: An Incremental Transpiler from C/C++ to Rust for Robust and Secure Robotics Systems. R4R@ICRA'2025.](https://antonio.paolillo.be/publications.html#pub-forces-r4r25)

[8] [SentryRT-1: A Case Study in Evaluating Real-Time Linux for Safety-Critical Robotic Perception. OSPERT@ECRTS'2025.](https://www.ecrts.org/workshops/ospert25/)

[9] [Is Mojo Ready for Real-Time? A Language Evaluation for Time-Sensitive System Software. RTNS'2025.](https://rtns2025.retis.santannapisa.it/)

[10] [From Threads to Fresh Frames: Cross-Layer Modeling and Scheduling of RealSense on Linux. RTNS'2026.](https://antonio.paolillo.be/publications.html#pub-realsense-rtns26)

[11] [Lifting the Preprocessor with Oxidize: Structure-Preserving C-to-Rust Translation. EuroSys'2027.](https://antonio.paolillo.be/publications.html#pub-oxidize-eurosys27)


## Citing benchkit

If you use `benchkit` in your research or project, please cite the
corresponding paper:

Paolillo, A., Van Molle, M., & Hasselmann, K. (2026). *benchkit: A
Declarative Framework for Composable Performance Evaluation of System
Software*. In Proceedings of the 17th ACM/SPEC International Conference on
Performance Engineering (ICPE '26), Florence, Italy (pp. 170–183). ACM.
https://doi.org/10.1145/3777884.3796997

<details>
<summary>BibTeX</summary>

```bibtex
@inproceedings{Paolillo_benchkit_2026,
  author    = {Paolillo, Antonio and Van Molle, Mats and Hasselmann, Ken},
  title     = {benchkit: A Declarative Framework for Composable Performance Evaluation of System Software},
  booktitle = {Proceedings of the 17th ACM/SPEC International Conference on Performance Engineering (ICPE '26)},
  year      = {2026},
  pages     = {170--183},
  publisher = {ACM},
  doi       = {10.1145/3777884.3796997},
  url       = {https://doi.org/10.1145/3777884.3796997}
}
```
</details>

Citation metadata is also available in [`CITATION.cff`](CITATION.cff).


## Contributing

Contributions to `benchkit` are welcome.  See the
[developer guide](CONTRIBUTING.md) for details.


## License

`benchkit` is released under the [MIT License](LICENSE).


## Acknowledgement

`benchkit` was initially developed at Huawei Research, Germany, which
supported its initial public release as an open-source project under
the MIT license.

Since 2024, `benchkit` is developed at the Software Languages Lab of
the Vrije Universiteit Brussel.
This work has been supported in part by the Royal Higher Institute for
Defence (RHID) under the Defence-related Research Action (DEFRA),
contract no. 24DEFRA001, and by the Research Foundation Flanders (FWO)
under grant no. G096225N.
