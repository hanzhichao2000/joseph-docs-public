# Read a synthetic table with Joseph DAL

Audience: first-time DAL users · Python 3.11 or later (see platform limitations below)

## TL;DR

Use a standalone DAL example to read a small synthetic table on your own machine. After setup,
the example runs offline; it does not connect to a market data provider. This is demonstration
data, not evidence of real market coverage or trading performance.

```mermaid
flowchart LR
    Sample[Local synthetic sample] --> DAL[DAL verifies and reads]
    DAL --> Python[Python displays the table]
```

*Figure: DAL checks the local sample before Python displays its rows.*

| Component | Role |
| --- | --- |
| DAL | Verify and read the local sample. |
| Python | Display the returned rows. |

## Prerequisites and installation

The DAL package requires Python 3.11 or later. This quickstart has been verified on Linux with
Python 3.12; other platforms and Python versions have not been verified. Native Windows is not
supported by the pinned DAL because it uses the Unix-only `fcntl` interface.

Install DAL from its public GitHub repository. The pinned commit below is the one this guide was
verified against; it bundles the synthetic sample used here:

```bash
python -m pip install "joseph-dal @ git+https://github.com/hanzhichao2000/joseph-dal.git@f298d0543a4a67a3a3d79e941b1b88f79faebf42"
```

Installation needs network access to GitHub. No credentials, tokens, or market-data provider
accounts are required: the repository is public and the sample ships inside the package.

## Read the table

After installing DAL, put the same Python code in a script or a Notebook cell:

```python
from joseph_dal.quickstart import load_sample

rows = load_sample()
print("date,symbol,close")
for row in rows:
    print(f"{row['date']},{row['symbol']},{row['close']}")
```

The returned rows are ordered dictionaries whose `date`, `symbol`, and `close` values are
strings. To print the same CSV directly from a terminal instead, run:

```bash
python -m joseph_dal.quickstart
```

Expected output for either approach:

```text
date,symbol,close
2024-01-02,DEMO-A,100
2024-01-02,DEMO-B,200
2024-01-03,DEMO-A,110
2024-01-03,DEMO-B,180
```

## Details

Installation may require a network connection; reading the bundled sample does not. DAL is
licensed under Apache-2.0. If the sample is missing or fails verification, stop and reinstall the
same DAL version. Do not bypass verification or fetch replacement market data automatically.

To use different data, first confirm its access and redistribution permissions and use an
appropriate DAL-supported source and verification process. This example does not establish
that any real data source is available.
