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
                        # use lower dpi to reduce memory usage in constrained environments
                        pix = page.get_pixmap(dpi=150)
                        img_bytes = pix.tobytes("png")
                        img = Image.open(io.BytesIO(img_bytes))
                        # convert to grayscale and downscale very large images to save memory/time
                        try:
                            img = img.convert('L')
                            max_width = 2000
                            if getattr(img, 'width', None) and img.width > max_width:
                                ratio = max_width / float(img.width)
                                new_size = (int(img.width * ratio), int(img.height * ratio))
                                img = img.resize(new_size, Image.LANCZOS)
                        except Exception:
                            # if preprocessing fails, continue with original image
                            pass

                        # Perform OCR with robust error handling so a single page OCR failure
                        # doesn't crash the worker. Log errors and continue.
                        try:
                            text = pytesseract.image_to_string(img)
                        except pytesseract.TesseractNotFoundError as tnfe:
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
                        except Exception as e:
                            try:
                                import logging
                                logger = logging.getLogger(__name__)
                                logger.exception('OCR error on page: %s', e)
                            except Exception:
                                pass
                            # skip this page if OCR failed
                            continue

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
