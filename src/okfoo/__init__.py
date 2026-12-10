"""okfoo — OKF v0.3 knowledge base generator, validator and search.

Merges two upstream projects:

* ``superops-team/okf`` (Apache-2.0) — generation, search, MCP, memory.
* ``okflint`` (MIT, bramtenhove fork of mattdav) — v0.3 validator, audit, index.

See ``ATTRIBUTION.md`` for the detailed lineage.
"""

from __future__ import annotations

__project_name__ = "okfoo"
__version__ = "0.2.0"
__okf_version__ = "0.3"

__all__ = ["__okf_version__", "__version__"]
