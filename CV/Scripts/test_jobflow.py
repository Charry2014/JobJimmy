"""Synthetic tests for the local workflow steps (no private tree needed)."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest
import zipfile
from unittest import mock

import jobflow as jf
import redact_md as rm

PUBLIC = Path(__file__).resolve().parents[2]

EMAIL_TEXT = """From: Jane Placeholder <jane.placeholder@agency.example.com>
To: Candidate Person <candidate@example.org>
Subject: Head of Platform role

Hi Candidate,

Our client Example Robotics is hiring a Head of Platform in Exampletown.

## Requirements

- Ten years of platform leadership
- Fluent English

Call me on +00 000 0000000 or 0000 0000000.
Best regards,
Jane Placeholder
linkedin.com/in/your-linkedin
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        shutil.copytree(PUBLIC / "Templates", self.root / "Templates",
                        ignore=shutil.ignore_patterns("jobsearch-repository"))
        private = self.root / "JobSearch"
        (private / "Templates").mkdir(parents=True)
        (private / "Knowledge").mkdir()
        (private / "Templates" / "redaction-policy.json").write_text(json.dumps(
            {"reviewed": True, "redact_values": [
                {"value": "Candidate Person", "label": "CANDIDATE"},
                "candidate@example.org", "Former Employer AG"]}))
        (private / "Knowledge" / "Overview.md").write_text(
            "# Overview\n\nCandidate Person led platform work at Former Employer AG.\n")
        for guide in ("Writing-guide", "Reasoning-profile"):
            (private / "Knowledge" / f"{guide}.md").write_text(f"# {guide}\n\nWrite plainly.\n")
        self.vault = jf.Vault(self.root)

    def tearDown(self):
        self.temporary.cleanup()

    def policy_values(self):
        return [v for v, _ in rm.policy_entries(self.vault.policy)]

    def captured(self):
        return jf.capture(self.vault, EMAIL_TEXT, "https://jobs.example.com/123")

    def spec(self, **extra):
        spec = {"capture": "latest", "slug": "2026-11-example-robotics-platform",
                "position": "Head of Platform", "location": "Exampletown, hybrid",
                "source": "Email", "publisher_type": "recruiter",
                "company": {"slug": "example-robotics", "name": "Example Robotics",
                            "website": "https://robotics.example.com", "location": "Exampletown"},
                "recruiter": {"agency": "Agency Example", "agency_slug": "agency-example",
                              "name": self.token("Jane Placeholder"),
                              "email": self.token("jane.placeholder@agency.example.com")}}
        spec.update(extra)
        return spec

    def token(self, value):
        registry = rm.load_registry(self.vault.registry)
        return next(t for t, v in registry.items() if v == value)


class CaptureTests(Base):
    def test_capture_adds_contacts_and_header_names_and_writes_clean_safe_copy(self):
        result = self.captured()
        self.assertEqual(result["reasons"], [])
        self.assertEqual(result["added"]["EMAIL"], 1)  # the candidate's own address was listed
        self.assertEqual(result["added"]["PHONE"], 2)
        self.assertEqual(result["added"]["LINKEDIN"], 1)
        self.assertGreaterEqual(result["added"]["PERSON"], 1)
        folder = self.vault.capture_dir()
        safe = (folder / "advert-safe.md").read_text()
        for private in ("Jane Placeholder", "Placeholder", "jane.placeholder@", "Candidate Person",
                        "+00 000", "linkedin.com/in/"):
            self.assertNotIn(private, safe)
        self.assertIn("Example Robotics", safe)  # the target employer stays visible
        self.assertEqual((folder / "original.txt").read_text(), EMAIL_TEXT)
        self.assertEqual((folder / "original.txt").stat().st_mode & 0o777, 0o600)
        self.assertEqual(rm.restore(safe, rm.load_registry(self.vault.registry)), EMAIL_TEXT)

    def test_recapture_adds_nothing_new(self):
        self.captured()
        before = self.policy_values()
        self.assertEqual(sum(jf.capture(self.vault, EMAIL_TEXT)["added"].values()), 0)
        self.assertEqual(self.policy_values(), before)

    def test_surname_inside_other_words_is_not_listed_alone(self):
        names = dict(jf.discover("From: Ann Marketing <a@x.example.com>\nMarketingteam\n"))
        self.assertIn("Ann Marketing", names)
        self.assertNotIn("Marketing", names)

    def test_last_first_header_form(self):
        names = dict(jf.discover('From: "Placeholder, Jane" <j@x.example.com>\n'))
        self.assertIn("Jane Placeholder", names)

    def test_provider_placeholders_refused(self):
        with self.assertRaisesRegex(ValueError, "placeholders"):
            jf.capture(self.vault, "Contact [EMAIL] for details\n")

    def test_add_name_reprepares_safe_copy(self):
        self.captured()
        result = jf.add_name(self.vault, "Exampletown")
        self.assertEqual(result["added"], 1)
        safe = (self.vault.capture_dir() / "advert-safe.md").read_text()
        self.assertNotIn("Exampletown", safe)


