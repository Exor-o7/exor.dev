"""Export the public v3 DOCX to a verified, two-page, selectable-text PDF.

Requires pypdf and Microsoft Word on Windows, or LibreOffice on PATH.
The versioned DOCX is the only source; there is no separate career-text fallback.
"""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from zipfile import ZipFile
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/resume-v3-public.docx'
OUTPUT = ROOT / 'output/pdf/conley-dannels-resume.pdf'
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}


def source_paragraphs():
    with ZipFile(SOURCE) as archive:
        document = ET.fromstring(archive.read('word/document.xml'))
    return [''.join(p.itertext()) for p in document.findall('.//w:body/w:p', NS)]


def normalized(text):
    return re.sub(r'[^a-z0-9]+', '', text.lower())


class ResumeText(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.feed(html)

    def handle_data(self, data):
        self.parts.append(data)


def verify_website():
    paragraphs = source_paragraphs()
    html = (ROOT / 'resume.html').read_text(encoding='utf-8')
    text = normalized(' '.join(ResumeText(html).parts))
    # Summary, every skills row, every employment bullet, independent work, education.
    indices = [4, *range(6, 11), *range(14, 17), 18, *range(21, 26),
               *range(28, 31), 33, 34, *range(36, 39), 40, 41]
    for index in indices:
        if normalized(paragraphs[index]) not in text:
            raise ValueError(f'Resume page differs from v3: {paragraphs[index][:90]}')
    for required in ('Jan 2020 – Jan 2023 (expired)', 'conley@exor.dev', 'available on request'):
        if required not in html:
            raise ValueError(f'Resume page missing: {required}')
    print('PASS: resume page summary, skills, employment bullets, independent work, education, credentials, privacy.')


def verify(pdf):
    paragraphs = source_paragraphs()
    source = '\n'.join(paragraphs)
    phone = r'\b\d{3}[) .-]+\d{3}[ .-]+\d{4}\b'
    if re.search(phone, source):
        raise ValueError('Public DOCX must preserve the private-phone setting.')
    reader = PdfReader(pdf)
    if len(reader.pages) != 2:
        raise ValueError(f'Expected two pages, got {len(reader.pages)}; PDF not replaced.')
    text = '\n'.join(page.extract_text() or '' for page in reader.pages)
    if any(len(page.extract_text() or '') < 100 for page in reader.pages):
        raise ValueError('Both pages must contain selectable text.')
    for paragraph in paragraphs:
        if normalized(paragraph) not in normalized(text):
            raise ValueError(f'Export lost source text: {paragraph[:90]}')
    for required in ('conley@exor.dev', 'two years', 'General Studies', 'expired'):
        if required not in text:
            raise ValueError(f'Missing v3 content: {required}')
    if re.search(phone, text):
        raise ValueError('Public PDF contains a phone number.')
    print('PASS: two pages, selectable text, complete v3 source content, phone privacy.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Validate the existing PDF without exporting')
    args = parser.parse_args()
    if args.check:
        verify(OUTPUT)
        verify_website()
        return
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    (ROOT / 'tmp').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='resume-v3-', dir=ROOT / 'tmp', ignore_cleanup_errors=True) as directory:
        temporary = Path(directory)
        if os.name == 'nt':
            candidate = temporary / OUTPUT.name
            subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass',
                            '-File', str(ROOT / 'scripts/export_resume.ps1'),
                            '-Source', str(SOURCE), '-Destination', str(candidate)], check=True)
        else:
            soffice = shutil.which('soffice')
            if not soffice:
                raise RuntimeError('Install LibreOffice; no outdated-content fallback is provided.')
            subprocess.run([soffice, f'-env:UserInstallation={temporary.as_uri()}/profile',
                            '--headless', '--convert-to', 'pdf:writer_pdf_Export',
                            '--outdir', str(temporary), str(SOURCE)], check=True)
            candidate = temporary / SOURCE.with_suffix('.pdf').name
        verify(candidate)
        shutil.copyfile(candidate, OUTPUT)
    print(f'Created {OUTPUT}')


if __name__ == '__main__':
    main()
