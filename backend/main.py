from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import io
import xml.etree.ElementTree as ET
from pypdf import PdfReader

app = FastAPI()

# Konfigurasi CORS agar Frontend React bisa mengakses API ini
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Dalam produksi, ganti "*" dengan URL frontend spesifik Anda
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Daftar kolom yang diharapkan oleh Frontend
EXPECTED_COLUMNS = [
    "student_name", "student_email", "student_phone", "student_address",
    "parent_phone", "parent_student_name", "student_grades",
    "total_student_permitted", "total_student_absent", "total_student_sick",
    "student_result"
]

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    # 1. Validasi Ukuran File (Membaca konten ke memori)
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Ukuran file melebihi batas 10MB")

    # 2. Deteksi Ekstensi
    filename = file.filename.lower()
    file_ext = filename.split(".")[-1]
    
    data = []

    try:
        # 3. Parsing Berdasarkan Tipe File
        if file_ext == 'csv':
            # Membaca CSV dengan deteksi otomatis separator (koma/titik koma) dan encoding
            try:
                # engine='python' & sep=None membiarkan pandas menebak separatornya
                df = pd.read_csv(io.BytesIO(content), sep=None, engine='python')
            except UnicodeDecodeError:
                # Fallback jika encoding bukan UTF-8 (misal format lama Windows)
                df = pd.read_csv(io.BytesIO(content), sep=None, engine='python', encoding='latin1')
            # Mengisi nilai NaN dengan string kosong agar JSON valid
            df = df.fillna("")
            data = df.to_dict(orient='records')
            
        elif file_ext == 'xlsx':
            # Membaca Excel Modern (.xlsx)
            df = pd.read_excel(io.BytesIO(content), engine='openpyxl')
            df = df.fillna("")
            data = df.to_dict(orient='records')
            
        elif file_ext == 'xls':
            # Membaca Excel Lama (.xls)
            df = pd.read_excel(io.BytesIO(content), engine='xlrd')
            df = df.fillna("")
            data = df.to_dict(orient='records')
            
        elif file_ext == 'xml':
            # Membaca XML
            data = parse_xml(content)
            
        elif file_ext == 'pdf':
            # Membaca PDF (Sangat terbatas, tergantung layout PDF)
            data = parse_pdf(content)
            
        else:
            raise HTTPException(status_code=400, detail="Format file tidak didukung. Gunakan CSV, XML, XLSX, atau PDF.")

        # 4. Mapping dan Normalisasi Data
        # Memastikan setiap baris memiliki key yang sesuai dengan EXPECTED_COLUMNS
        processed_data = []
        for row in data:
            new_row = {}
            # Iterasi semua kolom yang ada di file yang diupload
            for key, val in row.items():
                # Normalisasi key untuk pengecekan (lowercase & ganti spasi dengan underscore)
                # Contoh: "Student Name" -> "student_name"
                normalized_key = str(key).lower().strip().replace(" ", "_")
                
                # Jika key hasil normalisasi ada di daftar EXPECTED, gunakan format standar tersebut
                if normalized_key in EXPECTED_COLUMNS:
                    final_key = normalized_key
                else:
                    # Jika tidak (kolom baru/dinamis), gunakan key asli dari file
                    final_key = str(key)

                new_row[final_key] = str(val) if val is not None else ""
            processed_data.append(new_row)

        return {"data": processed_data}

    except Exception as e:
        print(f"Error processing file: {e}")
        raise HTTPException(status_code=500, detail=f"Gagal memproses file: {str(e)}")

def parse_xml(content):
    """Parsing file XML sederhana. Asumsi struktur <root><row><col>val</col></row></root>"""
    try:
        root = ET.fromstring(content)
        rows = []
        # Iterasi setiap elemen anak dari root (diasumsikan sebagai baris data)
        for child in root:
            row_data = {}
            for item in child:
                row_data[item.tag] = item.text
            rows.append(row_data)
        return rows
    except ET.ParseError:
        raise Exception("Format XML tidak valid")

def parse_pdf(content):
    """Parsing PDF sederhana (Ekstraksi Teks)."""
    # Catatan: PDF tidak memiliki struktur tabel bawaan yang mudah dibaca mesin seperti CSV.
    # Kode ini hanya mengekstrak teks mentah. Untuk tabel PDF, diperlukan library khusus seperti 'tabula-py'
    # atau layout PDF yang sangat spesifik.
    reader = PdfReader(io.BytesIO(content))
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    
    # Disini kita kembalikan list kosong atau dummy karena parsing tabel PDF kompleks
    # Jika Anda punya format PDF spesifik, logika parsing teks harus disesuaikan di sini.
    return [] 