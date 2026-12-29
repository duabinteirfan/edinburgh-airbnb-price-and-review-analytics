"""Step 7.7: dated snapshots of an Edinburgh travel channel, scored with TextBlob.

  export YOUTUBE_API_KEY=...            (never written to a file in this repository)
  python src/youtube_comments.py CHANNEL_ID

Saves data/youtube/videos_DATE.csv and comments_DATE.csv. Comment authors are not saved.
"""
import datetime
import os
import sys

import pandas as pd
import requests

from common import PROJECT
from score_sentiment import NEGATIVE, POSITIVE, score

API = "https://www.googleapis.com/youtube/v3"


def call(resource, **params):
    reply = requests.get(f"{API}/{resource}", params={**params, "key": os.environ["YOUTUBE_API_KEY"]}, timeout=30)
    if reply.status_code == 403 and resource == "commentThreads":
        return None  # comments are turned off for this video
    if not reply.ok:  # do not print the address: it contains the key
        sys.exit(f"YouTube answered {reply.status_code} for {resource}")
    return reply.json()


def label(value):
    return "Positive" if value >= POSITIVE else "Negative" if value <= NEGATIVE else "Neutral"


def main(channel_id):
    channel = call("channels", part="snippet,statistics,contentDetails", id=channel_id)["items"][0]
    print(channel["snippet"]["title"], channel["statistics"])
    uploads = channel["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = [i["contentDetails"]["videoId"] for i in call("playlistItems", part="contentDetails", playlistId=uploads, maxResults=20)["items"]]
    videos, comments = [], []
    for item in call("videos", part="snippet,statistics", id=",".join(ids))["items"]:
        stats = item["statistics"]
        videos.append({"video_id": item["id"], "link": f"https://www.youtube.com/watch?v={item['id']}", "title": item["snippet"]["title"],
                       "published": item["snippet"]["publishedAt"], **{k: int(stats.get(k, 0)) for k in ["viewCount", "likeCount", "commentCount"]}})
        threads = call("commentThreads", part="snippet", videoId=item["id"], maxResults=100, textFormat="plainText")
        for thread in (threads or {}).get("items", []):
            top = thread["snippet"]["topLevelComment"]["snippet"]
            english, polarity, subjectivity = score(top["textDisplay"])
            if english:
                comments.append({"video_id": item["id"], "date": top["publishedAt"], "comment": top["textDisplay"], "sentiment": polarity,
                                 "subjectivity": subjectivity, "sentiment_label": label(polarity),
                                 "subjectivity_label": "Opinion" if subjectivity >= 0.5 else "Fact"})
    out = PROJECT / "data" / "youtube"
    out.mkdir(parents=True, exist_ok=True)
    today = datetime.date.today().isoformat()
    pd.DataFrame(videos).to_csv(out / f"videos_{today}.csv", index=False)
    pd.DataFrame(comments).to_csv(out / f"comments_{today}.csv", index=False)
    print(len(videos), "videos and", len(comments), "English comments saved for", today)


if __name__ == "__main__":
    if len(sys.argv) != 2 or "YOUTUBE_API_KEY" not in os.environ:
        sys.exit(__doc__)
    main(sys.argv[1])