class RecordTests(Base):
    def test_records_create_linked_notes_and_archive_advert_verbatim(self):
        self.captured()
        status = jf.records(self.vault, self.spec())
        self.assertEqual(status["application"], "created")
        self.assertEqual(status["research"], "created")
        self.assertEqual(status["company"], "created")
        self.assertEqual(status["recruiter"], "created")
        slug = "2026-11-example-robotics-platform"
        app = self.vault.application(slug).read_text()
        self.assertIn('company: "[[Companies/example-robotics]]"', app)
        self.assertIn('recruiter: "[[Recruiters/agency-example-jane-placeholder]]"', app)
        self.assertIn("# Head of Platform — Example Robotics", app)
        self.assertIn(f"Activities/{slug}-research", app)
        self.assertNotIn("{{", app)
        research = self.vault.research(slug).read_text()
        self.assertIn(EMAIL_TEXT.strip(), research)
        self.assertIn("advert_url: https://jobs.example.com/123", research)
        self.assertNotIn("{{", research)
        self.assertEqual(jf.advert_text(research), EMAIL_TEXT)
        recruiter = (self.root / "JobSearch/Recruiters/agency-example-jane-placeholder.md").read_text()
        self.assertIn("recruiter_name: Jane Placeholder", recruiter)
        self.assertNotIn("@@", recruiter)
        company = (self.root / "JobSearch/Companies/example-robotics.md").read_text()
        self.assertIn(f"- [[Applications/{slug}/{slug}]]", company)

    def test_rerun_is_a_no_op(self):
        self.captured()
        jf.records(self.vault, self.spec())
        before = {p: p.read_text() for p in (self.root / "JobSearch").rglob("*.md")}
        status = jf.records(self.vault, self.spec())
        self.assertEqual({status[k] for k in ("application", "research", "company", "recruiter")}, {"exists"})
        self.assertEqual(before, {p: p.read_text() for p in (self.root / "JobSearch").rglob("*.md")})

    def test_same_advert_url_in_another_application_is_refused(self):
        self.captured()
        jf.records(self.vault, self.spec(advert_url="https://jobs.example.com/123"))
        with self.assertRaisesRegex(ValueError, "already recorded"):
            jf.records(self.vault, self.spec(slug="2026-11-example-robotics-other",
                                             advert_url="https://jobs.example.com/123"))

    def test_unknown_token_in_spec_refused(self):
        self.captured()
        with self.assertRaisesRegex(ValueError, "Unknown privacy tokens"):
            jf.records(self.vault, self.spec(location="@@PERSON_99@@"))

    def test_update_section_restores_tokens_and_protects_advert(self):
        self.captured()
        jf.records(self.vault, self.spec())
        slug = "2026-11-example-robotics-platform"
        jf.update(self.vault, slug, "research", "Research notes",
                  f"### Key requirements\n\n- Platform leadership (contact {self.token('Jane Placeholder')})\n")
        jf.update(self.vault, slug, "application", "Assessment", "Assessment: 7/10.\n", {"fit": "7"})
        research = self.vault.research(slug).read_text()
        self.assertIn("contact Jane Placeholder", research)
        self.assertEqual(jf.advert_text(research), EMAIL_TEXT)  # advert headings untouched
        app = self.vault.application(slug).read_text()
        self.assertIn("fit: 7", app)
        self.assertIn("## Assessment\n\nAssessment: 7/10.\n\n## Strengths", app)
        jf.update(self.vault, slug, "research", "Research notes", "### Jev fit check\n\nScore 0.8\n", append=True)
        notes = jf.section_text(self.vault.research(slug).read_text(), "Research notes")
        self.assertLess(notes.index("Key requirements"), notes.index("Jev fit check"))
        with self.assertRaisesRegex(ValueError, "never rewritten"):
            jf.update(self.vault, slug, "research", "Original job advert", "changed")


