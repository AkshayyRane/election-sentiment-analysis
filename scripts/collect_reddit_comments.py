import praw
import json
import os
import sys
from datetime import datetime
from dotenv import load_dotenv
import time

# Load environment variables
load_dotenv()

class RedditTrumpCollector:
    """
    Collector for Trump-related comments from Reddit
    """
    def __init__(self, output_dir='data'):
        self.output_dir = output_dir
        self.comment_count = 0
        self.start_time = datetime.now()
        
        # Create directories
        os.makedirs(output_dir, exist_ok=True)
        os.makedirs('logs', exist_ok=True)
        
        # Initialize Reddit API
        try:
            self.reddit = praw.Reddit(
                client_id=os.getenv('REDDIT_CLIENT_ID'),
                client_secret=os.getenv('REDDIT_CLIENT_SECRET'),
                user_agent=os.getenv('REDDIT_USER_AGENT')
            )
            print("✓ Successfully connected to Reddit API")
            print(f"✓ Authenticated as: {self.reddit.read_only}")
        except Exception as e:
            print(f"❌ Failed to connect to Reddit API: {e}")
            sys.exit(1)
        
        # Track processed comment IDs to avoid duplicates
        self.processed_ids = set()
        self._load_processed_ids()
    
    def _load_processed_ids(self):
        """Load previously processed comment IDs"""
        id_file = 'data/processed_ids.txt'
        if os.path.exists(id_file):
            with open(id_file, 'r') as f:
                self.processed_ids = set(f.read().splitlines())
            print(f"✓ Loaded {len(self.processed_ids)} previously processed IDs")
    
    def _save_processed_id(self, comment_id):
        """Save processed comment ID"""
        with open('data/processed_ids.txt', 'a') as f:
            f.write(f"{comment_id}\n")
    
    def _get_filename(self):
        """Generate filename with current date"""
        date_str = datetime.now().strftime('%Y%m%d')
        return f'{self.output_dir}/reddit_comments_{date_str}.json'
    
    def _is_trump_related(self, text):
        """Check if comment is Trump-related"""
        trump_keywords = [
            'trump', 'donald trump', 'potus', 'president trump',
            '@realdonaldtrump', 'trumps', 'trump\'s'
        ]
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in trump_keywords)
    
    def _save_comment(self, comment):
        """Save comment to JSON file"""
        filename = self._get_filename()
        
        comment_data = {
            'id': comment.id,
            'subreddit': str(comment.subreddit),
            'author': str(comment.author),
            'text': comment.body,
            'score': comment.score,
            'created_utc': datetime.fromtimestamp(comment.created_utc).isoformat(),
            'permalink': f"https://reddit.com{comment.permalink}",
            'parent_id': comment.parent_id,
            'is_submitter': comment.is_submitter,
            'collected_at': datetime.now().isoformat()
        }
        
        # Save to JSON file (newline-delimited)
        with open(filename, 'a', encoding='utf-8') as f:
            json.dump(comment_data, f, ensure_ascii=False)
            f.write('\n')
        
        self.comment_count += 1
        self._save_processed_id(comment.id)
    
    def _log_event(self, message):
        """Log events to file"""
        log_file = f'logs/collection_log_{datetime.now().strftime("%Y%m%d")}.txt'
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with open(log_file, 'a') as f:
            f.write(f"[{timestamp}] {message}\n")
    
    def _save_metrics(self):
        """Save collection metrics"""
        runtime_hours = (datetime.now() - self.start_time).total_seconds() / 3600
        metrics = {
            'timestamp': datetime.now().isoformat(),
            'total_comments': self.comment_count,
            'runtime_hours': round(runtime_hours, 2),
            'comments_per_hour': round(self.comment_count / runtime_hours if runtime_hours > 0 else 0, 2),
            'current_file': self._get_filename()
        }
        
        with open('logs/collection_metrics.json', 'a') as f:
            json.dump(metrics, f)
            f.write('\n')
    
    def _print_progress(self):
        """Print progress statistics"""
        runtime = (datetime.now() - self.start_time).total_seconds() / 3600
        rate = self.comment_count / runtime if runtime > 0 else 0
        print(f"📊 Progress: {self.comment_count:,} comments | "
              f"Runtime: {runtime:.2f}h | "
              f"Rate: {rate:.0f} comments/hour")
    
    def stream_comments(self, subreddits_list):
        """
        Stream comments from specified subreddits
        """
        subreddit_names = '+'.join(subreddits_list)
        subreddit = self.reddit.subreddit(subreddit_names)
        
        print("=" * 70)
        print(f"🚀 Starting Reddit Comment Collection")
        print(f"📡 Monitoring subreddits: {subreddit_names}")
        print(f"🎯 Filtering for Trump-related comments")
        print(f"⏰ Started at: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"💾 Saving to: {self._get_filename()}")
        print("=" * 70)
        print("\nPress Ctrl+C to stop collection\n")
        
        self._log_event(f"Started streaming from: {subreddit_names}")
        
        try:
            # Stream comments in real-time
            for comment in subreddit.stream.comments(skip_existing=True):
                # Skip if already processed
                if comment.id in self.processed_ids:
                    continue
                
                # Check if Trump-related
                if self._is_trump_related(comment.body):
                    self._save_comment(comment)
                    
                    # Print progress every 50 comments
                    if self.comment_count % 50 == 0:
                        self._print_progress()
                        self._save_metrics()
                    
                    # Print sample every 10 comments
                    if self.comment_count % 10 == 0:
                        preview = comment.body[:100].replace('\n', ' ')
                        print(f"💬 r/{comment.subreddit}: {preview}...")
        
        except KeyboardInterrupt:
            print("\n\n🛑 Collection stopped by user")
            self._log_event("Collection stopped by user")
        except Exception as e:
            print(f"\n❌ Error occurred: {e}")
            self._log_event(f"Error: {e}")
        finally:
            self._print_progress()
            self._save_metrics()
            print(f"\n✓ Total comments collected: {self.comment_count:,}")
            print(f"✓ Data saved to: {self.output_dir}/")
            self._log_event(f"Collection ended. Total: {self.comment_count}")


def main():
    """
    Main execution function
    """
    # Define subreddits to monitor (political discussion subreddits)
    subreddits = [
        'politics',          # Main US politics subreddit
        'news',              # General news
        'worldnews',         # International news
        'Conservative',      # Conservative perspectives
        'PoliticalDiscussion', # In-depth political discussion
        'uspolitics',        # US politics specific
        'NeutralPolitics'    # Balanced political discussion
    ]
    
    print("\n" + "=" * 70)
    print("TRUMP SENTIMENT ANALYSIS - REDDIT DATA COLLECTION")
    print("=" * 70 + "\n")
    
    # Initialize collector
    collector = RedditTrumpCollector()
    
    # Start streaming
    collector.stream_comments(subreddits)


if __name__ == "__main__":
    main()
