---
name: write-cover-letter
description: Draft a cover letter in plain Obsidian Markdown, then locally merge it with a compatible private Writer template and export PDF after wording approval. Use for letter creation and rendering, not for sending it.
---

# Write a cover letter

For rendering requests, follow
`Documentation/Agent-Reference/Documents.md#rendering-scope-and-completion`.
When "render to PDF" follows work on both CV and cover letter, render both using
their respective skills unless the user narrows the scope. This skill produces
only the letter; also run `.kilo/skills/tailor-cv/SKILL.md` for the CV.

Follow root `AGENTS.md`, `PRIVACY.md`, private `JobSearch/AGENTS.md` and
`Documentation/Agent-Reference/Documents.md` (cover-letter and knowledge
sections). Commands run from the public project root; personal files stay in
`JobSearch/`. `JobSearch/` is gitignored, so the `glob`/`grep` tools return
nothing there; locate the letter template pair with `ls`/`find` or the exact
path (root `AGENTS.md` "Locating CV and cover-letter templates" lists the
`letter-template-<lang>.odt`/`letter-anchors-<lang>.json` pairs) and never treat
an empty glob as a missing template.
Never send a completed letter, identity JSON or PDF to a
remote model. Before reading any advert, employer research or career evidence
into a hosted agent, use `CV/Scripts/redact_md.py prepare` locally on each
Markdown source with a private policy listing all explicit identifiers,
including company names and addresses. Read only safe copies, preserve tags
in the drafted prose, and run `redact_md.py restore` locally before rendering.
Follow `PRIVACY.md#remote-drafting-reversible-markdown-tags`; the user accepts
residual identity inference from redacted career history. Never send the token
mapping or a restored letter back to the model. Read
`CV/README.md#cover-letters-plain-markdown-to-odtpdf`
for syntax and failure modes.

1. **Check inputs.** Identify the application and read `document_language` in
   its linked research note. Reuse that research decision (`en`, `de`, etc.)
   for final output. For `de`, follow
   `Documentation/Agent-Reference/Documents.md#english-drafting-before-german-translation`:
   draft and revise English first, then translate the agreed source. Do not
   choose by template filename or company
   location. For an older note without the field, derive it once from the
   advert and explicit application instructions, record the code and evidence
   there, then proceed. Clarify only genuinely conflicting instructions.
   Consult only checked redacted copies of relevant researched company facts and evidence from
   `JobSearch/Knowledge/Overview.md`, `Evidence-and-sources.md`,
   `Writing-guide.md` and relevant experience. Unknown recipient details
   remain generic; do not invent names, dates, achievements or contact details.
2. **Save the draft as an editable Markdown file.** Every drafting or revision
   request must write the actual `.md` file under
   `JobSearch/Applications/<application-slug>/CV/` before presenting it for
   review; a chat-only draft is not complete. The user edits this file in
   Obsidian. Read its latest contents through the privacy workflow before
   revising so their edits are retained. Overwrite the same working file on each
   revision; do not create `(1)`, `-v2`, timestamped or backup draft copies. Git
   provides history. Keep one current file per document and language, including
   separate English and German prose files when translating. Save the prose even
   when rendering or Jev is unavailable; report any actual write failure rather
   than claiming it was saved. To initialise a missing draft, run
    `tools/py CV/Scripts/cover_letter.py init
   JobSearch/Applications/<application-slug>/CV/<slug>-cover-letter-prose.md`
   only if that file does not exist. For German final output, start instead with
   `<slug>-cover-letter-prose-en.md` and preserve it through translation. Open
   it in Obsidian and retain exactly the
   eight English `##` field headings: `Sender`, `Date`, `Recipient`, `Subject`,
   `Salutation`, `Body`, `Closing`, `Signature`. Write the *field values* in
   English during preparation for a German application, otherwise in the
   application's language; use first-person natural prose and blank lines
   between body paragraphs. The renderer does not support lists, inline
   Markdown, YAML, HTML or links in this letter. Replace all placeholders
    except `{{local sender}}` and `{{local signature}}` in their respective
    sections; replace the starter's synthetic Sender and Signature lines with
    those placeholders before prose review. They remain until local identity
    insertion. Use one line each
   for date, subject, salutation and closing, and set a deliberate date.
