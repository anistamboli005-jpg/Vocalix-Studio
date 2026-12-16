
import sys
import uuid
import subprocess
from pathlib import Path

from flask import Flask, render_template, request, jsonify, send_file

# --------------------------------------------------
# APP CONFIGURATION
# --------------------------------------------------

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "models" / "mithi-v2-flash"
RUN_FILE = MODEL_DIR / "run.py"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

# --------------------------------------------------
# SUPPORTED LANGUAGES AND VOICES
# --------------------------------------------------

LANGUAGES = {
    "mr": "Marathi",
    "hi": "Hindi",
    "en": "English"
}

VOICES = {
    "satvik": "Male - Satvik",
    "anirban": "Male - Anirban",
    "nakul": "Male - Nakul",
    "vasant": "Male - Vasant",
    "siddhant": "Male - Siddhant",
    "charvi": "Female - Charvi",
    "ahana": "Female - Ahana",
    "vaidehi": "Female - Vaidehi",
    "malini": "Female - Malini",
    "jahnavi": "Female - Jahnavi"
}

# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------------------------
# GENERATE AI VOICE
# --------------------------------------------------

@app.route("/generate", methods=["POST"])
def generate():

    try:
        data = request.get_json(silent=True) or {}

        text = str(data.get("text", "")).strip()
        language = str(data.get("language", "mr")).strip().lower()
        voice = str(data.get("voice", "satvik")).strip().lower()

        # Validate text
        if not text:
            return jsonify({
                "success": False,
                "error": "Please enter text to generate voice."
            }), 400

        if len(text) > 5000:
            return jsonify({
                "success": False,
                "error": "Maximum 5000 characters allowed."
            }), 400

        # Validate language
        if language not in LANGUAGES:
            return jsonify({
                "success": False,
                "error": "Unsupported language selected."
            }), 400

        # Validate voice
        if voice not in VOICES:
            return jsonify({
                "success": False,
                "error": "Invalid voice selected."
            }), 400

        # Check model files
        if not RUN_FILE.exists():
            return jsonify({
                "success": False,
                "error": f"Model run.py not found: {RUN_FILE}"
            }), 500

        # Unique output filename
        filename = f"vocalix_{uuid.uuid4().hex}.wav"
        output_file = OUTPUT_DIR / filename

        # Use the same Python interpreter as Flask
        command = [
            sys.executable,
            str(RUN_FILE),
            "--device", "cpu",
            "--threads", "8",
            "--lang", language,
            "--voice", voice,
            "--text", text,
            "--out", str(output_file)
        ]

        print("\n========== VOCALIX GENERATION ==========")
        print("Python:", sys.executable)
        print("Language:", language)
        print("Voice:", voice)
        print("Output:", output_file)
        print("========================================\n")

        # Run Mithi model
        result = subprocess.run(
            command,
            cwd=str(MODEL_DIR),
            capture_output=True,
            text=True,
            timeout=900,
            encoding="utf-8",
            errors="replace"
        )

        # Check process result
        if result.returncode != 0:

            print("MODEL ERROR:")
            print(result.stderr)

            error_message = (
                result.stderr.strip()
                or result.stdout.strip()
                or "Voice generation failed."
            )

            return jsonify({
                "success": False,
                "error": error_message[-4000:]
            }), 500

        # Check generated audio
        if not output_file.exists() or output_file.stat().st_size == 0:
            return jsonify({
                "success": False,
                "error": "Audio file was not generated."
            }), 500

        print("AUDIO GENERATED SUCCESSFULLY")

        return jsonify({
            "success": True,
            "message": "Voice generated successfully!",
            "audio_url": f"/audio/{filename}",
            "download_url": f"/download/{filename}",
            "filename": filename
        })

    except subprocess.TimeoutExpired:
        return jsonify({
            "success": False,
            "error": "Generation timed out. Please try shorter text."
        }), 500

    except Exception as e:
        print("FLASK ERROR:", str(e))

        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


# --------------------------------------------------
# PLAY AUDIO
# --------------------------------------------------

@app.route("/audio/<filename>")
def play_audio(filename):

    if not filename.startswith("vocalix_") or not filename.endswith(".wav"):
        return jsonify({"error": "Invalid audio filename"}), 400

    audio_file = OUTPUT_DIR / filename

    if not audio_file.exists():
        return jsonify({"error": "Audio file not found"}), 404

    return send_file(
        audio_file,
        mimetype="audio/wav",
        as_attachment=False
    )


# --------------------------------------------------
# DOWNLOAD AUDIO
# --------------------------------------------------

@app.route("/download/<filename>")
def download_audio(filename):

    if not filename.startswith("vocalix_") or not filename.endswith(".wav"):
        return jsonify({"error": "Invalid audio filename"}), 400

    audio_file = OUTPUT_DIR / filename

    if not audio_file.exists():
        return jsonify({"error": "Audio file not found"}), 404

    return send_file(
        audio_file,
        mimetype="audio/wav",
        as_attachment=True,
        download_name=filename
    )


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.route("/health")
def health():

    return jsonify({
        "status": "online",
        "project": "Vocalix-Studio",
        "python": sys.executable,
        "model": "Mithi v2 Flash",
        "languages": list(LANGUAGES.keys()),
        "voices": list(VOICES.keys())
    })


# --------------------------------------------------
# START SERVER
# --------------------------------------------------

if __name__ == "__main__":

    print("\n====================================")
    print("       VOCALIX STUDIO")
    print("====================================")
    print("Python:", sys.executable)
    print("Model:", MODEL_DIR)
    print("Server: http://127.0.0.1:5000")
    print("====================================\n")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        threaded=True
    )
