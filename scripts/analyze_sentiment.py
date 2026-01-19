import pandas as pd
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer
import os

# CONFIGURATION
INPUT_FILE = 'data_processed/reddit_election_2025_cleaned.csv'
OUTPUT_FILE = 'data_processed/reddit_election_2025_scored.csv'

def setup_vader():
    """Downloads VADER lexicon if not already present."""
    try:
        nltk.data.find('sentiment/vader_lexicon.zip')
    except LookupError:
        print("--> Downloading VADER lexicon...")
        nltk.download('vader_lexicon')
    
    return SentimentIntensityAnalyzer()

def get_sentiment_label(score):
    """Classifies compound score into Positive, Neutral, or Negative."""
    if score >= 0.05:
        return 'Positive'
    elif score <= -0.05:
        return 'Negative'
    else:
        return 'Neutral'

def main():
    print("--- Phase 3: Starting Sentiment Analysis ---")
    
    # 1. Load Data
    if not os.path.exists(INPUT_FILE):
        print(f"❌ Error: Input file not found at {INPUT_FILE}")
        return

    print("--> Loading dataset...")
    # FIX: Added low_memory=False to suppress DtypeWarning
    df = pd.read_csv(INPUT_FILE, low_memory=False)
    print(f"    Loaded {len(df)} comments.")
    
    # 2. Initialize VADER
    analyzer = setup_vader()
    
    # 3. Score Comments
    print("--> Scoring sentiment (this may take 1-2 minutes)...")
    
    # Ensure text is string and handle NaNs
    df['text'] = df['text'].astype(str)
    
    # Calculate scores using VADER
    # 'compound' is a normalized metric between -1 (Negative) and +1 (Positive)
    df['sentiment_score'] = df['text'].apply(lambda x: analyzer.polarity_scores(x)['compound'])
    
    # Assign labels
    df['sentiment_label'] = df['sentiment_score'].apply(get_sentiment_label)
    
    # 4. Save Results
    print("--> Saving results...")
    df.to_csv(OUTPUT_FILE, index=False)
    
    # 5. Print Initial Findings (The "Resume Stats")
    print("\n" + "="*40)
    print("INITIAL SENTIMENT INSIGHTS")
    print("="*40)
    
    print("\n1. Overall Sentiment Distribution (%):")
    print(df['sentiment_label'].value_counts(normalize=True) * 100)
    
    print("\n2. Average Sentiment Score by Period:")
    # Group by Period to see the shift
    print(df.groupby('period')['sentiment_score'].mean().sort_values())

    print("\n3. Average Sentiment by Subreddit (Top 5):")
    top_subs = df['subreddit'].value_counts().head(5).index
    print(df[df['subreddit'].isin(top_subs)].groupby('subreddit')['sentiment_score'].mean())
    
    print("-" * 30)
    print(f"✅ Success! Scored data saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
