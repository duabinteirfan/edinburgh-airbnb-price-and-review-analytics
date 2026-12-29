# Part code: 12
"""Step 7.8: word cloud of the YouTube comments in the newest snapshot."""
import re

import pandas as pd
from wordcloud import STOPWORDS, WordCloud

from common import PROJECT

snapshot = sorted((PROJECT / "data" / "youtube").glob("comments_*.csv"))[-1]
comments = pd.read_csv(snapshot)["comment"].dropna().str.lower().str.replace("’", "'")
text = " ".join(comments).replace("@someone", " ")
text = re.sub(r"https?://\S+", " ", text)
skip = STOPWORDS | {"edinburgh", "scotland", "video", "will", "one", "us", "im", "ive", "dont", "really", "much", "ive", "didn", "don", "went", "going", "get"}
colours = ["#1F6F6B", "#4A4E8C", "#B5473C", "#7A6A58", "#24312F"]
cloud = WordCloud(width=1600, height=800, background_color="white", stopwords=skip, collocations=False, normalize_plurals=False, regexp=r"[a-z]{3,}", max_words=80, random_state=7,
                  color_func=lambda word, random_state, **_: colours[random_state.randint(0, len(colours) - 1)]).generate(text)
cloud.to_file(PROJECT / "outputs" / "figures" / "youtube_word_cloud.png")
print(len(comments), "comments from", snapshot.name, "| top words:", ", ".join(list(cloud.words_)[:12]))
