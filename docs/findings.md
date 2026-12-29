# Findings

Data: Inside Airbnb, Edinburgh, 19 September 2026 (CC BY 4.0). All numbers come from the notebooks and from `outputs/tables`.

## 1. Can price be predicted?

Partly. Linear regression uses neighbourhood, room type, property type, superhost status, guests and bedrooms. The simulated cost is not used.

| On 1,030 unseen listings | Average error (MAE) | RMSE | R2 | Typical error |
|---|---|---|---|---|
| Guess the median of the room type | £83.59 | £130.80 | 0.17 | 26.9% |
| Model before tuning | £61.09 | £96.83 | 0.55 | 19.8% |
| Model after 5-fold tuning | £60.99 | £96.55 | 0.55 | 19.8% |

Tuning changed almost nothing. The model is limited by its inputs, not by its settings. Training and test errors are close, so it is not overfitted.

### Where the price model works well, and where it does not

Every listing here was predicted by a model that had not seen it (5 folds, 5,185 listings).

| Room type | Listings | Average error | Typical error | Better than the simple guess by |
|---|---|---|---|---|
| Entire home/apt | 3,645 | £71 | 19% | 26% |
| Private room | 1,506 | £41 | 21% | 19% |
| Hotel room | 16 | £97 | 39% | 48% |
| Shared room | 18 | £34 | 59% | **58% worse** |

- **Works well:** whole homes and private rooms, which are 99% of listings.
- **Does not work:** shared rooms. Hotel rooms are also poor. Both have fewer than 20 listings, too few to learn from.

By neighbourhood (46 areas with 30 or more listings):

- **Best:** Granton and Royston Mains (12.7% typical error), Boswall and Pilton (13.7%), Gilmerton South and the Murrays (13.7%), Bonnington (13.9%), Leith (Albert Street) (14.2%).
- **Worst:** Slateford and Chesser (29.3%), Stenhouse and Saughton Mains (28.8%), Ratho, Ingliston and Gogar (25.9%), Muirhouse (24.9%).
- The busiest area, Old Town, Princes Street and Leith Street (677 listings), is average at 19.6%.
- The best and worst areas have only about 30 to 60 listings each, so their exact order could change with new data.
- The model beats the simple guess in all 46 areas, but only just in Great Junction Street (4%) and Slateford and Chesser (6%).

By price: the model is best from £200 to £300 (14% typical error). It guesses too high for cheap listings and far too low above £500 (£231 too low on average). It should not be used for luxury listings; prices above £1,000 were left out.

## 2. Can the rating class be predicted?

Only a little. High means a rating of 4.8 or more.

| On 960 unseen listings | Accuracy | F1 | Finds High | Finds Normal | AUC |
|---|---|---|---|---|---|
| Always answer High | 65.3% | | 100% | 0% | 0.50 |
| Logistic regression | 71.8% | 0.72 | 79% | 57% | 0.75 |
| Random forest (100 trees, depth 5) | 69.0% | 0.65 | 91% | 27% | 0.75 |
| Logistic, without superhost | 64.0% | 0.62 | 80% | 34% | 0.62 |
| Random forest, without superhost | 65.3% | 0.52 | 100% | 0% | 0.61 |

- **Most of the skill comes from superhost status.** Airbnb gives that status partly for a high host rating, so it already holds some of the answer. Without it, neither model beats always answering High.
- Logistic regression is the better choice, because the forest calls nearly everything High.
- **By room type:** logistic regression is right for 74% of private rooms (71% by always answering High) and 71% of whole homes (63%). Only 6 shared rooms were tested, too few to judge.
- **By neighbourhood** (20 or more test listings): best in Stockbridge (81%), Deans Village (79%) and Hillside and Calton Hill (79%). It fails in Broughton South (52%) and Dalry and Fountainbridge (59%), where always answering High would be right more often (70% and 62%). These groups have 21 to 132 listings, so treat them as a guide only.

## 3. Do listings with more positive reviews have higher ratings?

**Yes, moderately.** For 5,140 listings with 5 or more English reviews, the rank correlation between average sentiment and rating is **0.32** (95% range 0.29 to 0.34).

| Listings by sentiment | Average rating | Rated 4.8 or more |
|---|---|---|
| Least positive fifth | 4.66 | 38% |
| Second | 4.80 | 60% |
| Third | 4.84 | 69% |
| Fourth | 4.86 | 76% |
| Most positive fifth | 4.87 | 78% |

- The biggest step is between the least positive fifth and the rest. Above the middle, more positive words add little.
- The link is the same for whole homes and private rooms (0.31 each), and positive in all 28 neighbourhoods with 50 or more such listings.
- It is far from perfect: 38% of the least positive listings are still rated High.
- This is a link, not a cause. The same guests write the review and give the rating. For that reason sentiment is not an input to the rating model.

## 4. What do people say about Edinburgh on YouTube?

The 20 most viewed videos of the channel Rhona The Unicorn, 29 December 2026: 1,010 English comments. 61% are positive, 31% neutral and 8% negative. Airbnb reviews are far more positive (97%). At most 100 comments were read per video, and one channel's fans do not stand for all visitors.

As a check, Claude (AI) read 20 random comments and labelled them without seeing TextBlob's labels. They agree on 17 of 20. All three misses are friendly comments that TextBlob calls neutral, and one of them is in Spanish, so the English filter is not perfect either. The real share of positive comments is probably a little higher than 61%. These are not the student's own labels.

## 5. Limits

- **Prices are quotes.** Each price is for one stay on one date, mostly September to November 2026. It is not a yearly average, and season is not in the model.
- **No price for 1,097 listings (17%).** They are left out of the price model and may differ from the rest.
- **Old reviews are undercounted.** The file only holds reviews of listings that still exist, so growth over the years looks stronger than it was.
- **Nearly all reviews are positive** (97% of the English ones), so sentiment separates listings weakly.
- **TextBlob is simple.** It reads English only (111,855 reviews are not scored) and misses plain complaints: "The shower did not work for three days" scores 0. It also scored US "cozy" as negative, which this project corrected.
- **Shared reviews.** 305 reviews appear on several listings at once and add 995 rows (0.14%).
- **Revenue, expenses and profit are simulated.** They show the method and say nothing about real hosts.

## 6. Ethics

The data is public and licensed CC BY 4.0. Names and ids were removed before loading. A price or rating guess should not be used to judge a host, above all in areas and room types where the model is weak.
