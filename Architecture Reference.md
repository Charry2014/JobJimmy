# JobJimmy Architecture Reference

Contents: [[#Purpose]] · [[#How it works]] · [[#Interfaces to other projects]] · [[#Key components]] · [[#Internal interfaces]] · [[#Data flows]]

## Purpose

JobJimmy supports a private Obsidian job-search vault with reusable public
workflows and local document tooling. The user approves factual content and
submits applications. Rendering assembles approved text without editorial changes.

## How it works

Markdown notes hold application state. CV drafts either retain extracted template
block IDs or use the personal-master body schema. Letters use eight named fields.
A validated private build profile binds those inputs to a specific template and
configuration. The local build renders temporary ODT/PDF files, validates content
and layout, and publishes the pair only on success. Wording errors return to review.

## Interfaces to other projects

The independent private `JobSearch/` repository owns all real records, identity,
templates and outputs. Obsidian edits Markdown. LibreOffice exports ODT to PDF
locally using an isolated temporary profile. PyMuPDF checks PDF text and geometry.
Optional remote drafting, translation and Jev checks use the privacy procedures
in [[PRIVACY]]; the document build makes no model calls.

## Key components

- `CV/Scripts/cv.py`: exact block-to-template ODT rendering.
- `CV/Scripts/align_md.py`: explicit binding migration for older plain drafts;
  fuzzy previews require separate approval and cannot be rendered as generated.
- `CV/Scripts/populate_cv.py`: personal-master body merge and tagline validation.
- `CV/Scripts/cover_letter.py`: named-field merge and local identity assembly.
- `CV/Scripts/build_documents.py`: pinned profiles, isolated export, content and
  tagline geometry validation, and paired publication with rollback on write failure.
- `CV/Scripts/check_layout.py`: CV page allocation and bottom-space preflight.
- `CV/Scripts/output_paths.py`: private artifact destination enforcement.

## Internal interfaces

Extracted templates embed `cv-template.json`; Markdown block IDs address its
slots exactly. Plain-draft migration bindings explicitly assign source units and
fixed inherited fields. Version-1 build profiles select `cv`, `master` or `letter`,
pin template/configuration SHA-256 hashes, and specify applicable page/field
constraints. The profile contract is in [[CV/README#Validated document builds]].
Letter anchor positions remain valid only for the pinned template version.

## Data flows

Approved private Markdown plus private template/profile enter a temporary directory
beside the intended output. Identity is inserted locally when requested. ODT text
is compared to PDF word multiplicities; CV tagline geometry and page layout are
checked. Successful builds replace the ODT/PDF pair. Validation failures retain
previous files as outdated; temporary artifacts are removed. Publication rolls
back on ordinary write errors but is not crash-atomic across two files. No source
Markdown is rewritten and no personal content is persisted in the public tree.
