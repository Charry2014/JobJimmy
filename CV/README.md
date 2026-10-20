# CV tooling reference

New here? Start with the [user documents guide](../Documentation/Documents.md).
This page is the detailed command and format reference. Personal baselines and
compatible cover-letter ODTs are never part of the public distribution; in this
workspace they exist only in the attached private vault under
`JobSearch/Templates/`. `JobSearch/` is gitignored, so ignore-aware tools
(`glob`, `grep`, `rg` without `--no-ignore`) report no files there — locate
templates with `ls`/`find` or the exact documented path, and never conclude from
a glob that a template is missing.
Follow `.kilo/skills/tailor-cv/SKILL.md` or
`.kilo/skills/write-cover-letter/SKILL.md` for the ordered agent workflows.
Each user supplies their own ODT CVs containing the desired substantive
content and layout; this vault has separate VP/CTO/Director and
engineering manager/team lead variants, not public defaults. See
[Locating CV and cover-letter templates](../AGENTS.md#locating-cv-and-cover-letter-templates)
in root `AGENTS.md` for the canonical inventory.

The reference CVs retain the source documents' section order, headings and
wording. Start with the reference closest to the role:

- The extracted personal baselines live in the private repository's
  `JobSearch/Templates/`, each as a reference Markdown plus its matching
  document template ODT (currently `VP-CTO` and `Manager`). `CV/References/`
  in this workspace is reserved for non-personal reference copies and its index
  may be empty.

A second workflow builds the complete document from the `CV Template.ott` token
template: the user's personal master `.odt` supplies identity, contacts,
photograph, LinkedIn link, education, languages and hobbies, and
`CV/Scripts/populate_cv.py` fills only the tailored body. See
[[CV/Templates/CV-Template-Population-Agent-Instructions]] and
[[Documentation/CV-Automation-User-Template-Setup]].

## Professional knowledge base

Start with [[Knowledge/Overview|the professional personality and working profile]]
when tailoring a CV. It connects working style and career direction to supported
experience, with [[Knowledge/CV-positioning|guidance for executive and managerial positioning]].
Use [[Knowledge/Writing-guide|the character writing guide]] for CV bullets
and cover letters, with [[Knowledge/Reasoning-profile|analytical habits]] as
additional context. Original supplied reflections are preserved under
`JobSearch/Knowledge/Sources`.
Maintain [[Knowledge/Gaps-and-mitigations|skill gaps and mitigating experience]]
as new facts emerge; this is a learning resource used across applications.
Read [[Knowledge/Evidence-and-sources|the evidence boundaries]] before expanding
claims; the knowledge base informs drafting and is not inserted automatically.

## Files

| Folder | Contents |
| --- | --- |
| `References` | Extracted, editable Markdown reference CVs |
| `Knowledge` | *Moved* — the personal knowledge base lives in the private repository at `JobSearch/Knowledge/` (curated profile, career evidence, role preferences and source snapshots) |
| `Templates` | Matching CV document templates and the cover-letter template/Markdown starter |
| `Rendered` | Non-personal documentation only; personal recreations belong in `JobSearch/Outputs/Baselines/` |
| `Scripts` | Extraction, rendering, alignment, layout and PDF comparison tools |
| `Validation` | Non-personal documentation only; personal validation belongs in `JobSearch/Outputs/Baselines/` |

After initial extraction from a supplied source document, rendering needs only
the Markdown file and matching template.

All references share the same main sections: Profile, Expertise & Achievements,
Work Experience, Education, Languages, and Sports & Hobbies, preceded by the name,
positioning statement and contact details. Existing job titles, dates, wording
and numbers are retained without editorial corrections.

## Layout rules

Follow [[CV/Style-guide|the CV layout and style guide]] for every tuned version.
The page allocation for each baseline is recorded privately in
`JobSearch/Templates/<baseline>-layout-pages.json`; the public
`CV/Templates/layout-pages.json` is only a synthetic default.
Bullet counts and text length may vary within that structure. Avoid repetition,
crowding and more than five empty body-text lines at the bottom.

## Edit and render

Review and correct the Markdown text with the user first. Do not render ODT/PDF
for each wording revision. Render only once the user confirms the text is correct
or requests rendering, then validate layout. Existing previews become outdated
when the Markdown changes.

Extracted-reference drafts retain the selected baseline's hidden `cv:pNNN`
comments from the first draft onward. Edit the text inside them; Obsidian reading
view hides the comments. The same reviewed file is the build input. Existing
plain drafts use the explicit migration below, once, before routine builds.
Use the validated build command below for final ODT/PDF production.

Never write a CV from scratch: always start from the closest reference. Copy the reference into `JobSearch/Applications/<application-slug>/CV/<application>.md`. Choose exactly one
reference and use its text as well as its matching formatting template. Do not
start from another application's draft or blend references. Preserve the vast
majority of the original wording and detail, making small changes only to
specific points supported by the job description. Leave unrelated text alone.
Do not rewrite the profile, systematically reword bullets, add/remove substantive
content, change layout or replace sections. Ordinary tailoring permits small
wording edits and reordering existing bullets within their sections.
A request for a tailored draft does not authorise substantial rewriting.

Follow the minimal-edit rules in [[CV/Style-guide]]. Apply required voice/tense
corrections minimally. Keep the lightly tailored source Markdown before translation,
and translate it faithfully without reframing or substantial shortening. Review
every changed block against the chosen reference and record the baseline and
specific tailoring changes in the activity note. Preserved block IDs alone do
not prove fidelity to the reference.

Before drafting, identify the language of the job description and the
application instructions. If the main advert is in a foreign language, the final
CV and cover letter use that language. For German applications, first draft and
revise both texts in English with the user, then translate the agreed sources
and review German before rendering. Retain English sources separately; follow
[the staged workflow](../Documentation/Agent-Reference/Documents.md#english-drafting-before-german-translation).
For mixed-language adverts, use the
application instructions and explicit document requirements to decide. Record
the code in the linked research note's `document_language` property and the
evidence under **Research notes**; CV and letter steps reuse it. Resolve
genuinely conflicting instructions before drafting. Preserve the reference as the baseline
and make targeted, surgical changes in the copy, then render it with the matching
template:

```sh
tools/py CV/Scripts/cv.py render JobSearch/Templates/<baseline>.md JobSearch/Templates/<baseline>.odt JobSearch/Outputs/Baselines/<baseline>.odt
```

For tailored documents use the validated build command below, which creates
both ODT and PDF in the application's flat `CV/` folder. Retain and link both
outputs when recording the prepared CV. The low-level command above is for
baseline/template diagnostics only.

The output-path guard rejects generated documents in the public workspace and
prevents private-input outputs escaping `JobSearch/`, including through symlinks.
Keep personal layout configuration under `JobSearch/Templates/` and pass
`check_layout.py --config` explicitly. Never add real employer headings to the
shared `CV/Templates/layout-pages.json`.

### Application CV filenames

Keep application CV folders easy to scan by using a compact slug for every artifact:
`YYYY-MM-company-position`, including the date, company and meaningful position
abbreviation. Aim for a base slug of about 30 characters, then append a short
artifact suffix such as `-draft`, `-blocks`, `-de`, `-proposed`, `-review` or
`-layout`. The final submission PDF is the deliberate exception: `<Your Name> - CV.pdf`.

### Application CV source control

In each application's flat `CV/` folder, commit the source Markdown and the final
ODT/PDF documents (including the final `<Your Name> - CV.pdf`). Generated JSON
reports (`*-blocks-report.json`, `*-layout.json`) and intermediate/test renders
carrying `-proposed`, `-preview`, `-review` or `-test` are ignored by Git and
should be regenerated rather than committed. Personal baseline renders and reports belong under `JobSearch/Outputs/Baselines/`.
Public `CV/Rendered/` and `CV/Validation/` may contain only non-personal
documentation; public templates and references must be genuinely blank or synthetic.
Commands run from the JobJimmy project root and need Python 3; extraction and
rendering use no third-party libraries. Existing output files are replaced, so
use a new filename for versions you want to retain. The renderer refuses to
overwrite its template.

## Validated document builds

Use one local build command after wording approval:

```sh
JOBJIMMY_PY_WITH="pymupdf==1.26.7" tools/py CV/Scripts/build_documents.py \
  JobSearch/Applications/<application-slug>/CV/<document>.md \
  JobSearch/Templates/<profile>-build.json \
  JobSearch/Applications/<application-slug>/CV/<document>.odt
```

The examples pin the tested PyMuPDF version so dependency resolution is repeatable.
The PDF uses the same stem. The source is never rewritten. The command builds
in a temporary private directory, exports with an isolated LibreOffice profile
and a 120-second timeout, checks PDF text multiplicity against ODT text, then
publishes both outputs. A write failure triggers rollback of the pair. This is
not a filesystem-wide atomic transaction: interruption during publication still
requires rerunning the build. Validation failure leaves the previous pair intact;
those files are outdated when the source changed and must not be reported as a
successful current build. Temporary documents and profiles are removed.

A private build profile is established once per validated template/language, not
invented during rendering. Paths in it are relative to the profile. SHA-256 pins
bind the profile to the reviewed template and configuration bytes; after a
Writer/template edit, validate the profile again before updating the pins.
A synthetic extracted-CV profile has this shape (replace the placeholder hashes
and calibrate the rectangle against the actual baseline locally):

```json
{
  "schema": 1,
  "kind": "cv",
  "template": {"path": "baseline.odt", "sha256": "<64-hex-digest>"},
  "layout": {"path": "baseline-layout-pages.json", "sha256": "<64-hex-digest>"},
  "pages": 3,
  "tagline": {
    "block": "p001", "max_chars": 50, "max_lines": 3,
    "page": 1, "rect": [40, 70, 550, 140]
  }
}
```

The tagline ID is specific to the template. The rectangle uses PDF points in
`[left, top, right, bottom]` order, measured from the top-left. It reserves that
area exclusively for the tagline. Bounds, rendered line count, source-line
character count and text completeness must all pass. Do not shrink fonts or
relax limits to accommodate an oversized draft. The existing page-allocation
and bottom-space checks also run and are hard gates.

For the personal-master workflow use `"kind": "master"`, pin the personal master
as `template`, and omit `tagline.block`: the existing YAML `taglines` list supplies
that field. The 50-character phrase maximum and two/three-phrase count are hard
errors even when calling the low-level population renderer without `--strict`.
Other editorial population budgets remain warnings.

A letter profile uses `"kind": "letter"`, the same `template` pin, an `anchors`
pin shaped like `template`, and optionally `"identity": "letter-identity.json"`.
It does not use `layout`, `pages` or `tagline`: one page is mandatory. Keep a
separate profile for each language. Pinning the template and anchors makes their
existing positional interface version-specific and prevents unnoticed drift.
Profile JSON, hashes, identity and all actual files stay in the private vault.

PDF text verification detects missing/duplicated expected word tokens, including
Unicode compatibility normalisation. It is not semantic or visual proofreading
and does not prove reading order. Field rectangles add geometry checks for the
CV tagline; human local review remains necessary for typography and all other
fields. Low-level render/export commands remain available for template setup and
diagnostics; they are not the final-build workflow.

## Cover letters: plain Markdown to ODT/PDF

Keep exactly these eight English `##` headings, regardless of the letter's
language: `Sender`, `Date`, `Recipient`, `Subject`, `Salutation`, `Body`, `Closing`,
`Signature`. Use plain prose, blank lines between body paragraphs, and one line
for date, subject, salutation and closing. No YAML, lists, links or inline Markdown.
`cover_letter.py init` creates a starter without overwriting an existing source.
Use `{{local sender}}` and `{{local signature}}` for local identity insertion.

Build with the language-specific profile above. It inserts identity locally,
merges the exact approved fields, exports, and validates the PDF. If the letter
exceeds one page, the build automatically retries once by removing only the
single blank paragraph between Subject and Salutation. If the gap is absent or
it still overflows, the build fails and wording/layout needs human review.
Do not edit prose or search for additional whitespace during rendering.

### Local cover-letter identity insertion

The optional profile `identity` names the local JSON with `Sender` and `Signature`
arrays. The signature must include name, phone and email. Validate it locally
using `cover_letter.py check-identity`; never print it into hosted context.
The source remains the editable prose file, with placeholders. ODT/PDF contain
the locally inserted identity. Complete source letters can omit `identity`.
The legacy `hydrate-identity` command remains available for an explicitly needed
complete Markdown copy and refuses overwrite; routine builds do not need it.
The low-level `export-pdf` now replaces a prior PDF only after a successful
one-page export, but use the build command to keep ODT and PDF consistent.

## Start from plain Markdown (`align_md.py`)

Routine rendering uses approved block Markdown, without fuzzy alignment. Existing
plain drafts can be migrated with a reviewed binding JSON:

```sh
tools/py CV/Scripts/align_md.py <private-draft.md> <private-template.odt> \
  <private-blocks.md> --bindings <private-bindings.json> --report <private-report.json>
```

The JSON has `fields` mapping each template unit ID to a list of zero-based
source-unit indices, and `fixed` explicitly listing units inherited unchanged.
A consecutive bullet run uses its comma-joined block IDs as the key. Example:
`{"fields":{"p000":[0],"p001":[1,2],"p003,p004":[3]},"fixed":["p002"]}`.
Indices refer to `parse_source` units (headings, paragraphs and bullet runs), not
source lines. Every source unit must be consumed exactly once in order; every
template unit must be bound or fixed. Multiple prose units join with explicit
line breaks only when the binding requests it. A tagline never absorbs a
neighbour automatically. Binding review is a migration step before approval;
retain the resulting block IDs for subsequent edits.

`--migration-preview` offers the old fuzzy matching as a review aid only. It
marks the result `UNAPPROVED CV MIGRATION` outside the blocks, so the renderer
rejects it. Inspect all drops, fallbacks and placements locally through the
privacy workflow; correct the mapping and obtain approval before removing the
marker. A successful preview command is never permission to render. The old
multiline absorption and title-subtitle deletion have been removed.

## Translate a CV

`CV/Scripts/translate.py` sends selected, locally tokenised CV block text to an
OpenRouter chat-completions model under a required private privacy policy. H1
identity headings, contacts, empty blocks and configured keep-blocks stay local. It preserves frontmatter, block IDs, comments,
heading and bullet prefixes, `<br>` markers and tabs, then writes a sibling file
with a `-de.md` suffix by default (English into German only; other language pairs require implementation changes,
not merely a different guidance file). Translation runs on the block-marked
folded file (`<application>-blocks.md`), not on the plain draft, so the structure
and the ODT mapping survive. The translated Markdown can be reviewed and rendered
with the normal workflow; translated text may require layout revisions before use.
Deliberately emptied blocks (an unused bullet slot emitted by `align_md.py`) are
left empty rather than being translated.

Set the OpenRouter API key and the model identifier in the environment. The model
identifier is intentionally configurable so an available model can be selected
without changing the script:

```sh
export OPENROUTER_API_KEY='your-openrouter-key'
export OPENROUTER_MODEL='<provider>/<model-id>'
JOBJIMMY_PY_WITH="certifi" tools/py CV/Scripts/translate.py JobSearch/Applications/<application-slug>/CV/<application>-blocks.md \
  --privacy-policy JobSearch/Templates/translation-policy.json
```

`OPENROUTER_API_KEY` is the only secret required. `OPENROUTER_MODEL` selects the
model exposed by OpenRouter and is required. As an alternative to exporting the
variables, copy `.env.example` to a Git-ignored `.env` at the project root; the
script uses those values only when the same variable is not already set in the
environment. Requests use OpenRouter reasoning
effort `high` to improve nuanced CV translation; requests require a reviewed policy naming approved models/providers, kept blocks
and explicit redaction values. Attribution headers are not sent. See `PRIVACY.md`
for policy JSON, enforced ZDR/no-fallback routing and remaining limitations. Use `--output` for another destination, `--force` to replace
an existing translation, or `--model` to override the selected model for one
invocation. The script rejects responses that change block order, bullet
counts, line wrapping, `<br>` markers or tabs.

Read [[PRIVACY|the privacy review]] before using external translation.

### Translation guidance and glossary

The default guidance file is `CV/Translation/german.json`. It is a versioned,
human-editable JSON profile containing:

- `style_instructions` — sentence-level editorial rules for the target language.
- `glossary` — source terms mapped to preferred target-language wording.
- `preserve_terms` — names and technical terms that should remain unchanged.
- `avoid_terms` — recurring literal translations or wording patterns to avoid.
- `notes` — maintenance notes for future translation edits.

The guidance profile is tokenised using the same private redaction values and sent with each request and takes precedence over
generic translation choices. Add generic recurring corrections to this file. Personal terminology, employer
names and identifying notes belong in a private guidance file under
`JobSearch/Templates/`, selected with `--guidance`. Use another profile for a specialised
workflow with `--guidance path/to/guidance.json`, or set
`OPENROUTER_TRANSLATION_GUIDANCE` to choose it by default. Keep guidance focused:
terms should describe wording preferences, not introduce facts or alter CV claims.

Each paragraph or bullet is enclosed in invisible `<!-- cv:pNNN -->` and
`<!-- /cv:pNNN -->` comments. These stable identifiers connect the text to its
original paragraph, list, table cell and styles. Obsidian displays the normal
headings and text in Reading view. Keep the comments and block order intact.

- Edit text inside blocks. Preserve heading markers (`#`, `##`, `###`) and bullet
  prefixes (`- `), which identify the existing structure.
- Keep each paragraph or bullet on one source line; use `<br>` for an intentional line break.
  Obsidian's visual line wrapping is fine. Tabs in employment/education lines
  represent the source's tab alignment.
- This preserves the section structure; it is not a general Markdown converter.
  Markdown bold, links and other new markup inside blocks are not interpreted:
  they would print literally. Original inline styles remain in the template.
- A bullet block may contain zero, one or multiple `- ` lines. Add lines inside
  the same block to add bullets at that location, or clear its contents to remove
  the bullet. Keep the start/end comments even when empty. Added bullets inherit
  the existing list and paragraph style; layout-only page breaks are preserved.
- Keep section headings, employer order and block IDs fixed. Make only surgical
  changes: tighten or rephrase text, reorder relevant bullets within their section,
  and add an occasional bullet inside an existing bullet block when an important
  requirement needs explicit coverage. Stay close to the original template in
  structure, chronology, scope, overall voice and most original wording; the minimal-edit rules above apply even when all block markers are retained.
  The renderer rejects missing, duplicated, reordered or mismatched block markers
  instead of losing text.
- To change other document structures or underlying typography, edit a working
  ODT in Writer and extract a new template/reference pair.
- It also rejects prose outside blocks. Keep tuning discussion in a separate note.
- Longer wording can change pagination. Inspect the rendered document/PDF before
  using it for an application. A baseline round trip does not guarantee the layout
  of subsequently edited text.

Once the user says the CV is good to go, create the final `<Your Name> - CV.pdf`
copy in `JobSearch/Applications/<application-slug>/CV/` with the local
`CV/Scripts/prepare_send_files.py` script (see
`.kilo/skills/prepare-send-files/SKILL.md`). It reads the user's name from the
private identity JSON and never prints it, so the agent does not need the name.
Do not add the company, role, date, variant or any other suffix to this filename.
Keep the editable ODT and review PDF in the
application's flat `CV/` folder. Link the final PDF from the application's CV
field and record a `document-added` activity with a link in `documents`.
Never invent achievements or change factual dates/numbers to fit an advert. If a
requirement is not supported by the evidence, leave it out or frame the adjacent
experience honestly rather than forcing a new claim.

For example, one original bullet block can hold two points:

```markdown
<!-- cv:p026 -->
- First relevant achievement.
- A separate achievement with distinct supporting evidence.
<!-- /cv:p026 -->
```

Use the ID from the existing block; do not copy this example over another ID.
To remove both points, leave only the two marker lines with an empty line between.

## How the template works

The common renderer supports multiple ODT template variants because supplied
files may have different paragraph counts and detailed formatting. Each template
variant reproduces its source document without forcing it into another's layout;
check the block count in each template's mapping.

Each template is an ODT package with text placeholders and an embedded
`cv-template.json` mapping. It preserves the original styles, tables, list
structure, images, anchored icons, links, spacing and page settings. The mapping
includes baseline text for matching edits to the original style runs; it is
formatting reference data, not a second place to edit the CV. Markdown supplies
the output text. Unchanged text retains its exact XML representation. Inserted
or replaced text uses the style run at the edit location; large rewrites may
need a visual typography check. Image accessibility descriptions are retained in
the ODT, but excluded from the extracted CV prose.

The renderer removes template metadata and placeholders from its output. Cached
thumbnails are removed rather than carrying an outdated preview into a tuned CV.
Templates themselves contain placeholders and are not documents to submit.

## Re-extract from a document template

Use fresh output paths to avoid overwriting a tuned reference:

```sh
tools/py CV/Scripts/cv.py extract '/path/to/source.odt' JobSearch/Templates/New.md JobSearch/Templates/New.odt --variant new
```

The extractor is designed for supplied Writer CV documents, not arbitrary ODT
files with text boxes, tracked changes, headers or other unfamiliar structures.
Review the extraction and run round-trip validation for any new source layout.
`.ott` files can be used directly as the extraction source; extract into a
working `.odt` template as usual.

## Validation

See [[CV/Validation/Report|the validation report]]. A validated recreation
matches the original document XML structure and retained package entries, and
its PDF pages are pixel-identical at 144 dpi when rendered with the same
LibreOffice installation.

Structural comparison for an unchanged round trip:

```sh
tools/py CV/Scripts/cv.py validate '/path/to/original.odt' JobSearch/Outputs/Baselines/recreated.odt
python3 -m unittest discover -s CV/Scripts -p 'test_*.py' -v
```

Render originals and outputs to PDFs using LibreOffice:

```sh
soffice --headless --convert-to pdf --outdir JobSearch/Outputs/Baselines '/path/to/original.odt' JobSearch/Outputs/Baselines/recreated.odt
```

Compare PDFs with `CV/Scripts/compare_pdfs.py` (optional PyMuPDF dependency):

```sh
JOBJIMMY_PY_WITH="pymupdf" tools/py CV/Scripts/compare_pdfs.py JobSearch/Outputs/Baselines/original.pdf JobSearch/Outputs/Baselines/recreated.pdf --report JobSearch/Outputs/Baselines/comparison.json
```

The script checks page count, page size, extracted text and rendered
pixels on every page. A different LibreOffice/font environment may render
originals differently, so compare original and recreated documents using the
same environment.

Layout preflight for tuned PDFs (separate from baseline fidelity comparison):

```sh
JOBJIMMY_PY_WITH="pymupdf" tools/py CV/Scripts/check_layout.py JobSearch/Outputs/tailored.pdf --report JobSearch/Outputs/tailored-layout.json
```

More than five estimated blank body-text lines on any page is an underfill
finding, not an invitation to alter page breaks or invent filler. Inspect the
page and compare with the unchanged matching baseline PDF rendered under
`JobSearch/Outputs/Baselines/` using the same environment and layout settings.
Whether or not the baseline is also sparse, pause for the human to accept the
unused space explicitly or return to the Markdown content phase for relevant,
sourced additional detail and a new review. Rerender after approval; keep the
preflight failure visible if the underfill is accepted as an exception.

The preflight is a review aid; final acceptance also requires visual and
editorial review. Page allocation expectations come from the private
`JobSearch/Templates/<baseline>-layout-pages.json` passed with `--config`; without it
the synthetic `CV/Templates/layout-pages.json` default applies.

## Jev assessment checks

`Scripts/jev_check.py` provides advisory fit and final-Markdown coverage checks.
See [Jev checks](../Documentation/Jev-Checks.md) for commands, anonymous input
preparation, report semantics and the editable `Jev/requests.json` defaults.
The CV and letter are assessed separately before identity restoration; this
check does not render or modify either document. Python's standard library is
sufficient; live requests require `OPENROUTER_JEV_API_KEY` and `--send`.
