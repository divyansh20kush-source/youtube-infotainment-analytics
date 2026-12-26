CREATE DATABASE IF NOT EXISTS youtube_analytics;
ALTER USER 'root'@'localhost' IDENTIFIED BY 'Divyansh@123';
FLUSH PRIVILEGES;
USE youtube_analytics;

-- 1. Channel Leaderboard: Average Views, Engagement Rate & Virality Ratio
SELECT 
    c.channel_name,
    c.subscriber_count,
    COUNT(v.video_id) AS analyzed_videos,
    ROUND(AVG(v.view_count), 0) AS avg_views,
    ROUND(AVG(v.engagement_rate) * 100, 2) AS avg_engagement_pct,
    ROUND(AVG(v.view_to_sub_ratio), 3) AS avg_view_to_sub_ratio
FROM dim_channels c
JOIN fact_videos v ON c.channel_id = v.channel_id
GROUP BY c.channel_id, c.channel_name, c.subscriber_count
ORDER BY avg_views DESC;

-- 2. Best Day of the Week to Publish (Posting Strategy Analysis)
SELECT 
    publish_day_of_week,
    COUNT(video_id) AS total_uploads,
    ROUND(AVG(view_count), 0) AS avg_views,
    ROUND(AVG(engagement_rate) * 100, 2) AS avg_engagement_pct
FROM fact_videos
GROUP BY publish_day_of_week
ORDER BY avg_views DESC;

-- 3. Video Duration Sweet Spot (Short vs. Medium vs. Long-Form)
SELECT 
    CASE 
        WHEN duration_minutes < 5 THEN '1. Short (< 5 mins)'
        WHEN duration_minutes BETWEEN 5 AND 15 THEN '2. Medium (5-15 mins)'
        WHEN duration_minutes BETWEEN 15 AND 25 THEN '3. Long (15-25 mins)'
        ELSE '4. Deep Dive (> 25 mins)'
    END AS video_length_bucket,
    COUNT(video_id) AS video_count,
    ROUND(AVG(view_count), 0) AS avg_views,
    ROUND(AVG(engagement_rate) * 100, 2) AS avg_engagement_pct
FROM fact_videos
GROUP BY video_length_bucket
ORDER BY video_length_bucket;

-- 4. Top 3 Most Viral Videos Per Channel (Window Function: DENSE_RANK)
WITH RankedVideos AS (
    SELECT 
        c.channel_name,
        v.title,
        v.view_count,
        ROUND(v.engagement_rate * 100, 2) AS engagement_pct,
        DENSE_RANK() OVER (PARTITION BY c.channel_name ORDER BY v.view_count DESC) AS rank_in_channel
    FROM fact_videos v
    JOIN dim_channels c ON v.channel_id = c.channel_id
)
SELECT * 
FROM RankedVideos 
WHERE rank_in_channel <= 3;