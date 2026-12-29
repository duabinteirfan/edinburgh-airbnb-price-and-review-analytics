# Part code: 12
"""Step 7.7: dated snapshots of an Edinburgh travel channel, scored with TextBlob.

  export YOUTUBE_API_KEY=...            (never written to a file in this repository)
  python src/youtube_comments.py CHANNEL_ID

Saves data/youtube/videos_DATE.csv and comments_DATE.csv. Comment authors are not saved.
"""
import datetime
import os
import re
import sys
import time

import pandas as pd
import requests

from common import PROJECT, SEED
from score_sentiment import NEGATIVE, POSITIVE, score

API = "https://www.googleapis.com/youtube/v3"


def call(resource, **params):
    # The key goes in a header, not in the address, so an error message can never show it.
    headers = {"X-goog-api-key": os.environ["YOUTUBE_API_KEY"].strip()}
    for attempt in range(4):
        try:
            reply = requests.get(f"{API}/{resource}", params=params, headers=headers, timeout=30)
            break
        except requests.exceptions.RequestException:
            if attempt == 3:
                sys.exit(f"No connection to YouTube for {resource}")
            time.sleep(2)
    if reply.status_code == 403 and resource == "commentThreads":
        if "commentsDisabled" in reply.text:
            return None  # comments are turned off for this video
    if not reply.ok:
        sys.exit(f"YouTube answered {reply.status_code} for {resource}: {reply.json()['error']['message'][:150]}")
    return reply.json()


def label(value):
    return "Positive" if value >= POSITIVE else "Negative" if value <= NEGATIVE else "Neutral"


def main(channel_id):
    channel = call("channels", part="snippet,statistics", id=channel_id)["items"][0]
    print(channel["snippet"]["title"], channel["statistics"])
    # The 20 most viewed videos: they have the most comments, and the list changes little between snapshots.
    found = call("search", part="id", channelId=channel_id, type="video", order="viewCount", maxResults=20)["items"]
    ids = [i["id"]["videoId"] for i in found]
    videos, comments = [], []
    for item in call("videos", part="snippet,statistics", id=",".join(ids))["items"]:
        stats = item["statistics"]
        videos.append({"video_id": item["id"], "channel": channel["snippet"]["title"], "link": f"https://www.youtube.com/watch?v={item['id']}", "title": item["snippet"]["title"],
                       "published": item["snippet"]["publishedAt"], **{k: int(stats.get(k, 0)) for k in ["viewCount", "likeCount", "commentCount"]}})
        threads = call("commentThreads", part="snippet", videoId=item["id"], maxResults=100, textFormat="plainText")
        for thread in (threads or {}).get("items", []):
            top = thread["snippet"]["topLevelComment"]["snippet"]
            text = re.sub(r"@[\w.-]+", "@someone", top["textDisplay"])  # hide user names
            english, polarity, subjectivity = score(text)
            if english:
                comments.append({"video_id": item["id"], "date": top["publishedAt"], "comment": text, "sentiment": polarity,
                                 "subjectivity": subjectivity, "sentiment_label": label(polarity),
                                 "subjectivity_label": "Opinion" if subjectivity >= 0.5 else "Fact"})
    out = PROJECT / "data" / "youtube"
    out.mkdir(parents=True, exist_ok=True)
    today = datetime.date.today().isoformat()
    pd.DataFrame(videos).to_csv(out / f"videos_{today}.csv", index=False)
    pd.DataFrame(comments).to_csv(out / f"comments_{today}.csv", index=False)
    # Step 7.8: 20 comments for you to label by hand, before you look at the TextBlob labels.
    to_label = out / "label_20_comments.csv"
    if not to_label.exists() and len(comments) >= 20:
        pd.DataFrame(comments)[["video_id", "date", "comment"]].sample(20, random_state=SEED).assign(my_label="").to_csv(to_label, index=False)
    print(len(videos), "videos and", len(comments), "English comments saved for", today)


if __name__ == "__main__":
    if len(sys.argv) != 2 or "YOUTUBE_API_KEY" not in os.environ:
        sys.exit(__doc__)
    main(sys.argv[1])
