import os

# The included .h5 model was saved with Keras 2, so load it with the legacy Keras package.
os.environ["TF_USE_LEGACY_KERAS"] = "1"

import tensorflow as tf
import numpy as np
from PIL import Image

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

def predict(img_path):
    img = Image.open(img_path).convert("RGB").resize((224,224))
    img = np.array(img)/255.0
    img = np.expand_dims(img, axis=0)

    preds = model.predict(img)[0]
    idx = np.argmax(preds)

    print("🐦 Loài:", CLASSES[idx])
    print("🎯 Độ tin cậy:", round(preds[idx]*100, 2), "%")

predict("test.jpg")