class BundleTests(Base):
    def setUp(self):
        super().setUp()
        self.captured()
        jf.records(self.vault, self.spec())
        self.slug = "2026-11-example-robotics-platform"
        self.cv = self.vault.app_dir(self.slug) / "CV"
        self.cv.mkdir()
        (self.cv / "robotics-cv-draft.md").write_text("Candidate Person\n\nLed Former Employer AG platform.\n")

    def test_bundle_writes_checked_safe_copies(self):
        out, results = jf.bundle(self.vault, self.slug)
        self.assertTrue(all(state == "PASS" for _, state, _ in results), results)
        names = {name for name, _, _ in results}
        self.assertTrue({"advert.md", "research.md", "application.md", "company.md",
                         "knowledge/Overview.md", "drafts/robotics-cv-draft.md"} <= names)
        values = self.policy_values()
        for path in out.rglob("*.md"):
            self.assertEqual(rm.scan_reasons(path.read_text(), values), [], path.name)
        self.assertNotIn("Head of Platform role", (out / "research.md").read_text())

    def test_restore_writes_drafts_and_refuses_user_changed_ones(self):
        out, _ = jf.bundle(self.vault, self.slug)
        safe = (out / "drafts/robotics-cv-draft.md").read_text()
        (out / "out/robotics-cv-draft.md").write_text(safe.replace("Led", "Built and led"))
        (out / "out/robotics-cover-letter-prose.md").write_text(f"## Body\n\nDear {self.token('Jane Placeholder')}\n")
        results = {name: state for name, state, _ in jf.restore_drafts(self.vault, self.slug)}
        self.assertEqual(results, {"robotics-cv-draft.md": "RESTORED", "robotics-cover-letter-prose.md": "RESTORED"})
        self.assertEqual((self.cv / "robotics-cv-draft.md").read_text(),
                         "Candidate Person\n\nBuilt and led Former Employer AG platform.\n")
        self.assertIn("Dear Jane Placeholder", (self.cv / "robotics-cover-letter-prose.md").read_text())
        # The user edits the draft in Obsidian; a stale model response must not overwrite it.
        (self.cv / "robotics-cv-draft.md").write_text("User edit\n")
        (out / "out/robotics-cv-draft.md").write_text("Model text\n")
        results = {name: state for name, state, _ in jf.restore_drafts(self.vault, self.slug)}
        self.assertEqual(results, {"robotics-cv-draft.md": "REFUSED"})
        self.assertEqual((self.cv / "robotics-cv-draft.md").read_text(), "User edit\n")

    def test_restore_refuses_provider_placeholders(self):
        out, _ = jf.bundle(self.vault, self.slug)
        (out / "out/robotics-cv-draft.md").write_text("Contact [EMAIL]\n")
        results = jf.restore_drafts(self.vault, self.slug)
        self.assertEqual(results[0][1], "REFUSED")

    def test_render_requires_document_language(self):
        with self.assertRaisesRegex(ValueError, "document_language"):
            jf.document_language(self.vault, self.slug)
        jf.update(self.vault, self.slug, "research", fields={"document_language": "de"})
        self.assertEqual(jf.document_language(self.vault, self.slug), "de")


