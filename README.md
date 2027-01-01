# Togglu [![Build Status](https://travis-ci.com/thinkinglabs/togglu.svg?branch=master)](https://travis-ci.com/thinkinglabs/togglu)

A command-line interface for toggl.com

Still work in progress.

## Run tests

To run the tests:

```bash
make test
```

## List all workspaces

```bash
./bin/togglu workspaces
```

## Get a timesheet

```bash
./bin/togglu timesheet --workspace-id <workspace_id> --since 2019-10-01 --until 2019-10-31
```

## Count days worked

```bash
./bin/togglu days-worked --workspace-id <workspace_id> --since 2019-10-01 --until 2019-10-31
```

This prints a single integer. Entries starting on the same date count once,
even when they belong to different clients. An empty report prints `0`.
The same `--client-id` and `--tag-id` filters as `timesheet` are available.
