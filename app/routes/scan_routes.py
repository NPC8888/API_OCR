import os
import uuid
import json
import base64
from concurrent.futures import ThreadPoolExecutor
from flask import Blueprint, request, jsonify
from app.services.yolo_service import detect_fields, detect_cccd
from app.services.vietocr_service import vietocr_read, image_to_base64
from app.services.text_utils import fix_date, normalize_text, read_qr, convert_date_mysql

scan_bp = Blueprint("scan", __name__, url_prefix="/scan")

UPLOAD_FOLDER = "/tmp/uploads/images"
CROP_FOLDER = "/tmp/uploads/crops"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(CROP_FOLDER, exist_ok=True)

TEXT_FIELDS = [
    'id', 'name', 'dob', 'gender', 'nationality', 
    'origin_place', 'current_place', 'issue_date', 
    'expire_date', 'features'
]

def process_field_parallel(det):
    field_name = det.get("field")
    crop_path = det.get("crop_path")
    print(f"--- Processing Field: {field_name} at {crop_path} ---")
    
    if not crop_path or not os.path.exists(crop_path):
        return None

    # OCR based on field type
    if field_name == "qr":
        ocr_text = read_qr(crop_path)
    elif field_name in TEXT_FIELDS:
        ocr_text = vietocr_read(crop_path)
    else:
        # Non-text fields (fingerprints etc.)
        return {
            "field_name": field_name,
            "text": "",
            "crop_path": crop_path,
            "base64": image_to_base64(crop_path),
            "confidence": 1.0
        }

    # Post-process
    if field_name in ["dob", "issue_date", "expire_date"]:
        ocr_text = fix_date(ocr_text)
    
    ocr_text = normalize_text(ocr_text)
    
    return {
        "field_name": field_name,
        "text": ocr_text,
        "crop_path": crop_path,
        "base64": image_to_base64(crop_path),
        "confidence": 1.0
    }

@scan_bp.route("/cccd", methods=["POST"])
def scan_cccd():
    # Receive files
    front_image = request.files.get("front_image") or request.files.get("image")
    back_image = request.files.get("back_image")
    storage_id = request.form.get("storage_id", "microservice")

    if not front_image or not back_image:
        return jsonify({"error": "Missing front_image and back_image"}), 400

    # Save original images
    f_uid = str(uuid.uuid4())
    b_uid = str(uuid.uuid4())
    front_path = os.path.join(UPLOAD_FOLDER, f"{f_uid}.jpg")
    back_path = os.path.join(UPLOAD_FOLDER, f"{b_uid}.jpg")
    front_image.save(front_path)
    back_image.save(back_path)

    # YOLO detect CCCD regions
    front_cccd_path = detect_cccd(front_path)
    back_cccd_path = detect_cccd(back_path)

    if not front_cccd_path or not back_cccd_path:
        return jsonify({"error": "No CCCD detected in images"}), 400

    # Detect fields
    detections = []
    f_dets = detect_fields(front_cccd_path)
    b_dets = detect_fields(back_cccd_path)
    detections.extend(f_dets)
    detections.extend(b_dets)

    # Parallel OCR processing
    field_results = {}
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(process_field_parallel, detections))

    # Aggregate
    crop_list = []
    for res in results:
        if res is None:
            continue
        
        fname = res["field_name"]
        crop_list.append({
            "field": fname,
            "base64": res["base64"],
            "text": res["text"]
        })
        
        if fname not in field_results:
            field_results[fname] = {"text_list": [], "confidence": res["confidence"]}
        
        field_results[fname]["text_list"].append(res["text"])
        field_results[fname]["confidence"] = res["confidence"]

    # Join texts
    for fname in field_results:
        field_results[fname]["text"] = " ".join(field_results[fname]["text_list"]).strip()

    return jsonify({
        "success": True,
        "storage_id": storage_id,
        "fields": field_results,
        "crops": crop_list[:20]  # Limit crops size
    })

