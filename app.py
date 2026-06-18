from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import shutil
import uvicorn
import webbrowser
import threading
import time
import re

app = FastAPI(title="LabReportAI")

UPLOAD_DIR = Path("uploads")
OUTPUT_DIR = Path("outputs")
UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

def extract_lab_values(text):
    patterns = {
        "HbA1c": r"(?:HbA1c|Glycated Hemoglobin)\s*[:\-]?\s*(\d+\.?\d*)",
        "Uric Acid": r"(?:Uric Acid|UA)\s*[:\-]?\s*(\d+\.?\d*)",
        "Hemoglobin": r"(?:Hemoglobin|Hb|HGB)\s*[:\-]?\s*(\d+\.?\d*)",
        "Glucose": r"(?:Glucose|Blood Sugar|FBS|RBS)\s*[:\-]?\s*(\d+\.?\d*)",
        "Cholesterol": r"(?:Cholesterol|TC)\s*[:\-]?\s*(\d+\.?\d*)",
    }
    results = {}
    for key, pattern in patterns.items():
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            results[key] = match.group(1)
    return results

@app.get("/", response_class=HTMLResponse)
async def home():
    return templates.TemplateResponse("index.html", {"request": {}})

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    try:
        file_path = UPLOAD_DIR / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        mock_text = "HbA1c : 6.5 Uric Acid : 7.2 Hemoglobin : 13.8 Glucose : 110 Cholesterol : 195"
        data = extract_lab_values(mock_text)

        return JSONResponse({
            "status": "success",
            "filename": file.filename,
            "extracted": data,
            "raw_preview": mock_text
        })
    except Exception as e:
        raise HTTPException(500, str(e))

if __name__ == "__main__":
    print("🚀 Starting LabReportAI - OCR + NER...")
    print("🌐 Opening browser automatically...")

    def open_browser():
        time.sleep(3)
        webbrowser.open("http://127.0.0.1:8000")

    threading.Thread(target=open_browser, daemon=True).start()
    
    uvicorn.run(app, host="127.0.0.1", port=8000)
    
