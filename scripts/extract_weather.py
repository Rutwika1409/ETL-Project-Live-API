import json
from pathlib import Path
from datetime import datetime
import requests

# ============================================
# Directory Setup for Data Storage
# ============================================

# RAW DATA DIRECTORY:
# --------------------
# We store the downloaded (unprocessed) data files in a folder named "raw"
# located inside the main "data" directory of the project.
#
# Path(__file__).resolve():
#     This gives the full absolute path of the current Python file.
#     It ensures the path works correctly even if the script
#     is run from another location.

# .parents[1]:
#     "parents" is a list of the folders above this file.
#     parents[0] = the folder containing this script
#     parents[1] = the folder above that (usually the project folder)
#     We go one level up so we can place our "data" folder
#     at the project level.

# / "data" / "raw":
#     Inside the project folder, we want:
#         data/
#             raw/
#     The "raw" folder will store the original data we download,
#     before any cleaning or transformation.

# DATA_DIR.mkdir(parents=True, exist_ok=True):
#     Creates the "data/raw" folder if it does not exist.
#     parents=True → also create any missing parent folders.
#     exist_ok=True → do not show an error if the folder already exists.

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)

def extract_weather_data(lat=17.3850,lon=78.4867,days=1):
    """Extract weather data from Open-Meteo API and save it as a JSON file.
    Args:
        lat (float): Latitude of the location.
        lon (float): Longitude of the location.
        days (int): Number of days to fetch the weather forecast for.
    """
    url="https://api.open-meteo.com/v1/forecast"
    params={
        "latitude":lat,
        "longitude":lon,
        "hourly":"temperature_2m,relative_humidity_2m,wind_speed_10m",
        "forecast_days":days,
        "timezone":"auto"
    }
    resp=requests.get(url,params=params)
    resp.raise_for_status()#it will give error if request is not successful
    data=resp.json()
    #create a filename with current date and time
    filename=DATA_DIR/f"weather_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    filename.write_text(json.dumps(data,indent=2))#write the data to json file with indentation of 4 spaces
    print(f"Extracted weather data saved to :{filename}")
    return data 
if __name__=="__main__":
    extract_weather_data()