class ReviewFixTests(Base):
    def test_lowercase_or_team_headers_are_not_names(self):
        names = dict(jf.discover("To: hiring team\nFrom: Talent <t@example.com>\nCc: Jane Placeholder\n"))
        self.assertNotIn("hiring team", names)
        self.assertIn("Jane Placeholder", names)
        self.assertNotIn("Placeholder", names)  # no surname-alone entries

    def test_add_name_without_capture_updates_policy(self):
        result = jf.add_name(self.vault, "Someone Example")
        self.assertEqual((result["added"], result["safe"]), (1, None))
        self.assertIn("Someone Example", self.policy_values())

    def test_bundle_lists_unlisted_contacts_instead_of_withholding(self):
        self.captured()
        jf.records(self.vault, self.spec())
        slug = "2026-11-example-robotics-platform"
        jf.update(self.vault, slug, "company", "Contacts", "- press@robotics.example.com\n")
        _, results = jf.bundle(self.vault, slug)
        states = {name: state for name, state, _ in results}
        self.assertEqual(states["policy"], "UPDATED")
        self.assertEqual(states["company.md"], "PASS")
        self.assertIn("press@robotics.example.com", self.policy_values())

    def test_update_recruiter_note_and_find(self):
        self.captured()
        jf.records(self.vault, self.spec())
        slug = "2026-11-example-robotics-platform"
        jf.update(self.vault, slug, "recruiter", "Contact details", "General agency line.\n")
        recruiter = (self.root / "JobSearch/Recruiters/agency-example-jane-placeholder.md").read_text()
        self.assertIn("General agency line.", recruiter)
        found = jf.find(self.vault, "example-robotics")
        self.assertEqual(found["applications"], [slug])
        self.assertTrue(found["company note"])
        self.assertEqual(jf.find(self.vault, "agency-example")["agency recruiter notes"], 1)

    def test_template_drift_reported(self):
        self.captured()
        private = self.root / "JobSearch/Templates/Application.md"
        private.write_text((self.root / "Templates/Application.md").read_text() + "\n## Extra\n")
        status = jf.records(self.vault, self.spec())
        self.assertIn("Application", status["template drift"])


class NoteEditingTests(unittest.TestCase):
    def test_yaml_values_quoted_when_needed(self):
        self.assertEqual(jf.yaml_value("[[Companies/x]]"), '"[[Companies/x]]"')
        self.assertEqual(jf.yaml_value("Berlin: hybrid"), '"Berlin: hybrid"')
        self.assertEqual(jf.yaml_value("Head of R&D"), "Head of R&D")

    def test_headings_inside_code_fences_ignored(self):
        text = "---\na: 1\n---\n## One\n\n```\n## Two\n```\n\n## Three\n\nx\n"
        self.assertIn("## Two", jf.section_text(text, "One"))


BASELINE_CV = """---
cv: synthetic
---
<!-- cv:p001 -->
# Candidate Person

<!-- cv:p002 -->
## Profile

<!-- cv:p003 -->
Engineering leader who builds calm, reliable platform teams for regulated products.

<!-- cv:p004 -->
## Work experience

<!-- cv:p005 -->
### Former Employer AG\tHead of Platform\tJanuary 2020 – March 2024

<!-- cv:p006 -->
Sample City

<!-- cv:p007 -->
- Led a platform group of twenty engineers across three teams.
- Cut release lead time from weeks to days with trunk-based delivery.
- Introduced an incident review practice adopted company-wide.
- Owned the cloud budget and reduced spend by a fifth.
"""

# The same content in the plain draft shape: only the employer header is split.
UNCHANGED_DRAFT = """# Candidate Person

## Profile

Engineering leader who builds calm, reliable platform teams for regulated products.

## Work experience

### Former Employer AG
Head of Platform | January 2020 – March 2024
Sample City

- Led a platform group of twenty engineers across three teams.
- Cut release lead time from weeks to days with trunk-based delivery.
- Introduced an incident review practice adopted company-wide.
- Owned the cloud budget and reduced spend by a fifth.
"""


