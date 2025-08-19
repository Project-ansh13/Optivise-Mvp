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
    
    def discover_top_questions(self, root_query: str, industry: str, country: str, custom_subreddit: str = None) -> Dict:
        """Discover top questions people are asking about a topic"""
        results = {
            'query': root_query,
            'industry': industry,
            'country': country,
            'timestamp': datetime.now().isoformat(),
            'top_questions': [],
            'question_categories': {
                'research': [],
                'consideration': [],
                'purchase': []
            },
            'subreddits_analyzed': [],
            'total_posts_analyzed': 0
        }
        
        if not self.reddit:
            results['error'] = 'Reddit API not configured'
            return results
        
        try:
            # Determine relevant subreddits
            if custom_subreddit:
                subreddits = [custom_subreddit.replace('r/', '')]
            else:
                subreddits = self.get_industry_subreddits(industry, root_query)
            
            results['subreddits_analyzed'] = subreddits
            all_questions = []
            
            # Search for questions in each subreddit
            for subreddit_name in subreddits:
                try:
                    subreddit = self.reddit.subreddit(subreddit_name)
                    
                    # Search for posts containing the root query
                    search_terms = [
                        f"{root_query}",
                        f"best {root_query}",
                        f"{root_query} {country.lower()}",
                        f"should I {root_query}",
                        f"how to {root_query}",
                        f"which {root_query}",
                        f"{root_query} recommendations"
                    ]
                    
                    for search_term in search_terms:
                        try:
                            for submission in subreddit.search(search_term, limit=20, sort='relevance', time_filter='month'):
                                # Extract questions from title and content
                                questions = self.extract_questions_from_post(submission, root_query, country)
                                all_questions.extend(questions)
                                results['total_posts_analyzed'] += 1
                        except Exception as e:
                            logging.warning(f"Error searching {subreddit_name} for '{search_term}': {e}")
                            continue
                            
                except Exception as e:
                    logging.warning(f"Error accessing subreddit {subreddit_name}: {e}")
                    continue
            
            # Process and rank questions
            if all_questions:
                # Remove duplicates and rank by engagement
                unique_questions = self.deduplicate_questions(all_questions)
                top_questions = sorted(unique_questions, key=lambda x: x['engagement_score'], reverse=True)[:10]
                
                # Categorize questions by intent
                for question in top_questions:
                    category = self.categorize_question_intent(question['text'])
                    question['category'] = category
                    results['question_categories'][category].append(question)
                
                results['top_questions'] = top_questions
            
        except Exception as e:
            results['error'] = str(e)
            logging.error(f"Error discovering questions: {e}")
        
        return results
    
    def get_industry_subreddits(self, industry: str, query: str) -> List[str]:
        """Get relevant subreddits based on industry and query"""
        industry_mapping = {
            'automotive': ['cars', 'automotive', 'whatcarshouldIbuy', 'electricvehicles', 'teslamotors', 'mechanics'],
            'technology': ['technology', 'gadgets', 'smartphones', 'laptops', 'techsupport', 'apple', 'android'],
            'healthcare': ['medicine', 'health', 'fitness', 'nutrition', 'medical', 'pharmacy'],
            'finance': ['personalfinance', 'investing', 'financialadvice', 'stocks', 'cryptocurrency', 'creditcards'],
            'retail': ['deals', 'buyitforlife', 'reviews', 'shopping', 'frugal'],
            'real-estate': ['realestate', 'realestateinvesting', 'homeowners', 'firsttimehomebuyer'],
            'education': ['education', 'university', 'college', 'studyabroad', 'teachers'],
            'travel': ['travel', 'solotravel', 'backpacking', 'digitalnomad', 'hotels'],
            'food': ['food', 'cooking', 'recipes', 'restaurants', 'nutrition'],
            'fitness': ['fitness', 'bodybuilding', 'running', 'yoga', 'nutrition'],
            'gaming': ['gaming', 'pcgaming', 'xbox', 'playstation', 'nintendo'],
            'fashion': ['fashion', 'malefashionadvice', 'femalefashionadvice', 'beauty', 'skincare']
        }
        
        base_subreddits = industry_mapping.get(industry.lower(), ['askreddit', 'advice'])
        
        # Add general question subreddits
        base_subreddits.extend(['askreddit', 'nostupidquestions', 'explainlikeimfive'])
        
        return list(set(base_subreddits))  # Remove duplicates
    
    def extract_questions_from_post(self, submission, root_query: str, country: str) -> List[Dict]:
        """Extract questions from a Reddit post"""
        questions = []
        
        # Check if title is a question
        if self.is_question(submission.title):
            question = {
                'text': submission.title,
                'source': 'title',
                'post_id': submission.id,
                'subreddit': submission.subreddit.display_name,
                'score': submission.score,
                'num_comments': submission.num_comments,
                'url': f"https://reddit.com{submission.permalink}",
                'engagement_score': submission.score + (submission.num_comments * 2),
                'created_utc': datetime.fromtimestamp(submission.created_utc).isoformat()
            }
            questions.append(question)
        
        # Extract questions from post content
        if submission.selftext:
            content_questions = self.find_questions_in_text(submission.selftext)
            for q in content_questions:
                question = {
                    'text': q,
                    'source': 'content',
                    'post_id': submission.id,
                    'subreddit': submission.subreddit.display_name,
                    'score': submission.score,
                    'num_comments': submission.num_comments,
                    'url': f"https://reddit.com{submission.permalink}",
                    'engagement_score': submission.score + (submission.num_comments * 2),
                    'created_utc': datetime.fromtimestamp(submission.created_utc).isoformat()
                }
                questions.append(question)
        
        # Check top comments for questions
        try:
            submission.comments.replace_more(limit=0)
            for comment in submission.comments[:3]:  # Top 3 comments
                if hasattr(comment, 'body') and self.is_question(comment.body):
                    question = {
                        'text': comment.body[:200] + '...' if len(comment.body) > 200 else comment.body,
                        'source': 'comment',
                        'post_id': submission.id,
                        'subreddit': submission.subreddit.display_name,
                        'score': comment.score if hasattr(comment, 'score') else 0,
                        'num_comments': 0,
                        'url': f"https://reddit.com{comment.permalink}" if hasattr(comment, 'permalink') else f"https://reddit.com{submission.permalink}",
                        'engagement_score': (comment.score if hasattr(comment, 'score') else 0) + 1,
                        'created_utc': datetime.fromtimestamp(comment.created_utc).isoformat() if hasattr(comment, 'created_utc') else datetime.now().isoformat()
                    }
                    questions.append(question)
        except Exception as e:
            logging.warning(f"Error processing comments for post {submission.id}: {e}")
        
        return questions
    
    def is_question(self, text: str) -> bool:
        """Determine if text contains a question"""
        if not text:
            return False
        
        text = text.strip().lower()
        
        # Direct question indicators
        question_starters = [
            'what', 'which', 'where', 'when', 'why', 'how', 'who', 'whose',
            'should i', 'can i', 'will', 'would', 'could', 'is it',
            'are there', 'do you', 'does anyone', 'has anyone',
            'any recommendations', 'any suggestions', 'any advice'
        ]
        
        # Check for question marks
        if '?' in text:
            return True
        
        # Check for question starters
        for starter in question_starters:
            if text.startswith(starter):
                return True
        
        return False
    
    def find_questions_in_text(self, text: str) -> List[str]:
        """Find all questions in a text"""
        if not text:
            return []
        
        # Split by sentences and filter questions
        sentences = text.split('.')
        questions = []
        
        for sentence in sentences:
            sentence = sentence.strip()
            if self.is_question(sentence) and len(sentence) > 10:
                # Clean up the question
                if not sentence.endswith('?'):
                    sentence += '?'
                questions.append(sentence)
        
        return questions[:3]  # Limit to 3 questions per text
    
    def deduplicate_questions(self, questions: List[Dict]) -> List[Dict]:
        """Remove duplicate or very similar questions"""
        unique_questions = []
        seen_questions = set()
        
        for question in questions:
            # Normalize question text for comparison
            normalized = question['text'].lower().strip().replace('?', '').replace('.', '')
            
            # Skip if we've seen a very similar question
            is_duplicate = False
            for seen in seen_questions:
                if self.questions_are_similar(normalized, seen):
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                seen_questions.add(normalized)
                unique_questions.append(question)
        
        return unique_questions
    
    def questions_are_similar(self, q1: str, q2: str) -> bool:
        """Check if two questions are similar"""
        # Simple similarity check based on common words
        words1 = set(q1.split())
        words2 = set(q2.split())
        
        # If questions share more than 60% of words, consider them similar
        if len(words1) == 0 or len(words2) == 0:
            return False
        
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        similarity = intersection / union if union > 0 else 0
        return similarity > 0.6
    
    def categorize_question_intent(self, question: str) -> str:
        """Categorize question into research, consideration, or purchase intent"""
        question = question.lower()
        
        # Purchase intent indicators
        purchase_keywords = [
            'buy', 'purchase', 'price', 'cost', 'deal', 'sale', 'discount',
            'where to buy', 'should i buy', 'worth buying', 'best deal',
            'cheapest', 'afford', 'budget for', 'financing'
        ]
        
        # Consideration intent indicators
        consideration_keywords = [
            'vs', 'versus', 'compare', 'comparison', 'better', 'best',
            'which one', 'should i choose', 'pros and cons', 'review',
            'experience with', 'recommend', 'suggestion', 'advice',
            'worth it', 'good choice'
        ]
        
        # Research intent indicators  
        research_keywords = [
            'what is', 'how does', 'explain', 'difference between',
            'learn about', 'understand', 'know about', 'information',
            'details', 'specs', 'features', 'how to', 'guide'
        ]
        
        # Count keyword matches
        purchase_score = sum(1 for keyword in purchase_keywords if keyword in question)
        consideration_score = sum(1 for keyword in consideration_keywords if keyword in question)
        research_score = sum(1 for keyword in research_keywords if keyword in question)
        
        # Return category with highest score
        scores = {
            'purchase': purchase_score,
            'consideration': consideration_score,
            'research': research_score
        }
        
        max_category = max(scores, key=scores.get)
        
        # If all scores are 0, default to research
        if scores[max_category] == 0:
            return 'research'
        
        return max_category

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