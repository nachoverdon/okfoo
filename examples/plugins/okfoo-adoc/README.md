# okfoo-adoc (example plugin)

Registers an AsciiDoc importer and an 8-dimension hashing embedder.

```bash
pip install -e examples/plugins/okfoo-adoc
okfoo add chapter.adoc
okfoo vector index --embedder hash-8   # if you want the example embedder
```

The plugin is loaded through the `okfoo.plugins` entry-point group.
