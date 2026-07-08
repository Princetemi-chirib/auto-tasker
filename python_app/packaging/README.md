# Packaging (Windows)

This project is intentionally simple to package.

## Option A: PyInstaller (recommended)

```powershell
cd "c:\Users\adeni\Downloads\auto tasker"
python_app\.venv\Scripts\python -m pip install pyinstaller
python_app\.venv\Scripts\pyinstaller -F -w -n AutoTasker python_app\__main__.py
```

Output: `dist/AutoTasker.exe`

## Notes
- If you use OCR later (`pytesseract`), you’ll need to ship the Tesseract binary separately or bundle it.

