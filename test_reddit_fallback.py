#!/usr/bin/env python3
"""
Fallback question generator for testing when Reddit API is unavailable
"""

from datetime import datetime
import json

def generate_sample_questions(root_query, industry, country):
    """Generate sample questions based on industry and query patterns"""
    
    # Sample question templates by industry
    industry_templates = {
        'technology': [
            f"What's the best {root_query} for beginners?",
            f"Which {root_query} should I buy in {country}?",
            f"How much should I spend on {root_query}?",
            f"Is {root_query} worth it in 2024?",
            f"What are the pros and cons of {root_query}?",
            f"Where can I buy {root_query} in {country}?",
            f"Best budget {root_query} under $500?",
            f"How to choose between different {root_query} brands?",
            f"What features should I look for in {root_query}?",
            f"Any recommendations for {root_query} deals?"
        ],
        'automotive': [
            f"Best {root_query} for first-time buyers?",
            f"Which {root_query} has the lowest maintenance cost?",
            f"What's the price range for {root_query} in {country}?",
            f"Should I buy new or used {root_query}?",
            f"Most reliable {root_query} brands?",
            f"Best financing options for {root_query}?",
            f"What insurance costs for {root_query}?",
            f"Fuel efficiency of {root_query}?",
            f"Resale value of {root_query}?",
            f"Best time to buy {root_query}?"
        ],
        'finance': [
            f"How to invest in {root_query}?",
            f"Is {root_query} a good investment in {country}?",
            f"What are the risks of {root_query}?",
            f"Best platform for {root_query} trading?",
            f"Tax implications of {root_query} in {country}?",
            f"How much should I invest in {root_query}?",
            f"Long-term vs short-term {root_query} strategy?",
            f"Best {root_query} for beginners?",
            f"How to diversify with {root_query}?",
            f"Expected returns from {root_query}?"
        ]
    }
    
    # Default templates if industry not found
    default_templates = [
        f"What's the best {root_query}?",
        f"How to choose {root_query}?",
        f"Where to buy {root_query} in {country}?",
        f"Is {root_query} worth the money?",
        f"Pros and cons of {root_query}?",
        f"Best budget {root_query}?",
        f"How much does {root_query} cost?",
        f"Which brand makes the best {root_query}?",
        f"What to look for when buying {root_query}?",
        f"Any deals on {root_query}?"
    ]
    
    templates = industry_templates.get(industry.lower(), default_templates)
    
    # Generate questions with categories and engagement scores
    questions = []
    categories = ['research', 'consideration', 'purchase']
    subreddits = ['askreddit', 'advice', 'buyitforlife', 'deals', 'reviews']
    
    for i, template in enumerate(templates):
        question = {
            'text': template,
            'source': 'title',
            'post_id': f'sample_{i}',
            'subreddit': subreddits[i % len(subreddits)],
            'score': 50 - (i * 3),  # Decreasing scores
            'num_comments': 25 - (i * 2),
            'url': f'https://reddit.com/r/{subreddits[i % len(subreddits)]}/sample_{i}',
            'engagement_score': (50 - (i * 3)) + (25 - (i * 2)) * 2,
            'created_utc': datetime.now().isoformat(),
            'category': categories[i % len(categories)]
        }
        questions.append(question)
    
    return questions

if __name__ == "__main__":
    # Test the fallback generator
    sample = generate_sample_questions("smartphone under 500", "technology", "India")
    print(json.dumps(sample[:3], indent=2))