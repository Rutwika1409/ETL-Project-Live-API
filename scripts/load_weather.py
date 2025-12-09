import os
import time
import pandas as pd
from supabase import create_client
from dotenv import load_dotenv


# Initialize Supabase
load_dotenv()
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
def load_to_supabase():
    #loading staged file (cleaned csv)
    csv_path = "../data/staged/weather_cleaned.csv"
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Missing file :{csv_path}")
    df = pd.read_csv(csv_path)
    #Convert timestamp --> strings
    df["time"] = pd.to_datetime(df["time"]).dt.strftime("%Y-%m-%dT%H:%M:%S")
    df["extracted_at"] = pd.to_datetime(df["extracted_at"]).dt.strftime("%Y-%m-%dT%H:%M:%S")

    batch_size = 20
    for i in range(0, len(df), batch_size):
        batch = df.iloc[i:i+batch_size].where(pd.notnull(df), None).to_dict("records")
        #Supabase doesnt take Nan hence converted to None
        #stored procedure
        values = [
        f"('{r['time']}', "
        f"{r.get('temperature_C', 'NULL')}, "
        f"{r.get('humidity_percent', 'NULL')}, "
        f"{r.get('wind_speed_kmph', 'NULL')}, "
        f"'{r.get('city', 'Hyderabad')}', "
        f"'{r['extracted_at']}')"
        for r in batch
        ]
        #remote procedure call: rpc (for executing crud using python) = to run sql code inide databse through python
        insert_sql = f"""Insert into weather_data (time, temperature_C, humidity_percent, wind_speed_kmph, city, extracted_at) VALUES {",".join(values)}"""
        supabase.rpc("execute_sql", {"query": insert_sql}).execute()
        print(f"Inserted rows {i+1} to {min(i+batch_size, len(df))}")
        #time gap before each batch insertion
        time.sleep(0.5)
    print("Finished loading weather data")

if __name__ == "__main__":
    load_to_supabase()


#If error in loading data to supabase, execute this procedure in sql editor: create or replace function execute_sql(query text)
# returns void
# language plpgsql
# as $$
# begin
#     execute query;
# end;
# $$;
