# PDF to Word Django App

## Deploying to Render

1. **Install Tesseract OCR on Render**
   - Render does not support custom OS packages in free tier. For OCR, you need a paid plan or use a Dockerfile to install Tesseract.
   - If you use Docker, add Tesseract install steps in your Dockerfile.

2. **Static & Media Files**
   - Use WhiteNoise for static files (add `whitenoise` to requirements and middleware).
   - For media (uploads), use a cloud storage (e.g., AWS S3) or Render Disk.

3. **Environment Variables**
   - Set `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, and any other secrets in Render dashboard.

4. **Build & Start Commands**
   - Build: `pip install -r requirements.txt`
   - Start: `gunicorn pdf2word.wsgi:application`

5. **render.yaml**
   - Already included for Render deployment.

6. **Procfile**
   - Already included for Gunicorn.

## Quick Deploy Steps

- Push your code to GitHub.
- Create a new Web Service in Render, connect your repo.
- Render will auto-detect Python and use `requirements.txt`, `render.yaml`, and `Procfile`.
- Set environment variables in Render dashboard.
- For OCR, use a paid plan or Dockerfile to install Tesseract.

## Notes
- If you need help with Dockerfile or S3 setup, let me know!
