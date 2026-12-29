# Part code: 12
"""Step 7.8: compare a reader's labels for 20 comments with TextBlob's labels.

  python src/check_sentiment_labels.py claude_label     (or my_label, once it is filled in)
"""
import sys

import pandas as pd

from common import PROJECT

folder = PROJECT / "data" / "youtube"
column = sys.argv[1] if len(sys.argv) > 1 else "claude_label"
labels = pd.read_csv(folder / "label_20_comments.csv")
if labels[column].isna().any():
    sys.exit(f"{column} is not filled in for {labels[column].isna().sum()} of {len(labels)} comments")
# The sample was drawn from the first snapshot.
scored = pd.read_csv(folder / "comments_2026-12-29.csv")[["video_id", "date", "comment", "sentiment_label"]]
both = labels.merge(scored, on=["video_id", "date", "comment"], validate="one_to_one")
assert len(both) == len(labels), "some comments were not found in the snapshot"
same = both[column] == both["sentiment_label"]
print(f"{column} and TextBlob agree on {same.sum()} of {len(both)} comments")
print(pd.crosstab(both[column], both["sentiment_label"]))
print(both.loc[~same, ["comment", column, "sentiment_label"]].to_string(index=False))
