from django.apps import AppConfig


class ConverterConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'converter'

    def ready(self):
        # Monkeypatch pymupdf.Rect to provide get_area() expected by pdf2docx
        try:
            import fitz
            Rect = fitz.Rect

            if not hasattr(Rect, 'get_area'):
                def get_area(self):
                    try:
                        return float(self.width * self.height)
                    except Exception:
                        # fallback for tuple-like rects
                        try:
                            x0, y0, x1, y1 = self
                            return float(abs((x1 - x0) * (y1 - y0)))
                        except Exception:
                            return 0.0

                setattr(Rect, 'get_area', get_area)
        except Exception:
            # fitz not available; nothing to patch
            pass