class TailoringCheckTests(unittest.TestCase):
    def test_header_split_alone_is_not_a_change_and_does_not_warn(self):
        counts = jf.tailoring_counts(BASELINE_CV, UNCHANGED_DRAFT)
        self.assertEqual(counts, {"blocks": 6, "changed": 0, "removed": 0, "moved": 0,
                                  "rewritten": 0, "profile": 1, "profile_rewritten": 0})
        line, wholesale = jf.tailoring_report(counts, "Synthetic")
        self.assertFalse(wholesale)
        self.assertNotIn("WHOLESALE", line)

    def test_targeted_edits_do_not_warn(self):
        lines = UNCHANGED_DRAFT.splitlines()
        bullets = [i for i, line in enumerate(lines) if line.startswith("- ")]
        lines[bullets[0]], lines[bullets[3]] = lines[bullets[3]], lines[bullets[0]]
        draft = "\n".join(lines).replace("calm, reliable platform teams", "calm, reliable robotics platform teams")
        counts = jf.tailoring_counts(BASELINE_CV, draft)
        self.assertEqual((counts["changed"], counts["profile_rewritten"]), (1, 0))
        self.assertGreaterEqual(counts["moved"], 1)
        line, wholesale = jf.tailoring_report(counts, "Synthetic")
        self.assertFalse(wholesale)
        self.assertNotIn("robotics", line)  # counts only, never text

    def test_rewritten_profile_is_a_wholesale_rewrite(self):
        draft = UNCHANGED_DRAFT.replace(
            "Engineering leader who builds calm, reliable platform teams for regulated products.",
            "Seasoned executive shipping ambitious robotics software through product-minded squads worldwide.")
        counts = jf.tailoring_counts(BASELINE_CV, draft)
        self.assertEqual(counts["profile_rewritten"], 1)
        line, wholesale = jf.tailoring_report(counts, "Synthetic")
        self.assertTrue(wholesale)
        self.assertIn("WHOLESALE REWRITE", line)

    def test_most_blocks_changed_is_a_wholesale_rewrite(self):
        draft = (UNCHANGED_DRAFT.replace("twenty engineers", "twenty-two engineers")
                 .replace("from weeks to days", "from weeks to hours")
                 .replace("company-wide", "across every team"))
        counts = jf.tailoring_counts(BASELINE_CV, draft)
        self.assertEqual(counts["changed"], 3)
        self.assertEqual(counts["profile_rewritten"], 0)
        self.assertTrue(jf.tailoring_report(counts, "Synthetic")[1])

    def test_many_bullets_rewritten_past_recognition_is_a_wholesale_rewrite(self):
        counts = {"blocks": 40, "changed": 4, "removed": 4, "moved": 0, "rewritten": 4,
                  "profile": 1, "profile_rewritten": 0}
        self.assertTrue(jf.tailoring_report(counts, "Synthetic")[1])
        counts["rewritten"] = 3
        self.assertFalse(jf.tailoring_report(counts, "Synthetic")[1])

    def test_tagline_split_into_paragraphs_is_not_a_change(self):
        # The baseline keeps a multi-line tagline as one <br> paragraph; a draft
        # may write its lines as separate paragraphs without changing the text.
        baseline = BASELINE_CV.replace("<!-- cv:p002 -->",
                                       "Platform leadership<br>Reliable delivery\n\n<!-- cv:p002 -->")
        draft = UNCHANGED_DRAFT.replace("# Candidate Person\n",
                                        "# Candidate Person\n\nPlatform leadership\n\nReliable delivery\n", 1)
        counts = jf.tailoring_counts(baseline, draft)
        self.assertEqual((counts["changed"], counts["profile_rewritten"]), (0, 0))

    def test_omitted_location_is_removed_not_tailoring(self):
        counts = jf.tailoring_counts(BASELINE_CV, UNCHANGED_DRAFT.replace("Sample City\n", ""))
        self.assertEqual((counts["changed"], counts["removed"]), (0, 1))


