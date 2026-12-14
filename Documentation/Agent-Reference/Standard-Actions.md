# Standard actions: the command card

Paths are relative to the public project root; run every command from there.
This is the one place that gives an agent the exact command, inputs, expected
output and stop rules for each routine JobJimmy step. The skills and
`PROCEDURES.md` say *when* and *why*; this card says *how*.

## Rules of use (mandatory)

1. **Do not look the commands up.** Never run `--help` or `-h` on a script in
   this card, never read a script's source to learn its flags, and never
   `grep` the repository for how to invoke it. The commands below are complete
   and current. A command that errors on a flag listed here is a defect to
   report, not a prompt to explore.
2. **Copy the command, replace only the `<placeholders>`.** `<slug>` is the
   application slug (`YYYY-MM-company-role`). `<baseline>` is the extracted
   CV baseline name (`VP-CTO` or `Manager`). Use the project-relative paths
   exactly as written.
3. **Always `tools/py`.** Never `python`, `python3` (except the two privacy and
   environment checks that name it), `uv run`, `uv venv` or `pip`. Never call
   `soffice`, `align_md.py`, `cv.py`, `check_layout.py`, `compare_pdfs.py` or
   `cover_letter.py` directly for a standard action: `jobflow.py` runs them,
   with the font environment and every check.
4. **Read only what the command prints.** Output is generic status: counts,
   `PASS`/`FAIL`, vault-relative paths. It never contains private values. If
   output looks wrong, use the stop table of that action; do not open private
   notes, originals, identity JSON or registries to investigate.
5. **User-owned flags need the user's word.** `--accept-fallbacks`,
   `--accept-layout`, `--replace` and `--language` are never added on your
   own initiative; each records a user decision.
6. **A step this card does not cover:** do not probe. Read the document the
   task-routing table in `AGENTS.md` names, or ask the user, and report that
   the card lacks the step so it can be added here.

## Conventions

| Item | Value |
| --- | --- |
| Application folder | `JobSearch/Applications/<slug>/` |
| Draft and output folder | `JobSearch/Applications/<slug>/CV/` (flat) |
| Safe bundle (what a hosted agent reads) | `JobSearch/Outputs/safe/<slug>/` |
| Where the writer saves drafts | `JobSearch/Outputs/safe/<slug>/out/` |
| Where you write note content for `update`/`records` | `JobSearch/Outputs/safe/<slug>/notes/` |
| Captured originals (never read) | `JobSearch/Outputs/inbox/<capture-id>/` |
| Redaction policy / identity / registry (never read or print) | `JobSearch/Templates/redaction-policy.json`, `letter-identity.json`, `redaction-tokens.json` |

Document file names in `CV/` (language `en`, or the German working source):

| Document | Draft (editable) | Rendered |
| --- | --- | --- |
| CV | `<slug>-cv-draft.md` (`-cv-draft-en.md` when the final language is `de`) | `<slug>-cv.odt`, `<slug>-cv.pdf`, `<slug>-cv-blocks.md` |
| Letter | `<slug>-cover-letter-prose.md` (`-prose-en.md` when final is `de`) | `<slug>-cover-letter.md` (hydrated), `.odt`, `.pdf` |
| German final | `<slug>-cv-draft-de.md`, `<slug>-cover-letter-prose-de.md` | `<slug>-cv-de.pdf`, `<slug>-cover-letter-de.pdf` (and `.odt`) |

`<slug>-…-preview.pdf` is a render that failed a check; it is never final.

## Index

