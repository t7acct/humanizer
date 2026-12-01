## Overview

`tidewatch` is a Python command-line tool that keeps a local record of tide levels. It polls a NOAA tide station every 6 minutes and writes each reading to a SQLite database, so you build up your own history without needing to run queries against NOAA each time.

It is designed to run unattended. Start it once, leave it running, and query the database whenever you need the data.

## Getting started

### Requirements

- Python 3.10 or newer

### Installation

Install `tidewatch` from PyPI:

```bash
pip install tidewatch
```

### Choose a station

`tidewatch` reads from a single NOAA tide station at a time. You can find station IDs at [tidesandcurrents.noaa.gov](https://tidesandcurrents.noaa.gov). The examples below use station `9414290`.

### Run it

Start polling with:

```bash
tidewatch run --station 9414290
```

By default, `tidewatch` checks the station every 6 minutes. Each reading is saved to a SQLite database at:

```
~/.tidewatch/readings.db
```

You can open this file with the `sqlite3` command-line tool or any other SQLite client.

### Change the polling interval

Use `--interval` to set how often `tidewatch` polls, in seconds:

```bash
tidewatch run --station 9414290 --interval 120
```

The interval must be at least 60 seconds. Values below that are not accepted.

### Next steps

Once `tidewatch` has been running for a few polling cycles, open `~/.tidewatch/readings.db` to see your first readings.
