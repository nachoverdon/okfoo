# okfoo

**An OKF v0.3 knowledge base for Python: generate it from Git, validate it
deterministically, and search it — locally.**

`okfoo` merges the generation, search and agent surface of
[`superops-team/okf`](https://github.com/superops-team/okf) with the
validator/audit/index engine of [`okflint`](https://github.com/mattdav/okflint)
(MIT, credited in [Attribution](https://github.com/nachoverdon/okfoo/blob/master/ATTRIBUTION.md)).

## Install

```bash
uv tool install okfoo
# or
pip install okfoo
```

Optional extras:

```bash
pip install 'okfoo[docs]'       # PDF/DOCX/XLSX/PPTX/HTML import
pip install 'okfoo[semantic]'   # sentence-transformers embeddings
```

## Quick start

```bash
cd /your/repo
okfoo init            # .okf/knowledge + okf-base.yaml (OKF v0.3)
okfoo sync            # generate concepts from the Git tree
okfoo index --apply   # write index.md files
okfoo validate        # conformance gate (exit 0/1)
okfoo search "retry logic"
```

Import documents and keep the bundle fresh:

```bash
okfoo add report.pdf notes.docx data.xlsx
okfoo hook            # post-commit sync, pre-commit validate
okfoo watch           # polling sync
```

Serve it to an agent:

```bash
okfoo mcp --bundle .okf/knowledge
okfoo agent apply     # Cursor / Claude Code / Codex
okfoo dashboard       # http://127.0.0.1:8765
```

## Learn more

- [CLI reference](CLI.md) — every command and flag.
- [Architecture](ARCHITECTURE.md) — modules and data flow.
- [Performance](PERFORMANCE.md) — benchmarks, caches, HNSW decision.
- [Releasing](RELEASING.md) — PyPI trusted publishing.
- [Porting](PORTING.md) — Python vs. Go decision and parity.

## License

MIT. Upstream notices and lineages are in
[`ATTRIBUTION.md`](https://github.com/nachoverdon/okfoo/blob/master/ATTRIBUTION.md)
and `LICENSES/`.