| # | Action | Command |
| --- | --- | --- |
| 1 | Environment check | `python3 tools/check_env.py` |
| 2 | Capture advert | `tools/py CV/Scripts/jobflow.py capture --clipboard [--url <url>]` |
| 3 | Add a visible name | user runs `tools/py CV/Scripts/jobflow.py add-name` |
| 4 | Find existing records | `tools/py CV/Scripts/jobflow.py find <company-slug>` |
| 5 | Create records | `tools/py CV/Scripts/jobflow.py records <spec.json>` |
| 6 | Update a note | `tools/py CV/Scripts/jobflow.py update <slug> <note> --section "<H>" --from <file>` |
| 7 | Location fit | `tools/py CV/Scripts/location_fit.py assess --work-mode …` |
| 8 | Safe bundle | `tools/py CV/Scripts/jobflow.py bundle <slug> --baseline <baseline>` |
| 9 | Draft with the writer | `task` subagent `writer`, then step 10 |
| 10 | Restore drafts | `tools/py CV/Scripts/jobflow.py restore <slug>` |
| 11 | Jev check | `tools/py CV/Scripts/jev_check.py fit\|cv\|cover-letter …` |
| 12 | Render CV and/or letter | `tools/py CV/Scripts/jobflow.py render <slug> --cv <baseline> --letter` |
| 13 | Inspect rendered PDFs | human or approved local route, never upload |
| 14 | Record the work | activity note per `PROCEDURES.md` |
| 15 | Send-ready copies | `tools/py CV/Scripts/prepare_send_files.py …` |
| 16 | Redact or restore a single file | `tools/py CV/Scripts/redact_md.py prepare\|restore\|check …` |
| 17 | Public-repo gates | `python3 tools/privacy_screen.py`, unit tests |

Typical orders: **import** = 1, 2, (3), 4, 5, 6, 7, 6, 11 fit, 6. **Documents** =
8, 9, 10, (review and Jev 11), 8 again after user edits, … then 12, 13, 14.
**Send** = 15 only after both PDFs are approved.

---

## 1. Environment check

```sh
python3 tools/check_env.py
```

Run once at the start of an import (before reading anything private). Prints
python/uv/git/LibreOffice/private-tree status and `set`/`missing` for the keys.
Never prints values. Exit 1 only when python, uv or git is missing.

- A missing key is optional and blocks only its step (`OPENROUTER_API_KEY` /
  `OPENROUTER_MODEL`: German CV translation by script; `OPENROUTER_JEV_API_KEY`:
  live Jev). Tell the user the purpose and get a decision per missing key.
  Never ask for a key in chat.
- Private tree missing: stop only the private work; do not build a public
  substitute.

## 2. Capture an advert or recruiter email

The user copies the text to the clipboard first. Never accept the text in chat.

```sh
tools/py CV/Scripts/jobflow.py capture --clipboard --url <public advert URL>
tools/py CV/Scripts/jobflow.py capture --file <path>      # text saved in a file instead
```

`--url` is optional. Writes the verbatim original to the private inbox, adds
the contacts and email-header names it finds to the policy, and prints
`Captured N characters as <capture-id>`, `Redaction policy: added …`, and
`Safe copy: JobSearch/Outputs/inbox/<id>/advert-safe.md (… check PASS|FAIL)`.

- Read **only** the printed safe copy.
- `check FAIL` (exit 1): do not read the safe copy; tell the user which
  generic reason was printed and ask them to recapture or run step 3.
- "already contains privacy tokens or provider placeholders": the text was
  copied from a redacted source or from chat; ask for a fresh copy of the
  original.
- Link only, no text: follow `import.md` Step 3 (public fetch, leave
  `advert_captured` blank).

## 3. Add a name that is still visible in a safe copy

You cannot run this: it reads the name from the terminal. Tell the user:

> Run `tools/py CV/Scripts/jobflow.py add-name` in your own terminal and type
> the name when prompted.

Optional `--label ORG` (capital letters, default `PERSON`) and
`--capture <id>` (default `latest`). It re-prepares that capture's safe copy;
afterwards read the safe copy again (and rerun step 8 for bundles).

## 4. Find existing records

```sh
tools/py CV/Scripts/jobflow.py find <company-slug>
```

Prints `applications: …`, `company note: exists|none`,
`agency recruiter notes: N`. Run it for the employer and, for a recruiter
listing, the agency slug. Never list the private folders instead.

## 5. Create the linked records

Write the JSON spec (format in `.kilo/skills/create-application/references/import.md`
Step 5) to `JobSearch/Outputs/safe/<slug>/notes/records.json`, then:

```sh
tools/py CV/Scripts/jobflow.py records JobSearch/Outputs/safe/<slug>/notes/records.json
```

