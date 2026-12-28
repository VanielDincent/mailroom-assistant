# Mailroom Assistant

Reads scanned letters from government agencies, sorts them by what needs to happen next, and fetches the ones that are only available on an online portal.

> **Current status: this project uses fake data.** All letters, people, companies, agencies and logins are made up, and the portals are practice websites that run on your own computer. So far it has only been run with the practice answer key. The step where Claude reads the letters is written, but it has not been run on them yet.

**The problem:** a company that handles unemployment claims for many employers gets a large amount of mail. Many letters only say "sign in to see the document", and each employer has its own login. Someone has to open, read and sign in for each one.

**The idea:** let AI do the reading, let simple rules do the sorting, and sign in once for each group of letters instead of once for each letter.

![How a letter moves through the program](docs/diagrams/1-overview.png)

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

In practice mode, 18 documents were fetched with 8 sign-ins, and 4 of the 30 letters were sent to a person.

Reading accuracy with Claude has not been measured yet. Practice mode uses the answer key instead of reading the letters, so its score is always 100%. `score.py` measures the real accuracy after a run without `--practice`.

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
