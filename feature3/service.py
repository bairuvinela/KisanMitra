import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import MinMaxScaler, StandardScaler


# ---------------- Load & train once ----------------

def load_and_train():

    df = pd.read_csv("feature3/Crop_recommendation.csv")

    crop_dict_encode = {
        'rice':1, 'maize':2, 'jute':3, 'cotton':4, 'coconut':5,
        'papaya':6, 'orange':7, 'apple':8, 'muskmelon':9, 'watermelon':10,
        'grapes':11, 'mango':12, 'banana':13, 'pomegranate':14, 'lentil':15,
        'blackgram':16, 'mungbean':17, 'mothbeans':18, 'pigeonpeas':19,
        'kidneybeans':20, 'chickpea':21, 'coffee':22
    }

    df["crop_num"] = df["label"].map(crop_dict_encode)

    X = df.drop(["label", "crop_num"], axis=1)
    y = df["crop_num"]

    x_train, _, y_train, _ = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    ms = MinMaxScaler()
    x_train = ms.fit_transform(x_train)

    sc = StandardScaler()
    x_train = sc.fit_transform(x_train)

    model = RandomForestClassifier(random_state=42)
    model.fit(x_train, y_train)

    crop_dict_decode = {
        1: "Rice", 2: "Maize", 3: "Jute", 4: "Cotton", 5: "Coconut",
        6: "Papaya", 7: "Orange", 8: "Apple", 9: "Muskmelon",
        10: "Watermelon", 11: "Grapes", 12: "Mango", 13: "Banana",
        14: "Pomegranate", 15: "Lentil", 16: "Blackgram",
        17: "Mungbean", 18: "Mothbeans", 19: "Pigeonpeas",
        20: "Kidneybeans", 21: "Chickpea", 22: "Coffee"
    }

    return model, ms, sc, crop_dict_decode


model, ms, sc, crop_dict_decode = load_and_train()


# ---------------- Public function ----------------

def run_feature3(n, p, k, temp, hum, ph, rain):

    input_data = np.array([[n, p, k, temp, hum, ph, rain]])

    t1 = ms.transform(input_data)
    t2 = sc.transform(t1)

    pred = model.predict(t2)[0]
    prob = model.predict_proba(t2)

    confidence = float(np.max(prob) * 100)

    return {
        "crop": crop_dict_decode[pred],
        "confidence": round(confidence, 2)
    }