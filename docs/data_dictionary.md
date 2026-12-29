# Data dictionary

**Source:** Inside Airbnb, Edinburgh, snapshot of 19 September 2026, https://insideairbnb.com/get-the-data/
**Licence:** Creative Commons Attribution 4.0 (CC BY 4.0). Credit: Inside Airbnb.

Columns that start with `sim_` are **simulated**. They are not real Airbnb data.

## listings.csv: 6,342 rows, one per listing

| Column | Type | Unit or allowed values | Missing | Source |
|---|---|---|---|---|
| id | whole number | unique | 0 | Inside Airbnb |
| neighbourhood | text | 111 names | 0 | Inside Airbnb, `neighbourhood_cleansed` (the column called `neighbourhood` is empty in this snapshot) |
| latitude, longitude | number | degrees | 0 | Inside Airbnb (Airbnb moves the point slightly for privacy) |
| room_type | text | Entire home/apt, Private room, Hotel room, Shared room | 0 | Inside Airbnb |
| property_type | text | 48 types | 0 | Inside Airbnb |
| host_is_superhost | text | t or f | 0 | Inside Airbnb |
| accommodates | whole number | guests, 1 to 16 | 0 | Inside Airbnb |
| bedrooms | number | 0 to 12 | 48 | Inside Airbnb |
| price | number | pounds (£) per night | 1,097 | Inside Airbnb. The file prints a "$" sign, but its raw quote says the currency is GBP |
| price_quote_checkin_date | date | the stay the price was quoted for | 937 | Inside Airbnb |
| number_of_reviews | whole number | 0 or more | 0 | Inside Airbnb |
| review_scores_rating | number | 1 to 5 | 423 | Inside Airbnb |
| **sim_cost_per_night** | number | pounds (£) per night | 1,097 | **Simulated**: price x a random share from 40% to 60%, seed 7. Never used as a model input |

## reviews.csv: 714,112 rows, one per review shown on a listing

| Column | Type | Unit or allowed values | Missing | Source |
|---|---|---|---|---|
| listing_id | whole number | matches `listings.id` | 0 | Inside Airbnb |
| review_id | whole number | unique together with `listing_id` | 0 | Inside Airbnb |
| date | date | 2010-09-19 to 2026-09-19 | 0 | Inside Airbnb |
| comments | text | any language | 58 empty | Inside Airbnb |
| **sim_nights_stayed** | whole number | 1 to 7 | 0 | **Simulated**: random, seed 7 |

## Columns made by this project

| Column | Meaning |
|---|---|
| is_english | the review looks English, judged by common words |
| sentiment | TextBlob polarity, from -1 (negative) to 1 (positive) |
| subjectivity | TextBlob subjectivity, from 0 (fact) to 1 (opinion) |
| sentiment_label | Positive (0.05 or more), Negative (-0.05 or less), Neutral, or Not scored (not English or empty) |
| mean_sentiment | average sentiment of a listing's English reviews |
| rating_class | **class to predict**: High (rating of 4.8 or more) or Normal |
| topics | comma-separated themes found in a review by keyword |
| sim_revenue, sim_expenses | **simulated**: `sim_nights_stayed` x `price`, and x `sim_cost_per_night` |

## Not collected

Reviewer names, reviewer ids, host names, host ids and photo links are never read into the project.
Review text can still mention a host's first name, so review text is not published in this repository.
