"""Optional PDF regeneration. Requires playwright, PyMuPDF and local Chromium."""
import argparse
import tempfile
from pathlib import Path
import fitz
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--chromium',help='Path to Chromium or Chrome. Default: Playwright Chromium.')
args=parser.parse_args()
with sync_playwright() as playwright, tempfile.TemporaryDirectory() as tmp:
    browser=playwright.chromium.launch(executable_path=args.chromium)
    for lang, page_name, filename in [('es','cv.html','cv'),('en','en/cv.html','cv-en')]:
        page=browser.new_page()
        page.goto((ROOT/page_name).as_uri())
        page.emulate_media(media='print',color_scheme='light')
        for with_photo in (False, True):
            page.locator('body').evaluate("(body, ats) => body.classList.toggle('ats', ats)", not with_photo)
            page.locator('.portrait').evaluate("image => image.decode()")
            output_name = filename + ('-foto' if with_photo else '')
            raw=page.pdf(prefer_css_page_size=True,display_header_footer=False,tagged=True)
            with fitz.open(stream=raw,filetype='pdf') as document:
                if len(document)!=1:
                    raise RuntimeError(f'{filename}: revise pagination before replacing the PDF.')
                for sheet in document:
                    for link in sheet.get_links():
                        if link.get('uri','').startswith(('https://','mailto:')):
                            continue
                        sheet.delete_link(link)
                document.del_xml_metadata()
                document.set_metadata({})
                document.set_metadata({'title':page.locator('.cv h1').inner_text()+' | CV ('+lang.upper()+')'})
                clean=Path(tmp)/(output_name+'.pdf')
                document.save(clean,garbage=4,clean=True,deflate=True)
                (ROOT/'downloads'/(output_name+'.pdf')).write_bytes(clean.read_bytes())
        page.close()
    browser.close()
