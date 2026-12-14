<!--
SPDX-FileCopyrightText: 2026 DB Systel GmbH
SPDX-License-Identifier: Apache-2.0
-->

# Multilingual model: worked example

Synthetic, illustrative example for the multilingual model specified in
[`docs/reference/catalog-format.md` §8](../../docs/reference/catalog-format.md).
The regulation `example` is invented; all prose is placeholder filler, not a quoted
requirement and not a machine translation (Framework ≠ Content,
[ADR-007](../../docs/adr/ADR-007-tooling-foundation.md)).

## The governing invariant

Multiple language versions are the **same** requirement, expressed in different
languages, never an additional requirement. Identity lives in the stable,
chapter-based control ID, not in the text. The author decides which languages exist
(any [ISO 639](https://www.iso.org/iso-639-language-code) code), and the governance
owner verifies that each language version faithfully expresses the same rule
(Meaningful Human Control). The framework only provides the option and keeps the
sameness verifiable.

When versions can drift, the owner may mark **which language governs** with an
optional `reference-language` prop (catalog format §8.2): a single
[ISO 639](https://www.iso.org/iso-639-language-code) code, or the sentinel `all`
when every version is equally authoritative (e.g. an EU act). It is a marker only —
the framework never translates or derives controls from it. In these synthetic
files both the German and the French side carry `reference-language=de`, i.e.
“available in DE/FR, master = DE”.

## Files

| File | Shows |
|---|---|
| `example-de.yaml` | German file; `language=de`; `reference-language=de` (§8.2); `links rel=alternate` to the French sibling |
| `example-fr.yaml` | French file; **same** control ID `example-1.1`; `reference-language=de` (DE governs); back-link to German |
| `example-de-to-fr.mapping.yaml` | NIST Control Mapping (`relationship: equivalent`) for the exception where a language version numbers chapters differently |

A catalog carries one language; a regulation in several languages is one catalog per
language, referencing each other (catalog format §8.4). Whether a regulation is carried in more
than one language at all is the owner's choice, and a catalog without `alternate` links is
monolingual. `tools/validate.py --strict` follows the `alternate` links and fails if one points to
a missing file, to something that is not a catalog, or to a catalog in the same language
(§8.7).

## Verification (official OSCAL toolset)

Validated and round-tripped with [compliance-trestle](https://github.com/oscal-compass/compliance-trestle)
against the pinned NIST OSCAL 1.2.3 model:

```bash
. .venv/bin/activate
pip install compliance-trestle
python - <<'PY'
from trestle.oscal.catalog import Catalog
from trestle.oscal.mapping import MappingCollection
from pathlib import Path
import yaml, tempfile

def roundtrip(model, path, root):
    obj = model.model_validate(yaml.safe_load(open(path))[root])
    with tempfile.TemporaryDirectory() as d:
        for suffix in ('.json', '.yaml'):
            p = Path(d) / f'x{suffix}'
            obj.oscal_write(p)
            assert obj == model.oscal_read(p), f'lossy at {suffix}'
    return 'valid + lossless (yaml<->json)'

print(roundtrip(Catalog, 'example-de.yaml', 'catalog'))
print(roundtrip(Catalog, 'example-fr.yaml', 'catalog'))
print(roundtrip(MappingCollection, 'example-de-to-fr.mapping.yaml', 'mapping-collection'))
PY
```

The language carrier is `prop[name="language"]`, which exists identically in the
XML, JSON, and YAML serializations, so it survives format conversion. YAML is the
leading format; YAML to JSON and back is lossless with the official toolset. XML
output, when needed, is produced from the JSON model with NIST’s own XML/JSON
converter.
