from flask import Flask, request, jsonify, make_response
import os
import json
from google import genai
from google.genai import types

# ===============================
# CONFIGURATION
# ===============================
app = Flask(__name__)

# ⚠️ Replace with your actual Gemini API key
client = genai.Client(api_key="AIzaSyAsk7SErG0q8pv1RQ1B8Von-MBQ2vYcP-s")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ===============================
# ROUTES
# ===============================
@app.route("/")
def index():
    return "<h2>✅ Flask-Gemini Server Running</h2><p>Send image to /upload</p>"

@app.route("/upload", methods=["POST"])
def upload():
    if 'image' not in request.files:
        return jsonify({
            "status": "error",
            "message": "No image file received"
        }), 400

    image = request.files['image']
    filename = image.filename or "capture.jpg"
    filepath = os.path.join(UPLOAD_DIR, filename)
    image.save(filepath)
    print(f"📸 Image saved to {filepath}")

    try:
        # Read image bytes
        with open(filepath, "rb") as f:
            image_bytes = f.read()

        # Prepare Gemini input
        image_part = types.Part.from_bytes(
            data=image_bytes,
            mime_type="image/jpeg"
        )

        # Send to Gemini
        prompt = "Summarize this image and identify any objects or text you see."
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=[image_part, prompt]
        )

        gemini_text = response.text.strip()
        print("🤖 Gemini Response:", gemini_text)

        # Proper JSON response
        response = make_response(json.dumps({
            "status": "success",
            "message": "Image processed successfully",
            "gemini_response": gemini_text
        }))
        response.headers["Content-Type"] = "application/json"
        response.headers["Connection"] = "close"

        print("✅ Sending JSON response:", json.dumps({
            "status": "success",
            "message": "Image processed successfully",
            "gemini_response": gemini_text
        }, indent=2))

        return response

    except Exception as e:
        print("❌ Error processing image:", str(e))
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# ===============================
# RUN SERVER
# ===============================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
