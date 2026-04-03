import pandas as pd

def get_market_data(crop, months):

    df = pd.read_csv("feature4/market_data.csv")

    df = df[(df["crop"] == crop) & (df["period"] == months)]

    return {
        "labels": df["month"].tolist(),
        "price": df["price"].tolist(),
        "quantity": df["quantity"].tolist()
    }