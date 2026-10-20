#!/usr/bin/env python3
"""Build and validate a document pair locally from a versioned private profile."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unicodedata
import zipfile
from xml.dom import minidom as D
from xml.parsers.expat import ExpatError

import cv
import cover_letter
import populate_cv
from output_paths import check_output


class BuildError(ValueError):
    """A diagnostic safe to display in hosted tool output."""


def pinned_file(profile, base, key):
    entry = profile[key]
    path = (base / entry['path']).resolve()
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry['sha256']:
        raise BuildError(f'Profile {key} fingerprint changed; validate the template profile before building.')
    return path


def words(text):
    return Counter(re.findall(r'\w+', unicodedata.normalize('NFKC', text).casefold()))


def verify_pdf(odt, pdf, pages, fields):
    """Check content multiplicity and field geometry without emitting private text."""
    try:
        import pymupdf
    except ImportError:
        raise BuildError('PDF validation requires JOBJIMMY_PY_WITH=pymupdf.') from None
    with zipfile.ZipFile(odt) as archive:
        doc = D.parseString(archive.read('content.xml'))
    expected = words(' '.join(cover_letter.visible(p) for p in cv.paragraphs(doc)))
    if not expected:
        raise BuildError('Generated ODT has no verifiable text.')
    with pymupdf.open(pdf) as document:
        if len(document) != pages:
            raise BuildError('PDF page count differs from the profile.')
        actual = words(' '.join(page.get_text() for page in document))
        if any(actual[token] != count for token, count in expected.items()):
            raise BuildError('PDF text differs from ODT: missing or duplicated content.')
        for field in fields:
            page_number = field['page']
            if not 1 <= page_number <= len(document):
                raise BuildError('Field page is outside the document.')
            page = document[page_number - 1]
            region = pymupdf.Rect(field['rect'])
            if region.is_empty or not page.rect.contains(region):
                raise BuildError('Field rectangle is outside the page.')
            rectangles = []
            for text in field['text'].splitlines():
                hits = page.search_for(text)
                if not hits:
                    raise BuildError('Required field text is absent from its assigned page.')
                rectangles.extend(hits)
            if any(not region.contains(rect) for rect in rectangles):
                raise BuildError('Field text exceeds its assigned rectangle.')
            line_positions = {round(rect.y0, 1) for rect in rectangles}
            if len(line_positions) > field['max_lines']:
                raise BuildError('Field exceeds its rendered line budget.')
            # The rectangle is reserved for this field, not neighbouring content.
            region_text = words(page.get_textbox(region))
            if region_text != words(field['text']):
                raise BuildError('Field rectangle contains missing or overlapping text.')


def export_pdf(odt, output):
    executable = shutil.which('soffice') or '/Applications/LibreOffice.app/Contents/MacOS/soffice'
    if not Path(executable).is_file():
        raise BuildError('LibreOffice is unavailable.')
    with tempfile.TemporaryDirectory(prefix='office-', dir=output.parent) as temporary:
        profile = (Path(temporary) / 'profile').resolve().as_uri()
        try:
            result = subprocess.run(
                [executable, '-env:UserInstallation=' + profile, '--headless',
                 '--convert-to', 'pdf', '--outdir', temporary, str(odt.resolve())],
                capture_output=True, timeout=120)
        except subprocess.TimeoutExpired:
            raise BuildError('LibreOffice export timed out.') from None
        rendered = Path(temporary) / (odt.stem + '.pdf')
        if result.returncode or not rendered.is_file():
            raise BuildError('LibreOffice export failed; diagnostics withheld.')
        rendered.replace(output)


def publish_pair(staged, destinations):
    """Publish only after validation, rolling back both outputs on write failure."""
    backups = [path.read_bytes() if path.exists() else None for path in destinations]
    try:
        for source, destination in zip(staged, destinations):
            source.replace(destination)
    except OSError:
        for destination, previous in zip(destinations, backups):
            if previous is None:
                destination.unlink(missing_ok=True)
            else:
                destination.write_bytes(previous)
        raise


def build(markdown, profile_path, output):
    markdown, profile_path, output = map(Path, (markdown, profile_path, output))
    if output.suffix != '.odt':
        raise BuildError('Build output must end in .odt; the PDF uses the same stem.')
    profile = json.loads(profile_path.read_text(encoding='utf-8'))
    if profile.get('schema') != 1 or profile.get('kind') not in ('cv', 'letter', 'master'):
        raise BuildError('Unsupported build profile schema or kind.')
    base = profile_path.resolve().parent
    template = pinned_file(profile, base, 'template')
    kind = profile['kind']
    config = pinned_file(profile, base, 'anchors') if kind == 'letter' else None
    layout = pinned_file(profile, base, 'layout') if kind != 'letter' else None
    identity = (base / profile['identity']).resolve() if profile.get('identity') else None
    sources = [markdown, profile_path, template] + [p for p in (config, layout, identity) if p]
    destinations = [output, output.with_suffix('.pdf')]
    for path in destinations:
        check_output(path, *sources)
        if path.resolve() in {p.resolve() for p in sources}:
            raise BuildError('Output must not replace a build input.')
    output.parent.mkdir(parents=True, exist_ok=True)
    fields = []
    if kind != 'letter':
        specification = profile['tagline']
        if kind == 'cv':
            with zipfile.ZipFile(template) as archive:
                mapping = json.loads(archive.read(cv.MAP))
            values = cv.read_markdown(markdown, mapping)
            text = values[specification['block']]
            if not isinstance(text, str):
                raise BuildError('Tagline must be a prose block.')
        else:
            body, _ = populate_cv.parse_markdown(markdown)
            text = '\n'.join(populate_cv.pack_taglines(body['taglines']))
        if (not text.strip() or len(text.splitlines()) > specification['max_lines']
                or any(len(line) > specification['max_chars'] for line in text.splitlines())):
            raise BuildError('Tagline exceeds its budget; revise the approved draft before building.')
        fields = [dict(specification, text=text)]
    with tempfile.TemporaryDirectory(prefix='document-build-', dir=output.parent) as temporary:
        odt, pdf = Path(temporary) / 'document.odt', Path(temporary) / 'document.pdf'
        if kind == 'letter':
            cover_letter.render(markdown, template, odt, config_path=config, identity=identity)
        elif kind == 'cv':
            cv.render(markdown, template, odt)
        else:
            populate_cv.populate(markdown, template, odt)
        export_pdf(odt, pdf)
        if kind == 'letter' and cover_letter.pdf_page_count(pdf) > 1:
            cover_letter.render(markdown, template, odt, config_path=config,
                                identity=identity, compact_title_gap=True)
            export_pdf(odt, pdf)
        verify_pdf(odt, pdf, 1 if kind == 'letter' else profile['pages'], fields)
        if kind != 'letter':
            import check_layout
            expected = check_layout.load_config(layout)
            if not check_layout.check(pdf, expected)['passed']:
                raise BuildError('CV layout preflight failed; previous outputs retained.')
        publish_pair([odt, pdf], destinations)
    return destinations


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('markdown', type=Path)
    parser.add_argument('profile', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        build(args.markdown, args.profile, args.output)
    except BuildError as error:
        parser.exit(1, f'Build failed: {error}\n')
    except (OSError, ValueError, KeyError, TypeError, IndexError, ExpatError, zipfile.BadZipFile):
        parser.exit(1, 'Build failed: check inputs, profile and outputs locally; no successful current build.\n')
    print('Validated ODT and PDF built from the current draft.')


if __name__ == '__main__':
    main()
