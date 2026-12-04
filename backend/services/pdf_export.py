import io
import logging
import sys

if sys.platform == 'win32':
    try:
        from xhtml2pdf import pisa
        XHTML2PDF_INSTALLED = True
    except ImportError:
        XHTML2PDF_INSTALLED = False
else:
    try:
        from weasyprint import HTML
        WEASYPRINT_INSTALLED = True
    except ImportError:
        WEASYPRINT_INSTALLED = False

logger = logging.getLogger('ats_resume_scorer')

def generate_combined_pdf(html_docs: dict[str, str]) -> bytes:
    if sys.platform == 'win32':
        if not XHTML2PDF_INSTALLED:
            raise ImportError("xhtml2pdf is not installed. PDF generation unavailable.")

        from PyPDF2 import PdfMerger

        merger = PdfMerger()
        try:
            for name, html_str in html_docs.items():
                pdf_buffer = io.BytesIO()
                result = pisa.CreatePDF(html_str, dest=pdf_buffer)
                if result.err:
                    raise RuntimeError(f"Could not render PDF section: {name}")
                merger.append(io.BytesIO(pdf_buffer.getvalue()))

            combined_pdf = io.BytesIO()
            merger.write(combined_pdf)
            return combined_pdf.getvalue()
        finally:
            merger.close()

    if not WEASYPRINT_INSTALLED:
        raise ImportError("WeasyPrint is not installed. PDF generation unavailable.")
        
    documents = []
    
    # Render all 3 HTML strings to WeasyPrint Document objects
    for name, html_str in html_docs.items():
        doc = HTML(string=html_str).render()
        documents.append(doc)
    
    # Merge them into the first document
    first_doc = documents[0]
    for other_doc in documents[1:]:
        for page in other_doc.pages:
            first_doc.pages.append(page)
            
    # Write combined PDF bytes
    pdf_bytes = first_doc.write_pdf()
    return pdf_bytes
