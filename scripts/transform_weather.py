import pandas as pd 
import json
import glob #Used for file pattern matching 
import os

def transform_weather_data():
    #checking if staged folder present, if not, create one
    os.makedirs("../data/staged", exist_ok = True)
    #take latest file out of all json files in raw
    latest_file = sorted(glob.glob("../data/raw/weather_*.json"))[-1]
    #loading
    with open(latest_file,"r") as f:
        data = json.load(f)
    #converting json data to dataframe
    hourly = data["hourly"]
    df= pd.DataFrame({
        "time": hourly["time"],
        "temperature_C": hourly["temperature_2m"],
        "humidity_percent": hourly["relative_humidity_2m"],
        "wind_speed_kmph": hourly["wind_speed_10m"]

    })
    #additional columns
    df["city"] = "Hyderabad"
    df["extracted_at"] = pd.Timestamp.now()
    #Location to save file
    output_path = "../data/staged/weather_cleaned.csv"
    #csv conversion of dataframe
    df.to_csv(output_path, index = False)
    print(f"Transformed {len(df)} weather records saved to : {output_path}")
    return df
if __name__ == "__main__":
    transform_weather_data()

