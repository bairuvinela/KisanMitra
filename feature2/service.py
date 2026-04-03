import os
import json
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing import image

BASE_DIR = os.path.dirname(__file__)

MODEL_PATH = os.path.join(BASE_DIR, "plant_disease_model.h5")
CLASS_PATH = os.path.join(BASE_DIR, "class_indices.json")

model = load_model(MODEL_PATH)

with open(CLASS_PATH, "r") as f:
    class_indices = json.load(f)

# reverse mapping
index_to_class = {v: k for k, v in class_indices.items()}

IMG_SIZE = 224


def predict_disease(img_path):

    img = image.load_img(img_path, target_size=(IMG_SIZE, IMG_SIZE))
    img_arr = image.img_to_array(img)
    img_arr = img_arr / 255.0
    img_arr = np.expand_dims(img_arr, axis=0)

    preds = model.predict(img_arr)

    idx = np.argmax(preds[0])
    confidence = float(preds[0][idx]) * 100
    label = index_to_class[idx]

    return label, round(confidence, 2)