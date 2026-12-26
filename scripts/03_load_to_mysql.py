import os
from urllib.parse import quote_plus
from dotenv import load_dotenv
import pandas as pd
from sqlalchemy import create_engine, text

load_dotenv()

user = os.getenv("MYSQL_USER", "root")
password = quote_plus(
    os.getenv("MYSQL_PASSWORD", "")
)  # safely encodes special characters like @ or #
host = os.getenv("MYSQL_HOST", "localhost")
port = os.getenv("MYSQL_PORT", "3306")
db = os.getenv("MYSQL_DB", "youtube_analytics")

engine = create_engine(f"mysql+pymysql://{user}:{password}@{host}:{port}/{db}")

print("--- Loading Cleaned CSVs into MySQL ---")
df_channels = pd.read_csv("data/clean/cleaned_channels.csv")
df_videos = pd.read_csv("data/clean/cleaned_videos.csv")

# Load tables into MySQL
df_channels.to_sql("dim_channels", con=engine, if_exists="replace", index=False)
df_videos.to_sql("fact_videos", con=engine, if_exists="replace", index=False)

# Add Primary & Foreign Key constraints for proper Star Schema modeling
with engine.begin() as conn:
  conn.execute(
      text("ALTER TABLE dim_channels MODIFY channel_id VARCHAR(50) NOT NULL;")
  )
  conn.execute(text("ALTER TABLE dim_channels ADD PRIMARY KEY (channel_id);"))
  conn.execute(
      text("ALTER TABLE fact_videos MODIFY video_id VARCHAR(50) NOT NULL;")
  )
  conn.execute(
      text("ALTER TABLE fact_videos MODIFY channel_id VARCHAR(50) NOT NULL;")
  )
  conn.execute(text("ALTER TABLE fact_videos ADD PRIMARY KEY (video_id);"))
  conn.execute(
      text(
          "ALTER TABLE fact_videos ADD CONSTRAINT fk_channel FOREIGN KEY"
          " (channel_id) REFERENCES dim_channels(channel_id);"
      )
  )

print(
    f"SUCCESS! Loaded {len(df_channels)} rows into 'dim_channels' and"
    f" {len(df_videos)} rows into 'fact_videos'."
)