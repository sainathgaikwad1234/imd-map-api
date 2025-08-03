from flask import Flask, request, send_file
import fitz  # PyMuPDF
from PIL import Image
import io

app = Flask(__name__)

@app.route("/process-forecast", methods=["POST"])
def process_forecast():
    if 'file' not in request.files:
        return {"error": "No file uploaded"}, 400

    file = request.files["file"]
    doc = fitz.open(stream=file.read(), filetype="pdf")

    map_page = None
    for i, page in enumerate(doc):
        text = page.get_text()
        if "warnings" in text.lower():
            map_page = i
            break

    if map_page is None:
        return {"error": "No Warnings page found"}, 400

    pix = doc[map_page].get_pixmap(dpi=150)
    img_data = pix.tobytes("png")
    image = Image.open(io.BytesIO(img_data))

    # Crop values (adjust if needed)
    cropped = image.crop((50, 300, 1050, 1200))
    output = io.BytesIO()
    cropped.save(output, format="JPEG")
    output.seek(0)
    return send_file(output, mimetype="image/jpeg", download_name="map_crop.jpg")

# ✅ This is required to run the server
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=10000)