Prints one line per note: `application|research|company|recruiter:
created|exists|linked|none`, plus `advert: archived verbatim` and, when a
private working template differs, `template drift:` (report it to the user).
A rerun is a no-op. Error "advert URL is already recorded in application …":
enrich that application with step 6 instead.

## 6. Write or amend a note section or field

Write the section body (tokens such as `@@PERSON_04@@` allowed, copied from
safe copies) to a file under `JobSearch/Outputs/safe/<slug>/notes/`, then:

```sh
tools/py CV/Scripts/jobflow.py update <slug> research    --section "Research notes" --from JobSearch/Outputs/safe/<slug>/notes/research-notes.md
tools/py CV/Scripts/jobflow.py update <slug> application --section "Assessment"     --from JobSearch/Outputs/safe/<slug>/notes/assessment.md
tools/py CV/Scripts/jobflow.py update <slug> application --set fit=7
tools/py CV/Scripts/jobflow.py update <slug> research    --set document_language=en
tools/py CV/Scripts/jobflow.py update <slug> research    --section "Research notes" --from <file> --append
```

`<note>` is `application`, `research`, `company` or `recruiter`. `--section`
replaces the section (use `--level 3` for a `###` subsection, `--append` to add
to the end instead). `--set key=value` is repeatable and takes a lowercase key.
It restores tokens as it writes and never touches the archived advert. Prints
`<note> note updated: section 'X'; N field(s) set.`

Fields you set this way in a standard import: `fit` (integer 0–10),
`document_language` (lowercase ISO 639-1, from the advert prose and
instructions), `publisher_type`, and anything the user asks for. Never set
`status`, `date_applied` or `next_action` except as `PROCEDURES.md` says.

## 7. Location fit (import Step 7)

```sh
tools/py CV/Scripts/location_fit.py assess --work-mode <onsite|hybrid|remote|unknown> \
  [--office LAT,LON] [--office-days N] [--travel-percent N] [--in-accepted-region]
```

Quote only the banded distances and reasons it prints. Mapping to the fit table
row is in `import.md` Step 7. `check-config` (`tools/py CV/Scripts/location_fit.py
check-config`) validates the preferences without printing them.

## 8. Safe bundle

```sh
tools/py CV/Scripts/jobflow.py bundle <slug> --baseline <baseline>
tools/py CV/Scripts/jobflow.py bundle <slug>                       # letter only
tools/py CV/Scripts/jobflow.py bundle <slug> --baseline <baseline> --knowledge Overview --knowledge Evidence-and-sources
```

Run it before every draft or revision, and again after the user edits a
draft, so the writer sees their latest text. For a CV always pass `--baseline`
(restore compares the draft with it); repeat it for several baselines. Without
`--knowledge` all articles are included; the two voice guides are always added.

Prints `Safe bundle: JobSearch/Outputs/safe/<slug>/` then one line per file
(`PASS advert.md: N replaced`). Files: `advert.md`, `research.md`,
`application.md`, `company.md`, `knowledge/*`, `baseline/<name>.md`,
`drafts/*` and the empty `out/` folder.

| Output | Meaning and action |
| --- | --- |
| `WITHHELD <file>: reasons` (exit 1) | That file failed the local check. Do not read it; report the file and generic reason. Other files are still usable. |
| `UPDATED policy: N contact value(s) added` | Normal; contacts found in the sources were added to the policy. |
| `MISSING voice guides: …` | A voice guide does not exist. Do not draft; tell the user. |
| Error "Application or research note missing" | Run steps 4 and 5 first. |
| Error "Baseline X.md not found" | Wrong baseline name; use `VP-CTO` or `Manager`, or the user's own. |

## 9. Draft with the writer (one document per call)

First run the drafting model choice
(`Documents.md#choose-the-drafting-model`) once per request. Never draft the
text yourself; never put both documents in one call.

Call the `task` tool: `subagent_type: writer`, `provider: openrouter`, `model`
as chosen. The prompt contains exactly:

```text
Bundle: JobSearch/Outputs/safe/<slug>/
Document: cv            (or: letter)
Output file: <slug>-cv-draft.md   (or <slug>-cover-letter-prose.md)
Language: en
Pipeline: extracted     (CV only; or personal-master)
Baseline: <baseline>    (CV only)
Revision notes: <the user's feedback and choices on earlier open decisions, or "none">
```

