"""Example okfoo plugin: AsciiDoc import + an 8-dimension hashing embedder."""

from __future__ import annotations

import re
from pathlib import Path

from okfoo.embeddings import HashingEmbedder
from okfoo.plugins import PluginRegistry

_HEADING = re.compile(r"^(=+)\s+(.*\S)\s*$")


def convert_adoc(path: Path) -> tuple[str, str, list[str]]:
    """Convert basic AsciiDoc headings to Markdown; keep the body text."""
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    output: list[str] = []
    title: str | None = None
    for line in lines:
        match = _HEADING.match(line)
        if match:
            level = min(len(match.group(1)), 6)
            text = match.group(2)
            if title is None:
                title = text
            output.append("#" * level + " " + text)
        else:
            output.append(line)
    return "\n".join(output).strip(), title or path.stem, []


class AdocPlugin:
    """Plugin entry point loaded from the ``okfoo.plugins`` group."""

    name = "okfoo-adoc"

    def register(self, registry: PluginRegistry) -> None:
        registry.register_importer(".adoc", convert_adoc)
        registry.register_embedder("hash-8", lambda: HashingEmbedder("hash-8", 8))


plugin = AdocPlugin()
