from flask import Flask, request, jsonify, send_from_directory, render_template
import os
from datetime import datetime

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

last_update = None

def cleanup_old_photos(max_photos=25):
    files = sorted(
        [f for f in os.listdir(UPLOAD_FOLDER) if f.startswith("photo_") and f.endswith(".jpg")],
        reverse=True
    )
    for old_file in files[max_photos:]:
        try:
            os.remove(os.path.join(UPLOAD_FOLDER, old_file))
            print(f"Deleted old photo: {old_file}")
        except Exception as e:
            print(f"Error deleting file {old_file}: {e}")

@app.route('/upload', methods=['POST'])
def upload():
    global last_update
    try:
        if request.headers.get('Content-Type') != 'image/jpeg':
            return "Invalid content type", 400

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"photo_{timestamp}.jpg"
        filepath = os.path.join(UPLOAD_FOLDER, filename)

        data = request.data
        with open(filepath, 'wb') as f:
            f.write(data)

        latest_path = os.path.join(UPLOAD_FOLDER, "photo_latest.jpg")
        with open(latest_path, 'wb') as f:
            f.write(data)

        print(f"Saved {filename} and updated photo_latest.jpg ({len(data)} bytes)")

        last_update = timestamp
        cleanup_old_photos()

        return jsonify({"status": "success", "filename": filename}), 200

    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

# Serve the webpage from templates folder using render_template
@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)
