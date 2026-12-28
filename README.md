# Mailroom Assistant

Reads scanned letters from government agencies, sorts them by what needs to happen next, and fetches the ones that are only available on an online portal.

**The problem:** a company that handles unemployment claims for many employers gets a large amount of mail. Many letters only say "sign in to see the document", and each employer has its own login. Someone has to open, read and sign in for each one.

**The idea:** let AI do the reading, let simple rules do the sorting, and sign in once for each group of letters instead of once for each letter.

![How a letter moves through the program](docs/diagrams/1-overview.png)

All letters, people, companies, agencies and logins in this project are made up.

## Run it

You need Windows with Microsoft Edge, and [uv](https://docs.astral.sh/uv/).

```powershell
uv sync
```

Start the practice portals and leave them running:

```powershell
uv run python practice/fake_portals.py
```

In a second terminal, run it free using the answer key instead of AI:

```powershell
uv run python run.py --practice
```

To read the letters with Claude, sign in first, then run it without `--practice`:

```powershell
ant auth login   # or set ANTHROPIC_API_KEY, ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
```

```powershell
uv run python run.py
```

```powershell
uv run python score.py
```

The work list is saved as `output/report.html`.

## Results

Fill this in after your first real run. Don't use numbers from `--practice`.

| Model | Details correct | Cost for 30 letters | What I changed |
|---|---|---|---|
| | | | |

Documents fetched from portals: 18. Sign-ins needed: 8.

## Files

| File | What it does |
|---|---|
| `models.py` | The details to collect from each letter |
| `reader.py` | Reads a letter with Claude |
| `sorter.py` | Decides where each letter goes |
| `portal_worker.py` | Signs in to portals and downloads documents |
| `report.py` | Makes the work list page |
| `run.py` | Runs everything |
| `score.py` | Compares the results with the answer key |
| `portals.json` | The approved portals and their practice logins |
| `practice/` | The practice portals, the answer key and the letter maker |
| `tests/` | Checks for each step |

The design and its limits are in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
