import os
import praw
import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional

class RedditAnalyzer:
    """Reddit API integration for social media brand analysis"""
    
    def __init__(self):
        # Initialize Reddit API client with environment variables
        self.reddit = None
        self.setup_reddit_client()
    
    def setup_reddit_client(self):
        """Setup Reddit API client with credentials"""
        try:
            client_id = os.environ.get('REDDIT_CLIENT_ID')
            client_secret = os.environ.get('REDDIT_CLIENT_SECRET')
            user_agent = os.environ.get('REDDIT_USER_AGENT', 'AEO_Optimizer_Bot_1.0')
            
            if client_id and client_secret:
                self.reddit = praw.Reddit(
                    client_id=client_id,
                    client_secret=client_secret,
                    user_agent=user_agent
                )
                logging.info("Reddit API client initialized successfully")
            else:
                logging.warning("Reddit API credentials not found in environment")
        except Exception as e:
            logging.error(f"Failed to initialize Reddit API client: {e}")
    
    def search_brand_mentions(self, brand_name: str, subreddits: List[str] = None, limit: int = 50) -> List[Dict]:
        """Search for brand mentions across Reddit"""
        if not self.reddit:
            return []
        
        mentions = []
        default_subreddits = [
            'technology', 'gadgets', 'smartphones', 'cars', 'automotive',
            'BuyItForLife', 'reviews', 'ProductReviews', 'whatcarshouldIbuy',
            'Android', 'apple', 'teslamotors', 'electricvehicles'
        ]
        
        search_subreddits = subreddits or default_subreddits
        
        try:
            # Search across multiple subreddits
            for subreddit_name in search_subreddits:
                try:
                    subreddit = self.reddit.subreddit(subreddit_name)
                    
                    # Search for brand mentions in posts
                    for submission in subreddit.search(brand_name, limit=limit//len(search_subreddits)):
                        mention = {
                            'id': submission.id,
                            'title': submission.title,
                            'content': submission.selftext[:500] if submission.selftext else '',
                            'author': str(submission.author) if submission.author else '[deleted]',
                            'subreddit': subreddit_name,
                            'url': f"https://reddit.com{submission.permalink}",
                            'score': submission.score,
                            'upvote_ratio': submission.upvote_ratio,
                            'num_comments': submission.num_comments,
                            'created_utc': datetime.fromtimestamp(submission.created_utc).isoformat(),
                            'sentiment_score': self.analyze_sentiment_basic(submission.title + ' ' + (submission.selftext or '')),
                            'source': 'reddit'
                        }
                        mentions.append(mention)
                        
                        # Get top comments for additional context
                        submission.comments.replace_more(limit=0)
                        for comment in submission.comments[:3]:  # Top 3 comments
                            if brand_name.lower() in comment.body.lower():
                                comment_mention = {
                                    'id': comment.id,
                                    'title': f"Comment on: {submission.title}",
                                    'content': comment.body[:300],
                                    'author': str(comment.author) if comment.author else '[deleted]',
                                    'subreddit': subreddit_name,
                                    'url': f"https://reddit.com{comment.permalink}",
                                    'score': comment.score,
                                    'upvote_ratio': 0.5,  # Comments don't have upvote ratio
                                    'num_comments': 0,
                                    'created_utc': datetime.fromtimestamp(comment.created_utc).isoformat(),
                                    'sentiment_score': self.analyze_sentiment_basic(comment.body),
                                    'source': 'reddit_comment'
                                }
                                mentions.append(comment_mention)
                
                except Exception as e:
                    logging.warning(f"Error searching subreddit {subreddit_name}: {e}")
                    continue
                    
        except Exception as e:
            logging.error(f"Error searching Reddit for brand {brand_name}: {e}")
        
        # Sort by score and recency
        mentions.sort(key=lambda x: (x['score'], x['created_utc']), reverse=True)
        return mentions[:limit]
    
    def analyze_sentiment_basic(self, text: str) -> float:
        """Basic sentiment analysis for Reddit content"""
        positive_words = [
            'great', 'excellent', 'amazing', 'fantastic', 'love', 'perfect', 'best',
            'awesome', 'outstanding', 'remarkable', 'superb', 'wonderful', 'brilliant',
            'recommend', 'impressive', 'satisfied', 'happy', 'pleased'
        ]
        
        negative_words = [
            'terrible', 'awful', 'horrible', 'worst', 'hate', 'disappointed',
            'frustrating', 'useless', 'broken', 'poor', 'bad', 'annoying',
            'regret', 'waste', 'avoid', 'problems', 'issues', 'unreliable'
        ]
        
        text_lower = text.lower()
        positive_count = sum(1 for word in positive_words if word in text_lower)
        negative_count = sum(1 for word in negative_words if word in text_lower)
        
        total_words = len(text_lower.split())
        if total_words == 0:
            return 0.0
        
        # Calculate sentiment score (-1 to 1)
        sentiment = (positive_count - negative_count) / max(total_words, 1)
        return max(-1.0, min(1.0, sentiment * 10))  # Scale and clamp
    
    def get_trending_topics(self, subreddits: List[str] = None, limit: int = 20) -> List[Dict]:
        """Get trending topics from relevant subreddits"""
        if not self.reddit:
            return []
        
        trending = []
        default_subreddits = ['technology', 'gadgets', 'smartphones', 'cars', 'reviews']
        search_subreddits = subreddits or default_subreddits
        
        try:
            for subreddit_name in search_subreddits:
                try:
                    subreddit = self.reddit.subreddit(subreddit_name)
                    
                    for submission in subreddit.hot(limit=limit//len(search_subreddits)):
                        topic = {
                            'title': submission.title,
                            'subreddit': subreddit_name,
                            'score': submission.score,
                            'url': f"https://reddit.com{submission.permalink}",
                            'num_comments': submission.num_comments,
                            'created_utc': datetime.fromtimestamp(submission.created_utc).isoformat()
                        }
                        trending.append(topic)
                        
                except Exception as e:
                    logging.warning(f"Error getting trends from {subreddit_name}: {e}")
                    continue
                    
        except Exception as e:
            logging.error(f"Error getting trending topics: {e}")
        
        # Sort by engagement score (score + comments)
        trending.sort(key=lambda x: x['score'] + x['num_comments'], reverse=True)
        return trending[:limit]
    
    def analyze_brand_comparison(self, brands: List[str], subreddits: List[str] = None) -> Dict:
        """Compare multiple brands on Reddit"""
        if not self.reddit:
            return {}
        
        comparison = {}
        
        for brand in brands:
            mentions = self.search_brand_mentions(brand, subreddits, limit=20)
            
            if mentions:
                avg_sentiment = sum(m['sentiment_score'] for m in mentions) / len(mentions)
                total_engagement = sum(m['score'] + m['num_comments'] for m in mentions)
                
                comparison[brand] = {
                    'mention_count': len(mentions),
                    'avg_sentiment': round(avg_sentiment, 3),
                    'total_engagement': total_engagement,
                    'avg_score': sum(m['score'] for m in mentions) / len(mentions),
                    'top_mentions': mentions[:3]  # Top 3 mentions
                }
        
        return comparison
    
    def get_reddit_insights(self, query: str, brands: List[str] = None) -> Dict:
        """Get comprehensive Reddit insights for a query"""
        insights = {
            'query': query,
            'timestamp': datetime.now().isoformat(),
            'trending_topics': [],
            'brand_mentions': {},
            'sentiment_analysis': {},
            'engagement_metrics': {}
        }
        
        if not self.reddit:
            insights['error'] = 'Reddit API not configured'
            return insights
        
        try:
            # Get trending topics related to query
            query_words = query.lower().split()
            relevant_subreddits = self.get_relevant_subreddits(query_words)
            insights['trending_topics'] = self.get_trending_topics(relevant_subreddits)
            
            # Analyze brand mentions if brands provided
            if brands:
                for brand in brands:
                    mentions = self.search_brand_mentions(brand, relevant_subreddits)
                    if mentions:
                        insights['brand_mentions'][brand] = mentions
                        
                        # Calculate sentiment
                        sentiments = [m['sentiment_score'] for m in mentions]
                        insights['sentiment_analysis'][brand] = {
                            'avg_sentiment': sum(sentiments) / len(sentiments),
                            'positive_mentions': len([s for s in sentiments if s > 0.1]),
                            'negative_mentions': len([s for s in sentiments if s < -0.1]),
                            'neutral_mentions': len([s for s in sentiments if -0.1 <= s <= 0.1])
                        }
                        
                        # Calculate engagement
                        insights['engagement_metrics'][brand] = {
                            'total_score': sum(m['score'] for m in mentions),
                            'total_comments': sum(m['num_comments'] for m in mentions),
                            'avg_upvote_ratio': sum(m['upvote_ratio'] for m in mentions if m['upvote_ratio']) / len([m for m in mentions if m['upvote_ratio']])
                        }
            
        except Exception as e:
            insights['error'] = str(e)
            logging.error(f"Error getting Reddit insights: {e}")
        
        return insights
    
    def get_relevant_subreddits(self, query_words: List[str]) -> List[str]:
        """Get relevant subreddits based on query terms"""
        tech_keywords = ['phone', 'smartphone', 'laptop', 'computer', 'tech', 'gadget', 'software', 'app']
        car_keywords = ['car', 'vehicle', 'automotive', 'truck', 'suv', 'electric', 'tesla', 'bmw', 'honda']
        gaming_keywords = ['game', 'gaming', 'console', 'pc', 'xbox', 'playstation', 'nintendo']
        
        subreddits = ['technology', 'gadgets', 'reviews', 'BuyItForLife']
        
        for word in query_words:
            if any(keyword in word for keyword in tech_keywords):
                subreddits.extend(['smartphones', 'Android', 'apple', 'techsupport'])
            elif any(keyword in word for keyword in car_keywords):
                subreddits.extend(['cars', 'automotive', 'whatcarshouldIbuy', 'teslamotors', 'electricvehicles'])
            elif any(keyword in word for keyword in gaming_keywords):
                subreddits.extend(['gaming', 'pcgaming', 'consoles', 'GameRecommendations'])
        
        return list(set(subreddits))  # Remove duplicates

# Global instance
reddit_analyzer = RedditAnalyzer()