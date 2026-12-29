# Part code: 12
"""Steps 7.2 to 7.5 and 7.8 as a web dashboard: writes site/index.html (one file, no server needed).

The page holds totals and listings without ids. Simulated money is labelled on every chart.
"""
import json
import re
from collections import Counter

import pandas as pd

from common import PROCESSED, PROJECT, RAW, TABLES

DATA = PROJECT / "powerbi" / "data"
STOP = set("""the and for you this that was are with have your but not from they just what all one very can has had were will our out
there about when been would like really than then them their its it's i'm it get got more some how who also too much don't i've here did
video videos which into going could only other over even as so we my me be to of in on is at a an i it if or by do up he she his her us am where why such these now never see want say make""".split())


def money():
    m = pd.read_csv(DATA / "monthly_stays.csv", parse_dates=["month"])
    return m.assign(year=m.month.dt.year).groupby(["year", "neighbourhood", "room_type"])[["reviews", "sim_nights", "sim_revenue", "sim_expenses"]].sum().round(0).astype(int).reset_index()


def youtube():
    folder = PROJECT / "data" / "youtube"
    files = sorted(folder.glob("videos_*.csv"))
    if not files:
        return None
    day = files[-1].stem.split("_")[1]
    videos, comments = pd.read_csv(files[-1]), pd.read_csv(folder / f"comments_{day}.csv", parse_dates=["date"])
    words = Counter(w for c in comments.comment for w in set(re.findall(r"[a-z']{3,}", c.lower().replace("’", "'"))) if w not in STOP)
    by_month = comments.groupby(comments.date.dt.strftime("%Y-%m")).sentiment.agg(["mean", "size"])
    per_video = comments.groupby("video_id").sentiment.agg(["mean", "size"])
    v = videos.join(per_video, on="video_id")
    return {
        "day": day, "snapshots": [f.stem.split("_")[1] for f in files], "channel": videos.channel.iloc[0] if "channel" in videos else "",
        "videos": [[r.title, r.link, int(r.viewCount), int(r.likeCount), int(r.commentCount), None if pd.isna(r["mean"]) else round(r["mean"], 3)] for _, r in v.iterrows()],
        "labels": comments.sentiment_label.value_counts().to_dict(), "kinds": comments.subjectivity_label.value_counts().to_dict(),
        "months": [[i, round(r["mean"], 3), int(r["size"])] for i, r in by_month.iterrows()], "words": words.most_common(40), "comments": len(comments),
    }


def main():
    listings = pd.read_csv(PROCESSED / "listings.csv").merge(pd.read_csv(PROCESSED / "listing_sentiment.csv"), left_on="id", right_on="listing_id", how="left")
    stays = money()
    areas, rooms = sorted(listings.neighbourhood.unique()), ["Entire home/apt", "Private room", "Hotel room", "Shared room"]
    area_id, room_id = {a: i for i, a in enumerate(areas)}, {r: i for i, r in enumerate(rooms)}
    number = lambda v, d: None if pd.isna(v) else round(float(v), d)
    shapes = []
    for f in json.load(open(RAW / "neighbourhoods.geojson"))["features"]:
        g = f["geometry"]
        polygons = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        rings = [[[round(x, 4), round(y, 4)] for x, y, *_ in p[0]] for p in polygons]
        rings = [[pt for i, pt in enumerate(r) if i == 0 or pt != r[i - 1]] for r in rings]
        shapes.append([area_id.get(f["properties"]["neighbourhood"], -1), f["properties"]["neighbourhood"], rings])
    read = lambda name: json.loads(pd.read_csv(TABLES / f"{name}.csv").to_json(orient="records"))
    payload = {
        "areas": areas, "rooms": rooms, "shapes": shapes,
        "listings": [[area_id[r.neighbourhood], room_id[r.room_type], number(r.price, 2), number(r.review_scores_rating, 2), number(r.mean_sentiment, 4),
                      0 if pd.isna(r.english_reviews) else int(r.english_reviews)] for r in listings.itertuples()],
        "stays": [[r.year, area_id[r.neighbourhood], room_id[r.room_type], r.reviews, r.sim_nights, r.sim_revenue, r.sim_expenses] for r in stays.itertuples()],
        "models": {"room": read("price_errors_by_room_type"), "area": read("price_errors_by_neighbourhood"), "price": read("price_model_scores"), "rating": read("rating_model_scores")},
        "youtube": youtube(),
    }
    page = (PROJECT / "src" / "dashboard_template.html").read_text()
    text = json.dumps(payload, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    out = PROJECT / "site" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page.replace("/*DATA*/null", text))
    print(f"{out.relative_to(PROJECT)}: {out.stat().st_size / 1e6:.2f} MB | listings {len(listings)} | reviews {int(stays.reviews.sum())} | YouTube {'yes' if payload['youtube'] else 'no'}")


if __name__ == "__main__":
    main()