Output file names: `<slug>-cv-draft.md`, `<slug>-cv-draft-en.md` (German
application, English working draft), `<slug>-cover-letter-prose.md`,
`<slug>-cover-letter-prose-en.md`. A CV also yields
`<slug>-cv-tailoring.md` (change list and open decisions) in `out/`.

The writer cannot run on the chosen model: report it and offer another choice;
do not draft in your own session.

## 10. Restore the drafts

```sh
tools/py CV/Scripts/jobflow.py restore <slug>
```

Moves each draft from the bundle's `out/` into `JobSearch/Applications/<slug>/CV/`
under the same name with tokens restored. Prints `RESTORED <name>: <path>`.

| Output | Action |
| --- | --- |
| `CHECK <cv-draft> tailoring: N of M blocks changed …` | Counts only. Present them to the user with the writer's change list. |
| `WARNING … tailoring: … WHOLESALE REWRITE` | Not ready: the draft rewrites the baseline. Send it back to the writer to revert toward the baseline and redo it with targeted edits only (reorder, word swaps, one-for-one replacements in the baseline's voice), or get the user's explicit agreement to the wider rewrite. |
| `SKIPPED <slug>-cv-tailoring.md` | Expected. Read it in `JobSearch/Outputs/safe/<slug>/out/` (safe) and present its change list and open decisions with the draft. |
| `REFUSED <name>: the draft changed since the bundle` (exit 1) | The user edited the draft. Run step 8, then redo step 9 on their version. |
| `REFUSED <name>:` with a token message | A token in the draft cannot be restored (invented or altered). Rerun step 9 telling the writer to copy tokens exactly. |
| "No bundle for this application" | Run step 8. |

After restore, read a draft only through a new bundle (step 8, `drafts/`).

## 11. Jev checks

Needs `OPENROUTER_JEV_API_KEY` (step 1). Three kinds, each its own call; never
combine the CV and the letter. Run after the existing fit analysis (`fit`) and
when each final Markdown document is review-ready (`cv`, `cover-letter`); for
German, once on the English source and once on the final German text.

Prepare anonymous inputs, all under `JobSearch/Outputs/safe/<slug>/notes/`
(run step 8 first so `advert.md` and `drafts/` are current):

| Input | File | How |
| --- | --- | --- |
| Job | `notes/jev-job.md` | The safe `advert.md` with URLs, wikilinks and job IDs removed |
| Fit analysis (fit only) | `notes/jev-fit-analysis.md` | Requirements table and assessment; citations replaced by anonymous labels, evidence summaries kept |
| Document (cv / letter) | `drafts/<draft file>` | The safe copy from the fresh bundle; use it as is |
| Required points | `notes/jev-required-points.json` | JSON array of anonymous strings covering every substantive advert requirement |

```sh
tools/py CV/Scripts/jev_check.py fit \
  --job JobSearch/Outputs/safe/<slug>/notes/jev-job.md \
  --analysis JobSearch/Outputs/safe/<slug>/notes/jev-fit-analysis.md \
  --policy JobSearch/Templates/redaction-policy.json --reviewed --send \
  --output JobSearch/Applications/<slug>/Attachments/jev-fit-v1.json

tools/py CV/Scripts/jev_check.py cv \
  --job JobSearch/Outputs/safe/<slug>/notes/jev-job.md \
  --document JobSearch/Outputs/safe/<slug>/drafts/<slug>-cv-draft.md \
  --requirements JobSearch/Outputs/safe/<slug>/notes/jev-required-points.json \
  --policy JobSearch/Templates/redaction-policy.json --reviewed --send \
  --output JobSearch/Applications/<slug>/CV/jev-cv-v1.json

tools/py CV/Scripts/jev_check.py cover-letter \
  --job … --document JobSearch/Outputs/safe/<slug>/drafts/<slug>-cover-letter-prose.md \
  --requirements … --policy … --reviewed --send \
  --output JobSearch/Applications/<slug>/CV/jev-letter-v1.json
```

- Leave out `--send` for an offline preview (no score; tuning only).
- The output must be a **new** `.json`: raise `v1` to `v2` for a recheck; use
  `jev-cv-en-v1` / `jev-cv-de-v1` style names for German.
- `--reviewed` means you read the inputs for leftover identifiers.
- Success prints `Jev <kind>: match N/100; confidence C%.` plus one line per
  required point. A sibling `.md` report is written. Present the score,
  confidence and the partial/missing/unclear points, and record them per
  `PROCEDURES.md#jev-check-results` (step 14).
- Any error, missing key or failed identifier check: report **Jev check
  unavailable/not run** with the reason; invent no score; continue other work.
  Error "Output exists": pick the next version number.

## 12. Render the CV and/or the letter

Only after the user approves the wording or asks to render. For a combined
request ("render to PDF" after working on both) render both. Never render on
every revision.

```sh
tools/py CV/Scripts/jobflow.py render <slug> --cv <baseline> --letter     # both
tools/py CV/Scripts/jobflow.py render <slug> --cv <baseline>              # CV only
tools/py CV/Scripts/jobflow.py render <slug> --letter                     # letter only
```

It reads `document_language` from the research note, finds the one draft in
`CV/`, and does everything: CV = fold (`align_md`), render ODT, export a
preview PDF with the template fonts, compare layout with the unchanged
baseline, then write the final PDF. Letter = check identity locally, hydrate
the complete letter, render ODT, export a PDF that must be exactly one page
(one automatic compact-title-gap retry), then write the final PDF. Lines are
prefixed `CV` or `Letter`; each ends `CV: OK (en)` or `CV: STOPPED: <reason>`.
Exit 1 if either document stopped; the other document is still attempted.

The CV ODT is always written once the draft folds, whatever else fails: draft
text that fits no template block is appended verbatim under an
`UNPLACED DRAFT TEXT` heading at the end of the ODT, and baseline-fallback,
layout and preview problems only withhold the final PDF (a `STOPPED` line then
adds `odt: written without a final PDF`). The user can correct the ODT by hand
and export their own PDF.

Optional flags (only with the user's decision, step rule 5):
`--accept-fallbacks`, `--accept-layout`, `--replace`, `--language <xx>`.

| STOPPED reason | What to do |
| --- | --- |
| a final CV/letter PDF exists | Ask the user to approve replacing it; rerun with `--replace`. |
| fold failed | The draft could not be folded at all (no ODT): fix its structure (each employer: `### Employer`, `Role \| Dates`, `Location`, blank line, `- ` bullets) via the writer or the user's edit; bundle, restore, rerun. Do not edit the parser. |
| N draft unit(s) matched no template block | The ODT **exists** with that text under `UNPLACED DRAFT TEXT`; no final PDF. Tell the user; they move or delete the text in the ODT, or fix the draft's structure and rerun. Do not edit the parser. |
| baseline fallbacks need the user's confirmation | The ODT exists; no final PDF. Tell the user unchanged baseline text was kept (usually an omitted location); on confirmation rerun with `--accept-fallbacks`. |
| page allocation differs from the baseline / underfill | Show the printed `layout:` figures (draft and baseline). The user either accepts (`--accept-layout`, record the exception) or directs sourced content changes. Never shrink text, move breaks or pad. The ODT exists and the `-preview.pdf` stays for inspection. |
| `layout: automated check unavailable` (a line, not a stop) | The layout was **not** checked; say so in the report. |
| the complete letter was edited after its prose | Carry the edits into the prose via step 8, then rerun. |
| the letter overflows one page even with the compact title gap | Ask the user; never trim or resize on your own. |
| identity missing or invalid | Ask the user to fix `JobSearch/Templates/letter-identity.json`; never derive contacts from a CV. |
| No validated letter template pair for `<xx>` / pair is missing | That language has no letter template; report and stop that document. |
| `Baseline <name>.odt not found` | Wrong baseline name, or a personal-master CV: use `populate_cv.py` per `tailor-cv` step 7. |
| Expected exactly one CV draft / letter prose | Zero or several matching drafts in `CV/`; ask the user which is current. |
| `document_language is not set` | Decide it from the advert (import Step 8) and `update … --set document_language=…`. |
| `LibreOffice PDF export failed` / layout could not run | Run step 1; report the missing tool. Do not call `soffice`. |

Outputs: `<slug>-cv.odt/.pdf`, `<slug>-cover-letter.md/.odt/.pdf` (`-de`
suffix for German). `-preview.pdf` means not final. A combined request is
complete only when **CV ODT, CV PDF, letter ODT and letter PDF** all exist;
list all four in the report.

German final documents: `render` uses `<slug>-cv-draft-de.md` and
`<slug>-cover-letter-prose-de.md`, so the approved German text must exist as
those files first (translation per `Documents.md#english-drafting-before-german-translation`).
Note: `translate.py` works on block files and is not part of `render`; a German
CV that comes from it has to be reviewed and placed as the plain German draft
before rendering. If that does not fit the case, ask the user rather than
improvise.

## 13. Inspect rendered PDFs

The rendered PDFs hold personal data. Use a local route the user approved or
ask them to review the pages; never upload a PDF or screenshot to a hosted
model. Check: template fonts embedded, page count, each employer/date/location
once, the letter's address, signature and LinkedIn icon. If you cannot verify,
report "visual review outstanding", not "done".

## 14. Record the work

No script: write the note as `PROCEDURES.md` says, from `Templates/Activity.md`.

| Event | `kind` | File name in `JobSearch/Applications/<slug>/Activities/` |
| --- | --- | --- |
| CV/letter added (with Jev results, tailoring change list, baseline, review state under `## Notes`) | `document-added` | `YYYY-MM-DD-<slug-without-date>-document-added.md` |
| Standalone Jev check | `other` | `…-jev-check.md` |
| Submission reported by the user | `apply` | `…-application.md` |
| Follow-up sent | `follow-up` | `…-follow-up.md` |

Frontmatter: `type: activity`, `application` (quoted wikilink),
`date: DD-MM-YYYY`, `kind`, `documents` (quoted wikilinks to **existing**
files, or `[]`). Jev fit results also go under **Research notes → Jev fit
check** (research note) and in the application's **Assessment** (step 6).
If you wrote tokens into the file, restore them in place:
`tools/py CV/Scripts/redact_md.py restore <file> <file>`. Never leave
`{{…}}` or tokens in a note.

## 15. Send-ready copies

Only when both final PDFs are approved and checked. Local only; the name never
enters the transcript.

```sh
tools/py CV/Scripts/prepare_send_files.py \
  --identity JobSearch/Templates/letter-identity.json \
  --cv 'JobSearch/Applications/<slug>/CV/<slug>-cv.pdf' \
  --cover-letter 'JobSearch/Applications/<slug>/CV/<slug>-cover-letter.pdf'
```

German finals: pass the `-de` PDFs. Success prints `Send-ready copies created;
originals unchanged and copies verified byte-for-byte.` Error "already exists":
stop and tell the user; never delete or overwrite. Copying is not sending.

## 16. Redact, restore or check a single file

Normally `bundle`, `update` and `records` do this for you. Use directly only for
a file they do not cover (a knowledge article, an activity note).

```sh
tools/py CV/Scripts/redact_md.py prepare <source.md> JobSearch/Templates/redaction-policy.json <safe.md>
tools/py CV/Scripts/redact_md.py restore <safe-or-response.md> <output.md>      # output may equal the input
tools/py CV/Scripts/redact_md.py check JobSearch/Templates/redaction-policy.json <file.md>
```

`check` is a local scanner; a pass is not proof of anonymity. Never hand the
registry or a restored file to a hosted model.

## 17. Public-repository gates

After any change to the outer repository, before staging:

```sh
python3 tools/privacy_screen.py            # changed files
python3 tools/privacy_screen.py --all      # deep audit
tools/py -m unittest discover -s tools -p 'test_*.py'
tools/py -m unittest discover -s CV/Scripts -p 'test_*.py'
git -C JobSearch status --short            # private tree, never staged from here
```

Any privacy finding is a blocker; report category and location only. State
which mode ran and that it passed.
