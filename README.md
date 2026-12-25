# Dumpling Dash

Dumpling Dash is a small Python ordering site with a browser based kitchen screen.

## Requirements

- Python 3
- The packages listed in `requirements.txt` to run the tests

## Set up on macOS

Open Terminal (zsh), clone the repository, and enter its directory. Replace the example URL with the repository's clone URL:

```zsh
git clone <repository-url>
cd dumpling-dash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Run the site

With the virtual environment active, start the server from the repository directory:

```zsh
python3 server.py
```

Open <http://localhost:8080> in a browser. The kitchen screen is at <http://localhost:8080/kitchen.html>. Stop the server with Ctrl+C. Leave the virtual environment with:

```zsh
deactivate
```

The server uses only Python's standard library. If `data/orders.json` is absent, the app starts with no orders and creates the file when the first order is saved.

## Run the tests

From the repository directory, with the virtual environment active:

```zsh
python3 -m pytest
```

