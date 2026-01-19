import praw
import os
from dotenv import load_dotenv

load_dotenv()

def test_reddit_connection():
    """
    Test Reddit API connection
    """
    print("\n🧪 Testing Reddit API Connection...\n")
    
    try:
        reddit = praw.Reddit(
            client_id=os.getenv('REDDIT_CLIENT_ID'),
            client_secret=os.getenv('REDDIT_CLIENT_SECRET'),
            user_agent=os.getenv('REDDIT_USER_AGENT')
        )
        
        print("✓ API credentials loaded")
        print(f"✓ Read-only mode: {reddit.read_only}")
        
        # Test by fetching from r/politics
        print("\n📡 Testing data retrieval from r/politics...")
        subreddit = reddit.subreddit('politics')
        
        # Get 5 recent comments
        comments = list(subreddit.comments(limit=5))
        print(f"✓ Successfully fetched {len(comments)} comments")
        
        # Show sample
        if comments:
            print("\n💬 Sample comment:")
            print(f"   Author: {comments[0].author}")
            print(f"   Text: {comments[0].body[:100]}...")
            print(f"   Score: {comments[0].score}")
        
        print("\n✅ Connection test PASSED!")
        print("You're ready to start collecting data!\n")
        return True
        
    except Exception as e:
        print(f"\n❌ Connection test FAILED: {e}\n")
        print("Please check your .env file and credentials")
        return False


if __name__ == "__main__":
    test_reddit_connection()
