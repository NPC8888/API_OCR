# CCCD Scan Microservice for Hugging Face Spaces

## Overview
Standalone Flask API extract từ CCCD OCR project. 
- YOLO detect CCCD + fields
- VietOCR extract text (tiếng Việt tốt)
- No DB, pure JSON + base64 crops output
- Deploy 1-click HF Spaces

## Local Test
```bash
cd scan_microservice
pip install -r requirements.txt
python app.py
```

Test curl:
```bash
curl -X POST http://localhost:7860/scan/cccd \\
  -F "front_image=@front.jpg" \\
  -F "back_image=@back.jpg" \\
  -F "storage_id=test"
```

## Deploy Hugging Face Spaces
1. Create **new Space** → **Flask SDK** (free CPU hoặc GPU T4 nếu cần fast)
2. Git clone repo này vào Space
3. Commit & push
4. Settings → Secrets: No need (no API key)
5. App live tại `https://hf.space/yourusername/cccd-scan-microservice`

## API Spec
**POST /scan/cccd**
- **Input**: 
  - `front_image` (file JPG/PNG)
  - `back_image` (file)
  - `storage_id` (str, optional)
- **Output**:
```json
{
  "success": true,
  "storage_id": "test",
  "fields": {"id": {"text": "123...", "confidence":1.0}, ...},
  "crops": [{"field": "id", "base64": "iVBOR...", "text": "..."}, ...]
}
```

## Hardware
- **Free CPU**: OK cho test (YOLO + VietOCR ~5-10s/image)
- **GPU T4** ($0.6/hr): <2s/image, recommend production

Enjoy! 🚀

