import os
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from app.routes.scan_routes import scan_bp

def create_app():
    app = Flask(__name__)
    
    # Config
    app.config['UPLOAD_FOLDER'] = '/tmp/uploads'
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB
    
    # CORS for HF Spaces
    CORS(app, resources={r"/*": {"origins": "*"}})
    
    # Health check
    @app.route("/", methods=["GET"])
    def health():
        return jsonify({
            "status": "ok",
            "service": "CCCD Scan Microservice",
            "version": "1.0",
            "endpoints": ["/scan/cccd (POST)"]
        })
    
    # Serve crops temporarily (optional, since base64 primary)
    @app.route('/crops/<path:filename>')
    def serve_crop(filename):
        return send_from_directory('/tmp/uploads/crops', filename)
    
    # Register scan blueprint
    app.register_blueprint(scan_bp)
    
    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 7860)), debug=False)