class RestoreTailoringTests(Base):
    def setUp(self):
        super().setUp()
        self.captured()
        jf.records(self.vault, self.spec())
        self.slug = "2026-11-example-robotics-platform"
        (self.vault.private / "Templates" / "Synthetic.md").write_text(BASELINE_CV)

    def test_bundle_keeps_voice_guides_and_records_baselines(self):
        out, results = jf.bundle(self.vault, self.slug, knowledge=["Overview"], baselines=["Synthetic"])
        self.assertTrue(all(state == "PASS" for _, state, _ in results), results)
        self.assertTrue((out / "knowledge/Writing-guide.md").is_file())
        self.assertTrue((out / "knowledge/Reasoning-profile.md").is_file())
        self.assertEqual(json.loads((out / "out/.bundle.json").read_text())["baselines"], ["Synthetic"])

    def test_bundle_reports_missing_voice_guide(self):
        (self.vault.knowledge / "Writing-guide.md").unlink()
        _, results = jf.bundle(self.vault, self.slug)
        self.assertIn(("voice guides", "MISSING"), [(name, state) for name, state, _ in results])

    def test_restore_does_not_warn_on_unchanged_baseline(self):
        out, _ = jf.bundle(self.vault, self.slug, baselines=["Synthetic"])
        safe_draft = (out / "baseline/Synthetic.md").read_text()
        (out / "out/robotics-cv-draft.md").write_text(safe_draft)
        results = {name: (state, detail) for name, state, detail in jf.restore_drafts(self.vault, self.slug)}
        self.assertEqual(results["robotics-cv-draft.md"][0], "RESTORED")
        state, detail = results["robotics-cv-draft.md tailoring"]
        self.assertEqual(state, "CHECK")
        self.assertIn("0 of 6 content blocks changed", detail)
        self.assertNotIn("Candidate", detail)
        self.assertNotIn("Former Employer", detail)
        # The baseline names survive the restore for the next revision round.
        self.assertEqual(json.loads((out / "out/.bundle.json").read_text())["baselines"], ["Synthetic"])

    def test_restore_warns_on_wholesale_rewrite(self):
        out, _ = jf.bundle(self.vault, self.slug, baselines=["Synthetic"])
        safe = (out / "baseline/Synthetic.md").read_text()
        rewritten = safe.replace("Engineering leader who builds calm, reliable platform teams for regulated products.",
                                 "Seasoned executive shipping ambitious robotics software through product-minded squads across many markets worldwide.")
        (out / "out/robotics-cv-draft.md").write_text(rewritten)
        results = {name: state for name, state, _ in jf.restore_drafts(self.vault, self.slug)}
        self.assertEqual(results["robotics-cv-draft.md tailoring"], "WARNING")

    def test_restore_reports_tailored_draft_and_skips_notes_and_translations(self):
        out, _ = jf.bundle(self.vault, self.slug, baselines=["Synthetic"])
        safe = (out / "baseline/Synthetic.md").read_text()
        tailored = safe.replace("adopted company-wide", "adopted by every product team")
        (out / "out/robotics-cv-draft.md").write_text(tailored)
        (out / "out/robotics-cv-draft-de.md").write_text(safe)
        (out / "out/robotics-cv-tailoring.md").write_text("- Requirement: change\n")
        results = {name: state for name, state, _ in jf.restore_drafts(self.vault, self.slug)}
        self.assertEqual(results, {"robotics-cv-draft.md": "RESTORED", "robotics-cv-draft.md tailoring": "CHECK",
                                   "robotics-cv-draft-de.md": "RESTORED", "robotics-cv-tailoring.md": "SKIPPED"})


SYNTHETIC_CONTENT = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
    'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"><office:body><office:text>'
    '<text:p text:style-name="Title">{{CV:p000:0}}</text:p>'
    '<text:h>{{CV:p001:0}}</text:h>'
    '<text:p text:style-name="Body">{{CV:p002:0}}</text:p>'
    '</office:text></office:body></office:document-content>')
SYNTHETIC_MANIFEST = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0"/>')


