import os

from fastapi import APIRouter
from fastapi import File
from fastapi import HTTPException
from fastapi import UploadFile
from fastapi.concurrency import run_in_threadpool

from app.config import MAX_FILE_SIZE_IN_BYTES
from app.config import UPLOAD_FOLDER
from app.services.rag import index_pdf


router = APIRouter()

@router.post("/upload")
async def upload_pdf(file: UploadFile  = File(None)):
    try:
        if file is None:
            raise HTTPException(status_code=400, detail="No file was uploaded. Please select a PDF file.")
        original_filename = file.filename
        if original_filename is None:
            raise HTTPException(status_code=400,detail="No file was uploaded. Please select a PDF file.")
        if original_filename == "":
            raise HTTPException(status_code=400,detail="No file was uploaded. Please select a PDF file.")
        safe_filename = os.path.basename(original_filename)
        lower_case_filename = safe_filename.lower()
        if not lower_case_filename.endswith(".pdf"):
            raise HTTPException(status_code=400,detail="Wrong file type. Only PDF files are allowed.")
        if file.content_type != "application/pdf":
            raise HTTPException(status_code=400,detail="Wrong file type. Only PDF files are allowed.")
        file_contents = await file.read()
        file_size = len(file_contents)
        if file_size == 0:
            raise HTTPException(status_code=400,detail="The uploaded file is empty.")
        if file_size > MAX_FILE_SIZE_IN_BYTES:
            raise HTTPException(status_code=413,detail="File is too large. Maximum allowed size is 20 MB." )
        if not file_contents.startswith(b"%PDF"):
            raise HTTPException(status_code=400,detail="Wrong file type. This file is not a real PDF.")
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        save_path = os.path.join(UPLOAD_FOLDER, safe_filename)
        with open(save_path, "wb") as saved_file:
            saved_file.write(file_contents)
        chunk_count = await run_in_threadpool(index_pdf, save_path, safe_filename)
        if chunk_count == 0:
            raise HTTPException(status_code=400,detail="No readable text found in this PDF. It may be a scanned image PDF.")
        return {"success": True,"filename": safe_filename,"message": "PDF uploaded successfully."}
    except HTTPException as http_error:
        raise http_error
    except Exception as error:
        print("Upload error:", error)
        raise HTTPException(status_code=500,detail="Something went wrong while uploading the PDF.")
