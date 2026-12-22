"""Load the study configuration from a YAML file."""

from pathlib import Path

import yaml

DEFAULT = Path(__file__).resolve().parent.parent / "config" / "default.yaml"


def load(path=DEFAULT):
    """Return the configuration as a nested dict.

    Parameters
    ----------
    path : str or Path
        YAML file to read. Defaults to ``config/default.yaml``.
    """
    with Path(path).open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)
