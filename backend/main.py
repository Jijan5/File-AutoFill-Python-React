from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import io
import xml.etree.ElementTree as ET
from pypdf import PdfReader

app = FastAPI()

#config CORD for React
app.add_middleware(
  CORSMiddleware,
  allow_origins=["http://localhost:5173"],
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)

#list columns
EXPECTED_COLUMNS = [
    "student_name", "student_email", "student_phone", "student_address",
    "parent_phone", "parent_student_name", "student_grades",
    "total_student_permitted", "total_student_absent", "total_student_sick",
    "student_result"
]

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
  # validate size
  content = await file.read()
  if len(content) > MAX_FILE_SIZE:
    raise HTTPException(status_code=413, detail="File size exceeds the limit")
  
  