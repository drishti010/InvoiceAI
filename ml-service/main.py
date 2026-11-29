
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel

import joblib
import pymupdf
import pytesseract
import io
import os
import time

from PIL import Image
from extractor import extract_invoice_data


app = FastAPI(title="AI Invoice ML Service")


# ==================================================
# 1. CONFIGURE TESSERACT OCR
# ==================================================

if os.name == "nt":
    pytesseract.pytesseract.tesseract_cmd = (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )
else:
    pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"


# ==================================================
# 2. OCR OPTIMIZATION CONFIGURATION
# ==================================================

OCR_CONFIG = "--oem 1 --psm 6"


def run_ocr(image):
    """
    Optimize image for OCR using grayscale
    and Tesseract page segmentation mode 6.
    """

    image = image.convert("L")

    return pytesseract.image_to_string(
        image,
        config=OCR_CONFIG
    )


# ==================================================
# 3. LOAD TRAINED ML PIPELINE
# ==================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "model",
    "expense_pipeline.pkl"
)

pipeline = joblib.load(MODEL_PATH)

print("[STARTUP] ML model loaded successfully.", flush=True)


# ==================================================
# 4. REQUEST MODEL
# ==================================================

class PredictionRequest(BaseModel):
    description: str


# ==================================================
# 5. HOME ENDPOINT
# ==================================================

@app.get("/")
def home():
    return {
        "message": "AI Invoice ML Service is running!"
    }


# ==================================================
# 6. PREDICT EXPENSE CATEGORY
# ==================================================

@app.post("/predict")
def predict_category(request: PredictionRequest):

    description = request.description.strip()

    if not description:
        raise HTTPException(
            status_code=400,
            detail="Description cannot be empty"
        )

    prediction_start = time.perf_counter()

    prediction = pipeline.predict([description])

    prediction_time = time.perf_counter() - prediction_start

    print(
        f"[TIMING] Prediction time: {prediction_time:.2f} seconds",
        flush=True
    )

    return {
        "description": description,
        "category": str(prediction[0])
    }


# ==================================================
# 7. EXTRACT TEXT FROM PDF OR IMAGE
# ==================================================

def read_invoice_text(file_bytes, filename):

    extension = os.path.splitext(filename)[1].lower()

    total_ocr_start = time.perf_counter()

    try:

        # ------------------------------------------
        # PDF PROCESSING
        # ------------------------------------------

        if extension == ".pdf":

            text_parts = []

            pdf_open_start = time.perf_counter()

            with pymupdf.open(
                stream=file_bytes,
                filetype="pdf"
            ) as pdf:

                pdf_open_time = time.perf_counter() - pdf_open_start

                print(
                    f"[TIMING] PDF opening time: {pdf_open_time:.2f}s",
                    flush=True
                )

                total_pages = len(pdf)

                print(
                    f"[INFO] Total PDF pages: {total_pages}",
                    flush=True
                )

                for page_number, page in enumerate(pdf, start=1):

                    page_start = time.perf_counter()

                    # Render PDF page into an image.
                    render_start = time.perf_counter()

                    pix = page.get_pixmap(
                        matrix=pymupdf.Matrix(2, 2)
                    )

                    image_bytes = pix.tobytes("png")

                    image = Image.open(
                        io.BytesIO(image_bytes)
                    )

                    render_time = time.perf_counter() - render_start

                    # Run optimized Tesseract OCR.
                    ocr_start = time.perf_counter()

                    text = run_ocr(image)

                    ocr_time = time.perf_counter() - ocr_start

                    text_parts.append(text)

                    page_total_time = time.perf_counter() - page_start

                    print(
                        f"[TIMING] Page {page_number}/{total_pages} | "
                        f"Rendering: {render_time:.2f}s | "
                        f"OCR: {ocr_time:.2f}s | "
                        f"Total: {page_total_time:.2f}s",
                        flush=True
                    )

            extracted_text = "\n".join(text_parts)

            total_ocr_time = time.perf_counter() - total_ocr_start

            print(
                f"[TIMING] Total PDF OCR time: {total_ocr_time:.2f}s",
                flush=True
            )

            return extracted_text

        # ------------------------------------------
        # IMAGE PROCESSING
        # ------------------------------------------

        elif extension in [".jpg", ".jpeg", ".png"]:

            image_open_start = time.perf_counter()

            image = Image.open(
                io.BytesIO(file_bytes)
            )

            image_open_time = time.perf_counter() - image_open_start

            print(
                f"[TIMING] Image opening time: {image_open_time:.2f}s",
                flush=True
            )

            ocr_start = time.perf_counter()

            extracted_text = run_ocr(image)

            ocr_time = time.perf_counter() - ocr_start

            print(
                f"[TIMING] Image OCR time: {ocr_time:.2f}s",
                flush=True
            )

            return extracted_text

        else:

            raise HTTPException(
                status_code=400,
                detail="Only PDF, JPG and PNG files are supported"
            )

    except HTTPException:
        raise

    except Exception as error:

        print(
            "[ERROR] OCR error:",
            str(error),
            flush=True
        )

        raise HTTPException(
            status_code=500,
            detail="Could not read the uploaded invoice"
        )

    finally:

        total_time = time.perf_counter() - total_ocr_start

        print(
            f"[TIMING] read_invoice_text completed in {total_time:.2f}s",
            flush=True
        )


