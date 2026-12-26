import os
import isodate
import pandas as pd


def clean_youtube_data():
  print("--- Starting Data Cleaning & Feature Engineering ---")

  # 1. Load Raw Data
  df_channels = pd.read_csv("data/raw/raw_channels.csv")
  df_videos = pd.read_csv("data/raw/raw_videos.csv")

  print(
      f"Loaded {len(df_channels)} channels and {len(df_videos)} raw videos."
  )

  # 2. Clean Channels Data
  df_channels["channel_created_at"] = pd.to_datetime(
    df_channels["channel_created_at"], format="ISO8601"
)
  df_channels["subscriber_count"] = df_channels["subscriber_count"].astype(int)
  df_channels["total_channel_views"] = df_channels[
      "total_channel_views"
  ].astype(int)
  df_channels["total_video_count"] = df_channels["total_video_count"].astype(int)

  # 3. Clean Videos Data
  # Convert published_at to datetime
  df_videos["published_at"] = pd.to_datetime(df_videos["published_at"],format="ISO8601")
  df_videos["publish_date"] = df_videos["published_at"].dt.date
  df_videos["publish_day_of_week"] = df_videos[
      "published_at"
  ].dt.day_name()  # e.g., Monday, Tuesday
  df_videos["publish_hour"] = df_videos["published_at"].dt.hour

  # Convert ISO 8601 duration (e.g., PT15M30S) to total seconds
  def parse_duration(duration_str):
    try:
      return int(isodate.parse_duration(duration_str).total_seconds())
    except Exception:
      return 0

  df_videos["duration_seconds"] = df_videos["duration_iso"].apply(parse_duration)
  df_videos["duration_minutes"] = round(df_videos["duration_seconds"] / 60, 2)

  # Fill missing counts with 0 just in case
  df_videos["view_count"] = df_videos["view_count"].fillna(0).astype(int)
  df_videos["like_count"] = df_videos["like_count"].fillna(0).astype(int)
  df_videos["comment_count"] = df_videos["comment_count"].fillna(0).astype(int)

  # 4. Feature Engineering (Crucial for Data Analysts!)
  # Engagement Rate = (Likes + Comments) / Views
  df_videos["engagement_rate"] = df_videos.apply(
      lambda row: (
          (row["like_count"] + row["comment_count"]) / row["view_count"]
          if row["view_count"] > 0
          else 0
      ),
      axis=1,
  )

  # Merge channel subscriber count into videos table to compute View-to-Sub Ratio
  df_videos = df_videos.merge(
      df_channels[["channel_id", "subscriber_count", "channel_name"]],
      on="channel_id",
      how="left",
      suffixes=("", "_channel"),
  )

  # View-to-Subscriber Ratio (Performance benchmark: how viral is this video compared to channel size?)
  df_videos["view_to_sub_ratio"] = df_videos.apply(
      lambda row: (
          row["view_count"] / row["subscriber_count"]
          if row["subscriber_count"] > 0
          else 0
      ),
      axis=1,
  )

  # Drop unnecessary raw columns to keep the final tables clean
  df_videos.drop(columns=["duration_iso"], inplace=True)

  # 5. Save Cleaned Data into a new 'data/clean' folder
  os.makedirs("data/clean", exist_ok=True)
  df_channels.to_csv("data/clean/cleaned_channels.csv", index=False)
  df_videos.to_csv("data/clean/cleaned_videos.csv", index=False)

  print(
      "--- Data Cleaning Complete! Saved to data/clean/cleaned_videos.csv ---"
  )
  print(df_videos[["title", "view_count", "engagement_rate"]].head(3))


if __name__ == "__main__":
  clean_youtube_data()