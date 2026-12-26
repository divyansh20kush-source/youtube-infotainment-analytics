import os
import time
from dotenv import load_dotenv
from googleapiclient.discovery import build
import pandas as pd

# Load API key from .env
load_dotenv()
API_KEY = os.getenv("YOUTUBE_API_KEY")

if not API_KEY:
  raise ValueError("YOUTUBE_API_KEY not found. Check your .env file!")

youtube = build("youtube", "v3", developerKey=API_KEY)

# 10 Indian Knowledge / Fact / Explainer Channels (feel free to edit)
CHANNEL_HANDLES = [
    "@dhruvrathee",
    "@NitishRajput",
    "@sochbymohak",
    "@GetsetflySCIENCE",
    "@ThinkSchool",
    "@AbhiandNiyu",
    "@FactTechz",
    "@GauravThakur",
    "@ZemTV.Official",
    "@OpenLetterYT",
]


def get_channel_details(handles):
  channels_data = []
  for handle in handles:
    try:
      req = youtube.channels().list(
          part="snippet,statistics,contentDetails", forHandle=handle
      )
      res = req.execute()

      if "items" not in res or len(res["items"]) == 0:
        print(f"[WARNING] Handle not found: {handle}")
        continue

      item = res["items"][0]
      channels_data.append({
          "channel_id": item["id"],
          "handle": handle,
          "channel_name": item["snippet"]["title"],
          "channel_created_at": item["snippet"]["publishedAt"],
          "country": item["snippet"].get("country", "Unknown"),
          "subscriber_count": int(item["statistics"].get("subscriberCount", 0)),
          "total_channel_views": int(item["statistics"].get("viewCount", 0)),
          "total_video_count": int(item["statistics"].get("videoCount", 0)),
          "uploads_playlist_id": item["contentDetails"]["relatedPlaylists"][
              "uploads"
          ],
      })
      print(f"[OK] Fetched channel: {item['snippet']['title']}")
    except Exception as e:
      print(f"[ERROR] {handle}: {e}")
  return pd.DataFrame(channels_data)


def get_video_ids_from_playlist(playlist_id, max_videos=100):
  video_ids = []
  next_page_token = None

  while len(video_ids) < max_videos:
    req = youtube.playlistItems().list(
        part="contentDetails",
        playlistId=playlist_id,
        maxResults=50,
        pageToken=next_page_token,
    )
    res = req.execute()

    for item in res.get("items", []):
      video_ids.append(item["contentDetails"]["videoId"])

    next_page_token = res.get("nextPageToken")
    if not next_page_token:
      break

  return video_ids[:max_videos]


def get_videos_details(video_ids, channel_id):
  videos_data = []
  # YouTube API allows max 50 video IDs per call
  for i in range(0, len(video_ids), 50):
    batch_ids = video_ids[i : i + 50]
    req = youtube.videos().list(
        part="snippet,statistics,contentDetails", id=",".join(batch_ids)
    )
    res = req.execute()

    for item in res.get("items", []):
      snippet = item["snippet"]
      stats = item.get("statistics", {})
      content = item.get("contentDetails", {})

      videos_data.append({
          "video_id": item["id"],
          "channel_id": channel_id,
          "title": snippet.get("title", ""),
          "published_at": snippet.get("publishedAt", ""),
          "category_id": snippet.get("categoryId", ""),
          "tags_count": len(snippet.get("tags", [])),
          "tags": "|".join(snippet.get("tags", [])),
          "duration_iso": content.get("duration", ""),
          "definition": content.get("definition", ""),
          "caption": content.get("caption", "false"),
          "view_count": int(stats.get("viewCount", 0)),
          "like_count": int(stats.get("likeCount", 0)),
          "comment_count": int(stats.get("commentCount", 0)),
      })
  return videos_data


if __name__ == "__main__":
  os.makedirs("data/raw", exist_ok=True)

  print("--- Step 1: Fetching Channel Metadata ---")
  df_channels = get_channel_details(CHANNEL_HANDLES)
  df_channels.to_csv("data/raw/raw_channels.csv", index=False)

  print("\n--- Step 2: Fetching Last 100 Videos Per Channel ---")
  all_videos = []
  for _, row in df_channels.iterrows():
    print(f"Fetching videos for {row['channel_name']}...")
    try:
      v_ids = get_video_ids_from_playlist(
          row["uploads_playlist_id"], max_videos=100
      )
      v_details = get_videos_details(v_ids, row["channel_id"])
      all_videos.extend(v_details)
    except Exception as e:
      print(
          f"[ERROR] Could not fetch videos for {row['channel_name']}:"
          f" {e}"
      )
    time.sleep(0.5)

  df_videos = pd.DataFrame(all_videos)
  df_videos.to_csv("data/raw/raw_videos.csv", index=False)

  print(
      f"\nDONE! Extracted {len(df_channels)} channels and"
      f" {len(df_videos)} videos."
  )