# ==================================================
# 8. PROCESS UPLOADED INVOICE
# ==================================================

@app.post("/process-invoice")
async def process_invoice(
    invoice: UploadFile = File(...)
):

    process_start = time.perf_counter()

    print("\n========================================", flush=True)
    print("[INFO] NEW INVOICE PROCESSING REQUEST", flush=True)
    print("========================================", flush=True)

    try:

        # ------------------------------------------
        # VALIDATE FILE
        # ------------------------------------------

        if not invoice.filename:

            raise HTTPException(
                status_code=400,
                detail="Invoice filename is missing"
            )

        filename = invoice.filename

        print(
            f"[INFO] File name: {filename}",
            flush=True
        )

        # ------------------------------------------
        # READ UPLOADED FILE
        # ------------------------------------------

        file_read_start = time.perf_counter()

        file_bytes = await invoice.read()

        file_read_time = time.perf_counter() - file_read_start

        print(
            f"[TIMING] File reading time: {file_read_time:.2f}s",
            flush=True
        )

        print(
            f"[INFO] File size: {len(file_bytes) / 1024:.2f} KB",
            flush=True
        )

        if not file_bytes:

            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty"
            )

        # ------------------------------------------
        # EXTRACT TEXT USING OCR
        # ------------------------------------------

        print("\n[STEP 1] Starting OCR...", flush=True)

        ocr_start = time.perf_counter()

        text = read_invoice_text(file_bytes, filename)

        ocr_total_time = time.perf_counter() - ocr_start

        print(
            f"[TIMING] Complete OCR operation: {ocr_total_time:.2f}s",
            flush=True
        )

        print("\n--- OCR TEXT START ---", flush=True)
        print(text, flush=True)
        print("--- OCR TEXT END ---\n", flush=True)

        if not text.strip():

            raise HTTPException(
                status_code=422,
                detail="No readable text found in the invoice"
            )

        # ------------------------------------------
        # EXTRACT INVOICE FIELDS
        # ------------------------------------------

        print("[STEP 2] Extracting invoice fields...", flush=True)

        extraction_start = time.perf_counter()

        extracted = extract_invoice_data(text)

        extraction_time = time.perf_counter() - extraction_start

        print(
            f"[TIMING] Field extraction time: {extraction_time:.2f}s",
            flush=True
        )

        # ------------------------------------------
        # BUILD DESCRIPTION FOR CLASSIFICATION
        # ------------------------------------------

        items = extracted.get("items") or []

        description = " ".join(items).strip()

        if not description:
            description = text

        # ------------------------------------------
        # ML CATEGORY PREDICTION
        # ------------------------------------------

        print("[STEP 3] Predicting expense category...", flush=True)

        prediction_start = time.perf_counter()

        prediction = pipeline.predict([description])

        prediction_time = time.perf_counter() - prediction_start

        category = str(prediction[0])

        print(
            f"[TIMING] ML prediction time: {prediction_time:.2f}s",
            flush=True
        )

        print(
            f"[INFO] Predicted category: {category}",
            flush=True
        )

        # ------------------------------------------
        # TOTAL PROCESSING TIME
        # ------------------------------------------

        total_processing_time = time.perf_counter() - process_start

        print("\n========================================", flush=True)
        print("[PROCESSING SUMMARY]", flush=True)
        print(f"File reading: {file_read_time:.2f}s", flush=True)
        print(f"OCR: {ocr_total_time:.2f}s", flush=True)
        print(f"Field extraction: {extraction_time:.2f}s", flush=True)
        print(f"ML prediction: {prediction_time:.2f}s", flush=True)

        print(
            f"TOTAL PROCESSING TIME: {total_processing_time:.2f}s",
            flush=True
        )

        print("========================================\n", flush=True)

        # ------------------------------------------
        # RETURN EXTRACTED INFORMATION
        # ------------------------------------------

        return {

            "message": "Invoice processed successfully",

            "fileName": filename,

            "ocrText": text,

            "vendor": extracted.get("vendor"),

            "invoiceNumber": extracted.get("invoiceNumber"),

            "date": extracted.get("date"),

            "total": extracted.get("total"),

            "items": items,

            "category": category,

            "validationErrors": extracted.get(
                "validationErrors", []
            )

        }

    except HTTPException:
        raise

    except Exception as error:

        print(
            "[ERROR] Invoice processing error:",
            str(error),
            flush=True
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to process invoice"
        )

    finally:

        await invoice.close()

        total_request_time = time.perf_counter() - process_start

        print(
            f"[TIMING] Total request duration: {total_request_time:.2f}s",
            flush=True
        )

        print(
            "[INFO] Invoice processing request completed.",
            flush=True
        )
