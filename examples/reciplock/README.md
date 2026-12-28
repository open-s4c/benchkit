# Reciprocating locks with Tilt

Replication of the mutex benchmarks of the paper *Reciprocating Locks* (Dave Dice and Alex Kogan,
[arXiv:2501.02380](https://arxiv.org/abs/2501.02380)), with the locks interposed on
`pthread_mutex_*` through [Tilt](https://github.com/open-s4c/tilt).

This example is the result of a student project (Niels, GitHub `niels-vdp`, 2025). It has its own
locks, benchmarks and campaigns, and does not change the [Tilt example](../tilt/) nor the
[LevelDB tutorial](../../tutorials/leveldb-bench/), which it builds upon.

## Content

- `lib/`: header-only implementation of the reciprocating lock (`reciplock.h`).
- `locks/`: Tilt wrappers, one shared library per lock: the reciprocating lock, and the CLH,
  Hemlock, MCS, ticket and TWA locks of [libvsync](https://github.com/open-s4c/libvsync). The
  build also compiles the locks of the Tilt example (TAS, CAS and the two libvsync CAS variants)
  from `../tilt/locks/`.
- `bench/`: the programs that take the lock: `test_mutex` (one lock and unlock), `bench_mutex`
  (high contention) and `bench_mutex_moderate` (moderate contention).
- `kit/`: the benchkit benchmark classes used by the campaigns.

## Clone libvsync and tilt repositories

```bash
cd examples/reciplock/
mkdir deps/
cd deps/
git clone https://github.com/open-s4c/libvsync.git
git clone https://github.com/open-s4c/tilt.git
cd libvsync
git checkout v4.0.2
cd ../tilt
git checkout v2.1.0
cd ../..
```

## Generate venv & configure it

```bash
./configure.sh
. ./venv/bin/activate
```

## Campaigns

### Simple mutex test

Checks that each lock, including those of the Tilt example, can be taken and released once.

```bash
./campaign_test.py
```

### Reciprocating lock benchmarks

Runs the two mutex benchmarks of the paper, from 1 to 16 threads, and generates one graph per
benchmark (iterations per lock against the number of threads).

```bash
./campaign_reciprocating_locks.py
```

With the default parameters (7 runs of 10 seconds for each of the 5 locks and 16 thread counts,
for 2 benchmarks), the campaign takes a bit more than 3 hours.

### LevelDB with the locks

Runs the `readrandom` benchmark of LevelDB with each lock, next to the default `pthread_mutex`, as
the lock campaign of the LevelDB tutorial does. It uses the LevelDB sources of that tutorial: clone
and patch them first, as described in section "Clone LevelDB repo" of
[its README](../../tutorials/leveldb-bench/README.md).

```bash
./campaign_leveldb_locks.py
```

The thread counts go up to 256, as in the tutorial: adapt `NB_THREADS` to the machine.

## Known limitations

- The CLH lock is built but left out of the campaigns: its Tilt wrapper is not correct yet.
- `bench/bench_atomic.cpp` (the atomic benchmark of the paper) is not built: it is not finished.
- `tilt_mutex_trylock` is empty in all the wrappers: the benchmarks do not call it.
- The reciprocating lock has not been checked beyond these benchmarks (no model checking).
