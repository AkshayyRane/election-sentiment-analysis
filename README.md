# 🗳️ Real-Time Election Sentiment Analysis (2025)

## 📌 Project Overview
This project is an end-to-end data engineering and NLP pipeline designed to monitor, collect, and analyze public political sentiment during the 2025 US Presidential Election. 

Over a 30-day period, the system collected **150,000+ comments** from major political subreddits (r/politics, r/Conservative, etc.) to determine how public sentiment shifted before, during, and after Election Day.

## 📊 Key Findings
- **Overall Sentiment:** The discourse was predominantly negative (**47%**) vs. positive (**38%**).
- **The "Eye of the Storm":** Surprisingly, sentiment was *least* negative on Election Day itself (-0.02) compared to the weeks prior (-0.07).
- **Polarization:** `r/PoliticalDiscussion` showed the highest negativity score (-0.30), while `r/Conservative` remained comparatively neutral (-0.03).

## 🛠️ Tech Stack
- **Infrastructure:** AWS EC2 (Ubuntu Linux) for 24/7 data ingestion.
- **Data Collection:** Python, PRAW (Reddit API), JSON.
- **Processing:** Pandas (ETL, Deduplication, Time-series formatting).
- **Analysis:** NLTK VADER (Sentiment Scoring).
- **Visualization:** Matplotlib, Seaborn.

## 📂 Project Structure
```text
├── scripts/
│   ├── collect_reddit_comments.py   # Raw data ingestion
│   ├── process_data.py              # Cleaning & Deduplication
│   ├── analyze_sentiment.py         # VADER Scoring
│   └── visualize_results.py         # Graph Generation
├── plots/                           # Generated png visualizations
├── requirements.txt                 # Dependencies
└── README.md