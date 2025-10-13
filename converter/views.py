import os
import io
from django.conf import settings
from django.http import FileResponse, HttpResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from .forms import UploadPDFForm
from pdf2docx import Converter
from docx import Document
import fitz  # PyMuPDF
from PIL import Image
import pytesseract


def index(request):
    if request.method == 'POST':
        form = UploadPDFForm(request.POST, request.FILES)
        if form.is_valid():
            pdf = form.cleaned_data['pdf_file']
            # save uploaded file to media/tmp
            tmp_dir = settings.MEDIA_ROOT / 'tmp'
            tmp_dir.mkdir(parents=True, exist_ok=True)
            pdf_path = tmp_dir / pdf.name
            with open(pdf_path, 'wb') as f:
                for chunk in pdf.chunks():
                    f.write(chunk)

            # convert to docx
            docx_name = os.path.splitext(pdf.name)[0] + '.docx'
            docx_path = tmp_dir / docx_name
            conv_failed = False
            conv_error = None
            try:
                cv = Converter(str(pdf_path))
                # If user didn't specify docx filename, pdf2docx default is fine
                cv.convert(str(docx_path))
                cv.close()
            except Exception as e:
                conv_failed = True
                conv_error = e

            # If converted docx is empty (likely scanned PDF), try OCR fallback
            try:
                from docx import Document as DocxReader
                doc_reader = DocxReader(str(docx_path))
                has_text = any(p.text.strip() for p in doc_reader.paragraphs)
            except Exception:
                has_text = False

            if not has_text or conv_failed:
                # OCR fallback: render each page to image and extract text
                try:
                    # configure tesseract path if provided in settings
                    if getattr(settings, 'TESSERACT_CMD', None):
                        pytesseract.pytesseract.tesseract_cmd = str(settings.TESSERACT_CMD)

                    doc = fitz.open(str(pdf_path))
                    docx = Document()
                    for page in doc:
                        pix = page.get_pixmap(dpi=200)
                        img_bytes = pix.tobytes("png")
                        img = Image.open(io.BytesIO(img_bytes))
                        # optional preprocessing could go here (grayscale, threshold)
                        try:
                            text = pytesseract.image_to_string(img)
                        except pytesseract.TesseractNotFoundError as tnfe:
                            # Log the error server-side and return an actionable message to the user.
                            # Avoid exposing internal stack traces to the client.
                            try:
                                import logging
                                logger = logging.getLogger(__name__)
                                logger.error('Tesseract not found: %s', tnfe)
                            except Exception:
                                pass
                            help_msg = (
                                'OCR failed: Tesseract not found.\n'
                                'Install Tesseract on the host machine and either add it to the system PATH or set '
                                'the TESSERACT_CMD environment variable in your deployment. See README for details.'
                            )
                            return HttpResponse(help_msg, status=500)
                        # simple paragraph split
                        for line in text.splitlines():
                            if line.strip():
                                docx.add_paragraph(line.strip())
                    docx.save(str(docx_path))
                except Exception as e:
                    # if conversion failed and OCR also failed, prefer the conversion error message
                    if conv_failed and conv_error:
                        return HttpResponse(f'Conversion failed: {conv_error} \nOCR fallback also failed: {e}', status=500)
                    return HttpResponse(f'OCR fallback failed: {e}', status=500)

            # offer file for download
            return redirect(reverse('converter:download') + f'?file={docx_name}')
    else:
        form = UploadPDFForm()
    return render(request, 'converter/index.html', {'form': form})


def download(request):
    fname = request.GET.get('file')
    if not fname:
        return HttpResponse('No file specified', status=400)
    file_path = settings.MEDIA_ROOT / 'tmp' / fname
    if not file_path.exists():
        return HttpResponse('File not found', status=404)
    return FileResponse(open(file_path, 'rb'), as_attachment=True, filename=fname)
from django.shortcuts import render

# Create your views here.
