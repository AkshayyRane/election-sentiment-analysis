import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# CONFIGURATION
INPUT_FILE = 'data_processed/reddit_election_2025_scored.csv'
OUTPUT_DIR = 'plots'

def set_style():
    """Sets a professional plotting style."""
    sns.set_theme(style="whitegrid")
    plt.rcParams['figure.figsize'] = (12, 6)
    plt.rcParams['font.size'] = 12

def plot_sentiment_trend(df):
    """Plots the daily average sentiment score over time."""
    print("--> Generating Trend Plot...")
    
    # Group by date and calculate mean sentiment
    daily_sentiment = df.groupby('date')['sentiment_score'].mean().reset_index()
    
    plt.figure()
    # Create the line plot
    sns.lineplot(data=daily_sentiment, x='date', y='sentiment_score', marker='o', linewidth=2.5, color='#2c3e50')
    
    # Add a horizontal line at 0 (Neutral)
    plt.axhline(0, color='red', linestyle='--', alpha=0.5, label='Neutral Threshold')
    
    plt.title('Daily Average Sentiment Toward Trump (2025 Election)', fontsize=16, fontweight='bold')
    plt.xlabel('Date')
    plt.ylabel('Average Sentiment Score (-1 to +1)')
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()
    
    plt.savefig(f"{OUTPUT_DIR}/sentiment_trend.png", dpi=300)
    plt.close()

def plot_subreddit_comparison(df):
    """Plots sentiment comparison across top 5 subreddits."""
    print("--> Generating Subreddit Comparison Plot...")
    
    # Get top 5 subreddits
    top_subs = df['subreddit'].value_counts().head(5).index
    sub_data = df[df['subreddit'].isin(top_subs)]
    
    # Calculate mean sentiment per subreddit
    sub_sentiment = sub_data.groupby('subreddit')['sentiment_score'].mean().sort_values().reset_index()
    
    plt.figure()
    # Color bars based on sentiment (Red=Negative, Green=Positive/Neutral)
    palette = sns.diverging_palette(10, 130, n=5)
    
    sns.barplot(data=sub_sentiment, x='subreddit', y='sentiment_score', palette='RdBu')
    
    plt.axhline(0, color='black', linewidth=1)
    plt.title('Average Sentiment by Subreddit', fontsize=16, fontweight='bold')
    plt.xlabel('Subreddit')
    plt.ylabel('Average Sentiment Score')
    plt.tight_layout()
    
    plt.savefig(f"{OUTPUT_DIR}/subreddit_comparison.png", dpi=300)
    plt.close()

def plot_sentiment_distribution(df):
    """Plots the count of Positive vs Negative vs Neutral."""
    print("--> Generating Distribution Plot...")
    
    plt.figure()
    
    # Order: Negative, Neutral, Positive
    order = ['Negative', 'Neutral', 'Positive']
    colors = ['#e74c3c', '#95a5a6', '#2ecc71'] # Red, Grey, Green
    
    sns.countplot(data=df, x='sentiment_label', order=order, palette=colors)
    
    plt.title('Overall Sentiment Distribution', fontsize=16, fontweight='bold')
    plt.xlabel('Sentiment Category')
    plt.ylabel('Number of Comments')
    plt.tight_layout()
    
    plt.savefig(f"{OUTPUT_DIR}/sentiment_distribution.png", dpi=300)
    plt.close()

def main():
    print("--- Phase 4: Starting Data Visualization ---")
    
    # 1. Create Output Directory
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    # 2. Load Data
    if not os.path.exists(INPUT_FILE):
        print(f"❌ Error: Input file {INPUT_FILE} not found.")
        return
        
    df = pd.read_csv(INPUT_FILE, parse_dates=['date'], low_memory=False)
    print(f"--> Loaded {len(df)} records.")
    
    # 3. Setup Style
    set_style()
    
    # 4. Generate Plots
    plot_sentiment_trend(df)
    plot_subreddit_comparison(df)
    plot_sentiment_distribution(df)
    
    print("-" * 30)
    print("✅ Success! Check the 'plots' folder for your images.")
    print("-" * 30)

if __name__ == "__main__":
    main()
