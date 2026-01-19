import json
import os
from datetime import datetime
from glob import glob
from collections import Counter

def analyze_collection():
    """
    Comprehensive analysis of collected Reddit data
    """
    print("\n" + "=" * 70)
    print("📊 REDDIT COLLECTION STATUS REPORT")
    print("=" * 70)
    
    # Find all data files
    data_files = sorted(glob('data/reddit_comments_*.json'))
    
    if not data_files:
        print("\n❌ No data files found in 'data/' directory")
        return
    
    total_comments = 0
    subreddit_counts = Counter()
    daily_counts = {}
    
    # Process each file
    for filepath in data_files:
        date = os.path.basename(filepath).replace('reddit_comments_', '').replace('.json', '')
        count = 0
        
        with open(filepath, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    comment = json.loads(line)
                    count += 1
                    total_comments += 1
                    subreddit_counts[comment['subreddit']] += 1
                except json.JSONDecodeError:
                    continue
        
        daily_counts[date] = count
    
    # Display results
    print(f"\n📁 Data Files: {len(data_files)}")
    print(f"✓ Total comments collected: {total_comments:,}")
    
    # Daily breakdown
    print(f"\n📅 Daily Collection:")
    for date, count in sorted(daily_counts.items()):
        formatted_date = f"{date[:4]}-{date[4:6]}-{date[6:]}"
        print(f"   {formatted_date}: {count:,} comments")
    
    # Subreddit breakdown
    print(f"\n🗂️  Top Subreddits:")
    for subreddit, count in subreddit_counts.most_common(10):
        percentage = (count / total_comments) * 100
        print(f"   r/{subreddit}: {count:,} ({percentage:.1f}%)")
    
    # Check latest metrics
    if os.path.exists('logs/collection_metrics.json'):
        with open('logs/collection_metrics.json', 'r') as f:
            lines = f.readlines()
            if lines:
                latest = json.loads(lines[-1])
                print(f"\n⚡ Latest Metrics:")
                print(f"   Collection rate: {latest['comments_per_hour']:.0f} comments/hour")
                print(f"   Total runtime: {latest['runtime_hours']:.2f} hours")
    
    # Progress toward goal
    goal = 30000
    progress_pct = (total_comments / goal) * 100
    
    print(f"\n🎯 Progress Toward Goal:")
    print(f"   Target: {goal:,} comments")
    print(f"   Current: {total_comments:,} comments")
    print(f"   Progress: {progress_pct:.1f}%")
    
    if total_comments < goal:
        remaining = goal - total_comments
        avg_per_day = total_comments / len(daily_counts) if daily_counts else 0
        days_remaining = remaining / avg_per_day if avg_per_day > 0 else 0
        print(f"   Remaining: {remaining:,} comments")
        if days_remaining > 0:
            print(f"   Estimated days to goal: {days_remaining:.1f} days")
    else:
        print(f"   ✓ Goal achieved! ({total_comments - goal:,} over target)")
    
    # Sample comment
    if data_files:
        print(f"\n💬 Sample Recent Comment:")
        with open(data_files[-1], 'r', encoding='utf-8') as f:
            lines = f.readlines()
            if lines:
                sample = json.loads(lines[-1])
                print(f"   Subreddit: r/{sample['subreddit']}")
                print(f"   Score: {sample['score']}")
                print(f"   Text: {sample['text'][:150]}...")
    
    print("\n" + "=" * 70 + "\n")


def quick_stats():
    """Quick statistics for command line"""
    data_files = glob('data/reddit_comments_*.json')
    total = sum(1 for f in data_files for _ in open(f))
    print(f"Total comments: {total:,}")


if __name__ == "__main__":
    analyze_collection()