class RenderCvTests(Base):
    """The CV ODT is written whenever the draft folds; only the final PDF is withheld."""
    slug = "2026-11-example-robotics-platform"

    def setUp(self):
        super().setUp()
        templates = self.vault.private / "Templates"
        mapping = {"schema": 1, "variant": "Synth", "source_name": "Synth.odt", "blocks": [
            {"id": "p000", "prefix": "# ", "leading": "", "trailing": "",
             "slots": [{"text": "JANE DOE", "xml": None}]},
            {"id": "p001", "prefix": "## ", "leading": "", "trailing": "",
             "slots": [{"text": "PROFILE", "xml": None}]},
            {"id": "p002", "prefix": "", "leading": "", "trailing": "",
             "slots": [{"text": "Profile baseline.", "xml": None}]}]}
        with zipfile.ZipFile(templates / "Synth.odt", "w") as archive:
            archive.writestr("mimetype", "application/vnd.oasis.opendocument.text")
            archive.writestr("content.xml", SYNTHETIC_CONTENT)
            archive.writestr("META-INF/manifest.xml", SYNTHETIC_MANIFEST)
            archive.writestr("cv-template.json", json.dumps(mapping))
        self.cv_dir = self.vault.app_dir(self.slug) / "CV"
        self.cv_dir.mkdir(parents=True)
        self.draft = self.cv_dir / "robotics-cv-draft.md"
        self.odt, self.pdf = self.cv_dir / "robotics-cv.odt", self.cv_dir / "robotics-cv.pdf"

    def write_draft(self, text):
        self.draft.write_text(text, encoding="utf-8")

    def odt_text(self):
        import cv
        from xml.dom import minidom
        with zipfile.ZipFile(self.odt) as archive:
            document = minidom.parseString(archive.read("content.xml"))
        return "\n".join("".join(text for _, text in cv.visible_leaves(p)) for p in cv.paragraphs(document))

    def render(self, **options):
        with mock.patch.object(jf, "export_odt", lambda odt, pdf: pdf.write_bytes(b"%PDF fake")):
            return jf.render_cv(self.vault, self.slug, "Synth", "en", **options)

    def test_unmatched_draft_text_is_kept_in_the_odt_and_the_pdf_withheld(self):
        self.write_draft("# Jane Doe\n\n## Profile\n\nDraft profile.\n\n"
                         "## Hand added heading\n\nHand added paragraph.\n\n- Hand added bullet\n")
        with self.assertRaisesRegex(jf.StepFailure, "matched no template block") as caught:
            self.render()
        self.assertTrue(any(line.startswith("odt: written without a final PDF") for line in caught.exception.lines))
        text = self.odt_text()
        for expected in ("Draft profile.", "UNPLACED DRAFT TEXT", "## Hand added heading",
                         "Hand added paragraph.", "- Hand added bullet"):
            self.assertIn(expected, text)
        self.assertNotIn("{{CV:", text)
        self.assertFalse(self.pdf.exists())

    def test_baseline_fallback_still_writes_the_odt(self):
        self.write_draft("# Jane Doe\n\n## Profile\n")
        with self.assertRaisesRegex(jf.StepFailure, "baseline fallbacks"):
            self.render()
        self.assertIn("Profile baseline.", self.odt_text())
        self.assertFalse(self.pdf.exists())
        self.assertEqual(self.render(accept_fallbacks=True)[-1], "pdf: final CV PDF written")
        self.assertTrue(self.pdf.exists())

    def layout_case(self, tailored_pages):
        (self.vault.private / "Templates" / "Synth-layout-pages.json").write_text("{}")
        figures = {1: {"pages": 1, "blank": {1: 0.0}, "structural": 0},
                   2: {"pages": 2, "blank": {1: 0.0, 2: 0.0}, "structural": 0}}
        results = iter([figures[tailored_pages], figures[1]])
        return (mock.patch.object(jf.shutil, "which", lambda name: "uv"),
                mock.patch.object(jf, "layout", lambda *args: next(results)),
                mock.patch.object(jf, "baseline_pdf", lambda *args: Path("baseline.pdf")))

    def test_layout_violation_keeps_the_odt_and_the_preview_only(self):
        self.write_draft(UNCHANGED_DRAFT.split("## Work experience")[0].replace("Engineering leader who builds calm, "
                         "reliable platform teams for regulated products.", "Draft profile."))
        which, layout, baseline = self.layout_case(tailored_pages=2)
        with which, layout, baseline, self.assertRaisesRegex(jf.StepFailure, "page allocation differs"):
            self.render()
        self.assertTrue(self.odt.exists())
        self.assertTrue((self.cv_dir / "robotics-cv-preview.pdf").exists())
        self.assertFalse(self.pdf.exists())

    def test_clean_layout_writes_odt_and_pdf(self):
        self.write_draft("# Jane Doe\n\n## Profile\n\nDraft profile.\n")
        which, layout, baseline = self.layout_case(tailored_pages=1)
        with which, layout, baseline:
            lines = self.render()
        self.assertEqual(lines[-1], "pdf: final CV PDF written")
        self.assertTrue(self.odt.exists() and self.pdf.exists())


if __name__ == "__main__":
    unittest.main()
