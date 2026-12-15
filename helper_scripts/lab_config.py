"""
Defaults for the lab/dev ADX cluster, read from `.adx-lab.json` in the repo root.

The file is gitignored (it holds your cluster URL); copy `.adx-lab.example.json` to start:
  {"cluster": "https://<lab>.<region>.kusto.windows.net", "database": "<db>"}
Command line arguments always win over the file.
"""
import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_FILE = os.path.join(REPO, ".adx-lab.json")


def load():
    if not os.path.exists(CONFIG_FILE):
        return {}
    with open(CONFIG_FILE, encoding="utf-8") as f:
        return json.load(f)


def add_arguments(parser):
    """--cluster / --database, defaulting to .adx-lab.json."""
    cfg = load()
    parser.add_argument("--cluster", default=cfg.get("cluster"),
                        required="cluster" not in cfg, help="ADX cluster URL (default: .adx-lab.json)")
    parser.add_argument("--database", default=cfg.get("database"),
                        required="database" not in cfg, help="database (default: .adx-lab.json)")
