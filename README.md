pdf_to_word
===========

This project converts PDFs to Word (.docx). For scanned PDFs the project uses Tesseract OCR (via pytesseract).

Windows: installing Tesseract and configuring the project
-------------------------------------------------------

1) Install Tesseract-OCR for Windows
   - Download the installer from the official repository: https://github.com/tesseract-ocr/tesseract
     or directly from the Windows binaries: https://github.com/UB-Mannheim/tesseract/wiki
   - Run the installer (default path is usually C:\Program Files\Tesseract-OCR\tesseract.exe)

2) Verify installation
   - Open PowerShell and run:

     tesseract --version

   - If the command prints version info, Tesseract is on your PATH and pytesseract should find it.

3) If `tesseract --version` does NOT work, either add Tesseract to your PATH or set the
   TESSERACT_CMD environment variable to the full executable path. Example (PowerShell):

     # set for current session
     $env:TESSERACT_CMD = 'C:\\Program Files\\Tesseract-OCR\\tesseract.exe'

     # set permanently (for current user)
     [Environment]::SetEnvironmentVariable('TESSERACT_CMD', 'C:\\Program Files\\Tesseract-OCR\\tesseract.exe', 'User')

   After setting this variable you may need to restart your development server/terminal.

4) Project settings
   - The app will read `TESSERACT_CMD` from the environment (if present) and configure pytesseract.
   - You can also make sure the executable is on the system PATH so no additional config is needed.

Troubleshooting
---------------
- If you still see "OCR failed: Tesseract not found", check your environment variable and PATH, restart your terminal and the Django server, and verify `tesseract --version` works.
- Logs will contain an error message indicating the missing executable; check your server logs for details.

