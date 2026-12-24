import os

# The included .h5 model was saved with Keras 2, so load it with the legacy Keras package.
os.environ["TF_USE_LEGACY_KERAS"] = "1"

from flask import Flask, request, jsonify
from flask_cors import CORS
import tensorflow as tf
import numpy as np
from PIL import Image
import io

app = Flask(__name__)
CORS(app)   # <<< DÒNG QUAN TRỌNG


# Load model
model = tf.keras.models.load_model("bird_vn_10_loai.h5")

CLASSES = [
    "bo_nong",
    "boi_ca",
    "chao_mao",
    "chim_en",
    "chim_go_kien",
    "chim_sao",
    "chim_se",
    "dieu_hau",
    "mong_bien",
    "qua"
]

@app.route("/predict", methods=["POST"])
def predict():
    if "image" not in request.files:
        return jsonify({"error": "No image uploaded"}), 400

    file = request.files["image"]
    img = Image.open(io.BytesIO(file.read())).resize((224,224))
    img = np.array(img) / 255.0
    img = np.expand_dims(img, axis=0)

    preds = model.predict(img)[0]
    idx = int(np.argmax(preds))

    return jsonify({
        "species": CLASSES[idx],
        "confidence": round(float(preds[idx]) * 100, 2)
    })

if __name__ == "__main__":
    app.run(debug=True)
