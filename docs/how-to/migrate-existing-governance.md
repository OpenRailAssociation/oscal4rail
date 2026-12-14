# How-To: Start from Existing Documents

Many requirements exist today as PDF or Word documents. This guide shows how to use them as
a **starting point** for a catalog. Whatever produces the first version (copying by hand, a
script, text extraction, an AI assistant), the result is a **draft**. A draft is never
published directly: it becomes a catalog only after the governance owner has checked it
against the source and approved it, through the normal authoring process
([How-to: author and publish a catalog](./author-a-catalog.md)).

After the first publication the catalog is the leading version. The old document is no
longer edited; documents for readers are generated from the catalog
([How-to: generate documents](./generate-documents.md)).

## Overview

```
Existing governance                →    OSCAL4Rail
─────────────────                       ──────────
PDF regulation document            →    OSCAL Catalog (one .yaml file)
Chapter / section                  →    Group + Control
Rule text (verbatim)               →    control.parts[statement]
Implementing provisions            →    control.parts[guidance]
Applicability table                →    control.props[applicability]
Transition document                →    catalog.back-matter.resources
Version number                     →    catalog.metadata.version
```

## Decision: What becomes a Control?

A control is **one numbered requirement** of the source, the smallest unit that the
source itself identifies. Use this checklist:

- [ ] Does the requirement have its own chapter number in the source? → **its own control**, ID from that number
- [ ] Does one paragraph hold several obligations, conditions or exemptions? → **one control**; the statement stays verbatim, and the obligations become rules ([How-to: make requirements machine-evaluable](./make-rules-machine-evaluable.md))
- [ ] Is the text an explanation or an example belonging to a requirement? → **`guidance` part** of that control

## Step 1: Inventory your sources

List all relevant documents, with the owner of each:

| Document | Type | Version | Owner | URL / Storage |
|----------|------|---------|-------|---------------|
| Main standard | PDF | v1.0 | ... | ... |
| Implementing provisions | PDF | 2025-12 | ... | ... |
| Applicability matrix | XLSX | 2025-12 | ... | ... |
| Transition document | PDF | 2024-06 | ... | ... |

Record the exact version of each source; the owner later checks the draft against exactly
that version.

## Step 2: Define your catalog prefix

Choose a short, unique, lowercase prefix:

| Standard | Prefix | Example control ID |
|----------|--------|-------------------|
| Example IT Guideline (internal) | `itg` | `itg-1.3` |
| Information security policy (internal) | `isp` | `isp-4.2` |
| Industry standard you implement | its usual short name, e.g. `std` | `std-3.1.2` |

Rule: `<prefix>-<chapter.section>`; never a page number.

## Step 3: Get the text out of the document

Text extraction helps to find the structure and saves typing. For a PDF, for example with
[markitdown](https://github.com/microsoft/markitdown):

```bash
pip install 'markitdown[pdf]'
markitdown your-regulation.pdf > fulltext.txt
grep -n -E "^[0-9]+\.[0-9]+ +[A-ZÄÖÜ]" fulltext.txt | grep -v '\.\.\.\.'
```

Which headings appear at the start of a line depends on the markitdown version and the
PDF layout; check the list against the table of contents of the document.

Extracted text is not yet the requirement text: page headers, footers, tables and
hyphenation end up in the middle of sentences. Copy each statement into the draft and
compare it with the document.

An AI assistant may do this copying and build the YAML structure. The limits of
[How-to: author a catalog, step 3](./author-a-catalog.md#step-3-use-an-assistant-within-limits)
apply: the assistant copies, it never rephrases.

## Step 4: Map the other documents

| Document type | Integration |
|---------------|-------------|
| Main regulation | `statement` part (verbatim) |
| Implementing provisions | `guidance` part in the relevant control |
| Annex with examples/templates | `guidance` part |
| Transition document | `back-matter` resource |
| Cross-reference to other standards | `back-matter` resource |

## Step 5: Applicability

If the source has an applicability matrix (who must comply with what), take it over
value by value:

```yaml
props:
  - name: applicability
    ns: https://github.com/OpenRailAssociation/oscal4rail/ns
    value: mandatory   # the obligation word used by the source
    class: "<context>"
    remarks: "optional: distinction between mandatory/recommended contexts"
```

If there is no formal matrix, the obligation per context is a decision of the owner. An
editor or an assistant may **propose** values from the wording ("must" → `mandatory`,
"should" → `recommended`, or the equivalents in the source language); mark them as
proposals for the owner's review.

## Step 6: Check the draft against the source

Before the owner reviews, check mechanically that every statement occurs in the source
text. A small script for that (keep it in your repository):

```python
"""Draft check: is every statement of a catalog found verbatim in the extracted source text?

Usage: python3 verbatim_check.py <catalog.yaml> <source-fulltext.txt>
Whitespace (line breaks, double spaces) is normalised on both sides; everything else
must match character by character. A hit is not a sign-off: the owner still reads every
control. A miss means the statement was changed, mis-extracted or comes from elsewhere.
"""
import re
import sys

import yaml


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


def controls(groups):
    for group in groups:
        yield from group.get("controls", [])
        yield from controls(group.get("groups", []))


catalog = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))["catalog"]
source = norm(open(sys.argv[2], encoding="utf-8").read())
missing = 0
for control in controls(catalog["groups"]):
    for part in control.get("parts", []):
        if part["name"] == "statement":
            found = norm(part["prose"]) in source
            missing += not found
            print(f"{'found  ' if found else 'MISSING'} {control['id']}")
sys.exit(1 if missing else 0)
```

Expect misses. In a test with a catalog taken over from a published standard (the
[BS-KI proof-of-concept catalog](../../catalogs/bs-ki/de/bs-ki-de.yaml) of this project, text extracted
with markitdown 0.1.9), the script found 25 of 42 statements. Most of the 17 misses are
caused by page headers and table fragments that interrupt the sentence in the extracted
text. Some point to real deviations in the catalog: a statement that runs on into the
heading of the next chapter, or table cells and list markers in a different order than in
the document. The script cannot tell these cases apart; the owner can. Every `MISSING` is a
control the owner compares with the original document, line by line.

## Step 7: Hand the draft to the authoring process

From here, the draft follows [How-to: author and publish a catalog](./author-a-catalog.md),
steps 4 to 8: validate, generate the review document, owner review and approval, merge.
The owner reads the generated document side by side with the original document; only
after the approval is the catalog published.

Later versions of the regulation are changes to the catalog in Git, reported by the change
tool, not new extractions that overwrite it
([Change Impact layer](../reference/change-format.md)). If the source document of a
regulation you do not own changes (for example an upstream standard), extracting the new
version again is a new draft, and the comparison with the published catalog shows what
changed:

```bash
python3 tools/change.py --from catalogs/my-catalog.yaml --to drafts/my-catalog-v2.yaml --summary
```

## Common Pitfalls

| Pitfall | Solution |
|---------|----------|
| Publishing the extracted draft | A draft is published only after the owner's review and approval |
| Paraphrasing or "cleaning up" rule text | Copy verbatim; only fix extraction artefacts (page headers, hyphenation), and let the owner confirm |
| Using page numbers as IDs | Use chapter numbers; they are stable |
| Splitting one paragraph into several controls | Keep the source's numbering; express several obligations as rules |
| Forgetting annexes | Integrate as `guidance` or `back-matter` |
| Editing the old document after publication | The catalog is the leading version; generate documents from it |