3. **Review prose first.** For German applications, work through English evidence
   and wording review rounds with user feedback until agreed for translation.
   If both documents were requested, finish both English reviews first. Translate
   the agreed prose to `<slug>-cover-letter-prose-de.md` under the redaction
   workflow, keeping the eight English field headings and local identity
   placeholders. Review German against English and obtain German wording approval
   or an explicit render request before step 4. Subsequent commands use generic
   filenames: hydrate/render the approved German prose for `de`, retaining the
   English source. `translate.py` does not accept cover letters.
   At English review and again at final German review (or final review for other
   languages), run the cover-letter check in `Documentation/Jev-Checks.md` on its checked anonymous
   copy, the anonymous advert and complete required-points checklist. Send this
   letter alone before identity restoration/hydration; do not include the CV.
   Present Jev's match score, confidence and partial/missing/unclear points with
   the draft. Recheck after substantive wording changes; report unavailable
   checks explicitly. Record the report with the document activity per
   `PROCEDURES.md`, outside the letter text. Check the factual claims, specific motivation,
   recipient, language, signature plan and length with the user. Do not render
   for every revision. Update the existing draft in place rather than
   reinitialising it or keeping revision copies.
4. **Choose the exact language pair and check identity.** For `en` use
   `JobSearch/Templates/letter-template-en.odt` and
   `JobSearch/Templates/letter-anchors-en.json`; for `de` use
   `letter-template-de.odt` and `letter-anchors-de.json` in that folder.
   The unsuffixed `letter-template.odt` / `letter-anchors.json` is a legacy
   **German alias, not a language-neutral default**. Never use it for English.
   `letter-example-original.odt` is a private archive, not a rendering
   template; `letter-template.fodt` is obsolete, and any
   `letter-template-smoke.md` is test input, not an application draft. For a
   language without a validated pair, keep the prose draft and use local
   Writer assembly or report the missing render pair; never silently substitute
   another language. The local
   `JobSearch/Templates/letter-identity.json` contains Sender and Signature
   arrays extracted from the user's example. From the public project root run
   `tools/py CV/Scripts/cover_letter.py check-identity
   JobSearch/Templates/letter-identity.json`. A successful check confirms a
   usable name, phone and email without printing them. A redacted CV baseline
   showing `[EMAIL]` is **not** evidence the letter identity is absent or lacks
   an email; do not derive contacts from CV baselines. Do not read or print the
   JSON into hosted context. If this command fails in another checkout, verify
   that checkout has the attached private `JobSearch/` repository. Only if its
   identity is genuinely missing or invalid should you request local setup or
   a complete private Markdown letter. Never fabricate contacts.
5. **Build locally in one command.** Use the language-specific validated private
   build profile described in `CV/README.md#validated-document-builds`. It pins
   the template and anchors and names the local identity JSON. Keep the editable
   prose source at its stable path; the build inserts identity in memory and
   never overwrites source text or requires a second hydrated draft.

   ```sh
   JOBJIMMY_PY_WITH="pymupdf==1.26.7" tools/py CV/Scripts/build_documents.py JobSearch/Applications/<application-slug>/CV/<slug>-cover-letter-prose.md JobSearch/Templates/letter-build-<lang>.json JobSearch/Applications/<application-slug>/CV/<slug>-cover-letter.odt
   ```

   Existing complete letters also work with a profile without `identity`.
   Repeated builds replace the same ODT/PDF pair only after validation. The
   temporary local LibreOffice profile isolates export from an open Writer
   session; the command times out instead of hanging indefinitely.
6. **Validate and inspect.** The build verifies PDF text against the generated
   ODT and requires exactly one page. On overflow it automatically retries once
   with only the known subject/salutation gap removed. If that fails, return to
   the user with the error; never improvise spacing or change prose. Failure
   retains the previous output pair, which must be reported as outdated, not
   evidence that the current draft rendered. Inspect the final PDF locally for
   spacing, address, signature and linked icon. Automated validation does not
   constitute visual review. Profile/template drift requires local setup, not
   an agent guessing new anchor positions during a render request.
7. **Record real documents.** For rendering requests, verify the current approved
   letter's ODT and PDF both exist and passed the required checks. If rendering includes a CV,
   complete its rendering workflow too and account for all four outputs before
   reporting the combined task complete. Report any missing or blocked output
   explicitly; a finished letter is not a finished CV-and-letter request.
   Link only existing files from the application
   and use `PROCEDURES.md` plus the activity template for a `document-added`
   note. Run private diff checks and the public privacy screen; report what was
   generated and what remains unverified. Do not submit or email the letter.
