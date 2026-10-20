"""Synthetic build regression tests; no private templates or source documents."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import build_documents as build


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / 'draft.md'
        self.source.write_text('Approved synthetic text')
        self.template = self.root / 'template.odt'
        self.template.write_bytes(b'template')
        self.anchors = self.root / 'anchors.json'
        self.anchors.write_text('{}')
        def pin(path):
            return {'path': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
        self.profile = self.root / 'profile.json'
        self.profile.write_text(json.dumps({'schema': 1, 'kind': 'letter',
                                           'template': pin(self.template), 'anchors': pin(self.anchors)}))
        self.output = self.root / 'letter.odt'
        self.pdf = self.output.with_suffix('.pdf')

    def render(self, source, template, output, **kwargs):
        output.write_bytes(b'new compact odt' if kwargs.get('compact_title_gap') else b'new odt')

    def export(self, source, output):
        output.write_bytes(b'%PDF-1.4\n/Type /Page\n')

    def test_rebuild_replaces_both_and_does_not_hydrate_over_source(self):
        for _ in range(2):
            with patch.object(build.cover_letter, 'render', side_effect=self.render), \
                 patch.object(build, 'export_pdf', side_effect=self.export), \
                 patch.object(build, 'verify_pdf'):
                build.build(self.source, self.profile, self.output)
            self.assertEqual(self.output.read_bytes(), b'new odt')
            self.assertTrue(self.pdf.read_bytes().startswith(b'%PDF'))
            self.assertEqual(self.source.read_text(), 'Approved synthetic text')

    def test_validation_failure_preserves_previous_pair(self):
        self.output.write_bytes(b'old odt')
        self.pdf.write_bytes(b'old pdf')
        with patch.object(build.cover_letter, 'render', side_effect=self.render), \
             patch.object(build, 'export_pdf', side_effect=self.export), \
             patch.object(build, 'verify_pdf', side_effect=ValueError('invalid')), \
             self.assertRaises(ValueError):
            build.build(self.source, self.profile, self.output)
        self.assertEqual(self.output.read_bytes(), b'old odt')
        self.assertEqual(self.pdf.read_bytes(), b'old pdf')

    def test_overflow_retries_only_the_known_gap(self):
        with patch.object(build.cover_letter, 'render', side_effect=self.render) as render, \
             patch.object(build, 'export_pdf', side_effect=self.export), \
             patch.object(build.cover_letter, 'pdf_page_count', return_value=2), \
             patch.object(build, 'verify_pdf'):
            build.build(self.source, self.profile, self.output)
        self.assertEqual(render.call_count, 2)
        self.assertTrue(render.call_args.kwargs['compact_title_gap'])

    def test_template_drift_fails_before_rendering(self):
        self.template.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'fingerprint'):
            build.build(self.source, self.profile, self.output)
        self.assertFalse(self.output.exists())

    def test_publication_failure_rolls_back_pair(self):
        first, second = self.root / 'stage.odt', self.root / 'missing.pdf'
        first.write_bytes(b'new')
        self.output.write_bytes(b'old odt')
        self.pdf.write_bytes(b'old pdf')
        with self.assertRaises(OSError):
            build.publish_pair([first, second], [self.output, self.pdf])
        self.assertEqual(self.output.read_bytes(), b'old odt')
        self.assertEqual(self.pdf.read_bytes(), b'old pdf')


class PDFTests(unittest.TestCase):
    def test_content_and_tagline_geometry(self):
        try:
            import pymupdf
        except ImportError:
            self.skipTest('PyMuPDF not installed')
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            odt, pdf = root / 'test.odt', root / 'test.pdf'
            with zipfile.ZipFile(odt, 'w') as archive:
                archive.writestr('content.xml',
                                 '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
                                 'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0">'
                                 '<office:body><office:text><text:p>Platform leadership</text:p>'
                                 '</office:text></office:body></office:document-content>')
            with pymupdf.open() as document:
                page = document.new_page()
                page.insert_text((40, 50), 'Platform leadership')
                document.save(pdf)
            field = {'text': 'Platform leadership', 'page': 1, 'rect': [30, 30, 250, 65], 'max_lines': 1}
            build.verify_pdf(odt, pdf, 1, [field])
            with self.assertRaisesRegex(ValueError, 'rectangle'):
                build.verify_pdf(odt, pdf, 1, [dict(field, rect=[30, 30, 50, 65])])
            with self.assertRaisesRegex(ValueError, 'page count'):
                build.verify_pdf(odt, pdf, 2, [field])
            with pymupdf.open(pdf) as document:
                document[0].insert_text((40, 90), 'Platform leadership')
                document.save(root / 'duplicate.pdf')
            with self.assertRaisesRegex(ValueError, 'duplicated'):
                build.verify_pdf(odt, root / 'duplicate.pdf', 1, [field])


if __name__ == '__main__':
    unittest.main()
