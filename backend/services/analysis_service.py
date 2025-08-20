"""
Analysis Service for AEO Optimizer Platform
==========================================

This service handles all analytical operations including:
- Brand mention extraction and analysis
- Citation and source URL extraction
- Visibility score calculation
- Industry brand analysis
- Competitive analysis

Author: AEO Team
Date: August 2024
"""

import re
import logging
from typing import List, Dict, Any, Tuple
from urllib.parse import urlparse
from datetime import datetime


class AnalysisService:
    """
    Central service for analyzing AI responses and extracting insights.
    
    This class provides methods for analyzing text responses from AI engines,
    extracting brand mentions, citations, and calculating visibility scores.
    """
    
    def __init__(self):
        """Initialize the analysis service with configuration."""
        self.logger = logging.getLogger(__name__)
        
        # Common words to filter out from brand extraction
        self.common_words = {
            'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
            'by', 'from', 'up', 'about', 'into', 'through', 'during', 'before',
            'after', 'above', 'below', 'between', 'among', 'this', 'that', 'these',
            'those', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have',
            'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
            'may', 'might', 'must', 'can', 'shall', 'best', 'good', 'great', 'top',
            'popular', 'leading', 'major', 'key', 'main', 'primary', 'first', 'last',
            'new', 'old', 'big', 'small', 'large', 'high', 'low', 'more', 'most',
            'many', 'much', 'some', 'any', 'all', 'other', 'another', 'such', 'also',
            'very', 'well', 'just', 'now', 'here', 'there', 'where', 'when', 'how',
            'what', 'why', 'who', 'which', 'both', 'either', 'neither', 'each',
            'every', 'own', 'same', 'different', 'various', 'several', 'multiple',
            'company', 'companies', 'business', 'businesses', 'brand', 'brands',
            'product', 'products', 'service', 'services', 'solution', 'solutions'
        }
    
    def analyze_response(self, response_text: str, user_brands: List[str], 
                        competitors: List[str]) -> Dict[str, Any]:
        """
        Perform comprehensive analysis of an AI response.
        
        Args:
            response_text (str): Raw response text from AI engine
            user_brands (list): List of user's brand names to look for
            competitors (list): List of competitor brands to analyze
            
        Returns:
            dict: Analysis results containing mentions, citations, and scores
        """
        if not response_text:
            return self._empty_analysis_result()
        
        try:
            # Extract brand mentions (both user brands and competitors)
            mentions = self._extract_brand_mentions(response_text, user_brands + competitors)
            
            # Extract citations and source URLs
            citations = self._extract_citations(response_text)
            
            # Calculate visibility score based on mentions and context
            visibility_score = self._calculate_visibility_score(
                response_text, user_brands, mentions
            )
            
            # Analyze sentiment around brand mentions
            brand_sentiments = self._analyze_brand_sentiment(response_text, mentions)
            
            return {
                'mentions': mentions,
                'citations': citations,
                'visibility_score': visibility_score,
                'brand_sentiments': brand_sentiments,
                'total_mentions': len(mentions),
                'citation_count': len(citations),
                'analysis_timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error analyzing response: {e}")
            return self._empty_analysis_result()
    
    def _extract_brand_mentions(self, text: str, brands: List[str]) -> List[Dict[str, Any]]:
        """
        Extract brand mentions from text with context and positioning.
        
        Args:
            text (str): Text to analyze
            brands (list): List of brand names to search for
            
        Returns:
            list: List of mention objects with metadata
        """
        mentions = []
        text_lower = text.lower()
        
        for brand in brands:
            if not brand:
                continue
                
            brand_lower = brand.lower()
            
            # Find all occurrences of the brand name
            start = 0
            while True:
                pos = text_lower.find(brand_lower, start)
                if pos == -1:
                    break
                
                # Extract context around the mention (50 chars before and after)
                context_start = max(0, pos - 50)
                context_end = min(len(text), pos + len(brand) + 50)
                context = text[context_start:context_end].strip()
                
                # Determine position in response (beginning, middle, end)
                position = self._get_mention_position(pos, len(text))
                
                mentions.append({
                    'brand': brand,
                    'position': pos,
                    'context': context,
                    'section': position,
                    'exact_match': text[pos:pos + len(brand)]
                })
                
                start = pos + 1
        
        # Sort mentions by position in text
        mentions.sort(key=lambda x: x['position'])
        return mentions
    
    def _extract_citations(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract source URLs and citations from text.
        
        Args:
            text (str): Text to analyze for citations
            
        Returns:
            list: List of citation objects with URLs and metadata
        """
        citations = []
        
        # URL pattern to match various URL formats
        url_patterns = [
            r'https?://[^\s<>"{}|\\^`\[\]]+',  # Standard HTTP URLs
            r'www\.[^\s<>"{}|\\^`\[\]]+',       # www URLs without protocol
        ]
        
        for pattern in url_patterns:
            urls = re.findall(pattern, text, re.IGNORECASE)
            
            for url in urls:
                # Clean up URL (remove trailing punctuation)
                cleaned_url = re.sub(r'[.,;:!?)\]]+$', '', url)
                
                if not cleaned_url:
                    continue
                
                # Parse URL to get domain information
                try:
                    parsed = urlparse(cleaned_url if cleaned_url.startswith('http') else f'http://{cleaned_url}')
                    domain = parsed.netloc or parsed.path.split('/')[0]
                    
                    # Get context around the URL
                    url_pos = text.find(url)
                    context_start = max(0, url_pos - 100)
                    context_end = min(len(text), url_pos + len(url) + 100)
                    context = text[context_start:context_end].strip()
                    
                    citations.append({
                        'url': cleaned_url,
                        'domain': domain,
                        'context': context,
                        'position': url_pos,
                        'citation_type': self._classify_citation_type(domain)
                    })
                    
                except Exception as e:
                    self.logger.warning(f"Error parsing URL {cleaned_url}: {e}")
                    continue
        
        # Remove duplicates and sort by position
        unique_citations = []
        seen_urls = set()
        
        for citation in sorted(citations, key=lambda x: x['position']):
            if citation['url'] not in seen_urls:
                seen_urls.add(citation['url'])
                unique_citations.append(citation)
        
        return unique_citations
    
    def _calculate_visibility_score(self, text: str, user_brands: List[str], 
                                   mentions: List[Dict[str, Any]]) -> float:
        """
        Calculate brand visibility score based on mentions and context.
        
        Args:
            text (str): Full response text
            user_brands (list): List of user's brand names
            mentions (list): List of brand mention objects
            
        Returns:
            float: Visibility score from 0.0 to 10.0
        """
        if not user_brands or not text:
            return 0.0
        
        score = 0.0
        text_length = len(text)
        user_brand_mentions = [m for m in mentions if m['brand'] in user_brands]
        
        # Base score for having any mentions
        if user_brand_mentions:
            score += 2.0
        
        # Score based on number of mentions (diminishing returns)
        mention_count = len(user_brand_mentions)
        if mention_count > 0:
            score += min(3.0, mention_count * 0.5)
        
        # Score based on position of mentions (earlier = better)
        for mention in user_brand_mentions:
            position_ratio = mention['position'] / text_length
            if position_ratio < 0.2:  # First 20% of text
                score += 1.5
            elif position_ratio < 0.5:  # First 50% of text
                score += 1.0
            else:
                score += 0.5
        
        # Score based on context quality (look for positive indicators)
        positive_indicators = [
            'recommend', 'best', 'top', 'excellent', 'leading', 'popular',
            'trusted', 'reliable', 'quality', 'innovative', 'preferred'
        ]
        
        for mention in user_brand_mentions:
            context_lower = mention['context'].lower()
            positive_count = sum(1 for indicator in positive_indicators 
                               if indicator in context_lower)
            score += min(1.0, positive_count * 0.3)
        
        # Cap the score at 10.0
        return min(10.0, score)
    
    def _analyze_brand_sentiment(self, text: str, mentions: List[Dict[str, Any]]) -> Dict[str, str]:
        """
        Analyze sentiment around brand mentions.
        
        Args:
            text (str): Full response text
            mentions (list): List of brand mention objects
            
        Returns:
            dict: Dictionary of brand -> sentiment mappings
        """
        sentiments = {}
        
        positive_words = [
            'excellent', 'great', 'best', 'amazing', 'outstanding', 'superior',
            'innovative', 'reliable', 'trusted', 'leading', 'popular', 'recommended',
            'quality', 'effective', 'efficient', 'successful', 'preferred'
        ]
        
        negative_words = [
            'poor', 'bad', 'worst', 'terrible', 'awful', 'disappointing',
            'unreliable', 'problematic', 'inferior', 'outdated', 'expensive',
            'difficult', 'complicated', 'limited', 'lacking'
        ]
        
        for mention in mentions:
            context = mention['context'].lower()
            brand = mention['brand']
            
            positive_count = sum(1 for word in positive_words if word in context)
            negative_count = sum(1 for word in negative_words if word in context)
            
            if positive_count > negative_count:
                sentiments[brand] = 'positive'
            elif negative_count > positive_count:
                sentiments[brand] = 'negative'
            else:
                sentiments[brand] = 'neutral'
        
        return sentiments
    
    def extract_industry_brands(self, text: str) -> List[str]:
        """
        Extract potential brand/company names from industry analysis text.
        
        Args:
            text (str): Text to analyze for brand names
            
        Returns:
            list: List of potential brand names
        """
        if not text:
            return []
        
        brands = set()
        
        # Pattern to match capitalized words/phrases that could be brand names
        # Look for sequences of capitalized words, including those with numbers
        brand_patterns = [
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]*)*(?:\s+\d+)*\b',  # Apple, Microsoft Office, iPhone 15
            r'\b[A-Z]+\b',  # Acronyms like IBM, HP, AWS
            r'\b[A-Z][a-z]*[A-Z][a-z]*\b',  # CamelCase like YouTube, LinkedIn
        ]
        
        for pattern in brand_patterns:
            matches = re.findall(pattern, text)
            
            for match in matches:
                # Clean and validate potential brand names
                cleaned = match.strip()
                
                # Skip if it's a common word, too short, or all caps (likely acronym in sentence)
                if (len(cleaned) < 2 or 
                    cleaned.lower() in self.common_words or
                    self._is_sentence_start_word(cleaned, text)):
                    continue
                
                # Skip numbers-only or generic terms
                if cleaned.isdigit() or cleaned.lower() in ['inc', 'ltd', 'corp', 'llc']:
                    continue
                
                brands.add(cleaned)
        
        # Convert to sorted list and limit to reasonable number
        brand_list = sorted(list(brands))[:20]
        
        self.logger.info(f"Extracted {len(brand_list)} potential brands from industry analysis")
        return brand_list
    
    def extract_top_questions(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract question patterns from industry analysis text.
        
        Args:
            text (str): Text to analyze for questions
            
        Returns:
            list: List of question objects with metadata
        """
        if not text:
            return []
        
        questions = []
        
        # Pattern to match questions (sentences ending with ?)
        question_pattern = r'([A-Z][^.!?]*\?)'
        
        matches = re.findall(question_pattern, text)
        
        for i, question in enumerate(matches[:10]):  # Limit to top 10
            cleaned_question = question.strip()
            
            if len(cleaned_question) < 10:  # Skip very short questions
                continue
            
            # Categorize question by intent
            category = self._categorize_question_intent(cleaned_question)
            
            questions.append({
                'text': cleaned_question,
                'category': category,
                'rank': i + 1,
                'source': 'industry_analysis',
                'engagement_score': 100 - (i * 5)  # Decreasing engagement score
            })
        
        return questions
    
    def _get_mention_position(self, position: int, total_length: int) -> str:
        """
        Determine the section of text where a mention appears.
        
        Args:
            position (int): Character position of mention
            total_length (int): Total length of text
            
        Returns:
            str: Section identifier ('beginning', 'middle', 'end')
        """
        ratio = position / total_length
        
        if ratio < 0.33:
            return 'beginning'
        elif ratio < 0.67:
            return 'middle'
        else:
            return 'end'
    
    def _classify_citation_type(self, domain: str) -> str:
        """
        Classify the type of citation based on domain.
        
        Args:
            domain (str): Domain name of the URL
            
        Returns:
            str: Citation type classification
        """
        domain_lower = domain.lower()
        
        # News and media sources
        news_domains = ['cnn.com', 'bbc.com', 'reuters.com', 'bloomberg.com', 'techcrunch.com']
        if any(news in domain_lower for news in news_domains):
            return 'news'
        
        # Academic and research sources
        academic_indicators = ['.edu', 'scholar.google', 'researchgate', 'arxiv.org']
        if any(indicator in domain_lower for indicator in academic_indicators):
            return 'academic'
        
        # Official company websites
        if any(indicator in domain_lower for indicator in ['.com', '.org', '.net']):
            return 'official'
        
        return 'general'
    
    def _categorize_question_intent(self, question: str) -> str:
        """
        Categorize a question by user intent.
        
        Args:
            question (str): Question text to categorize
            
        Returns:
            str: Intent category ('research', 'consideration', 'purchase')
        """
        question_lower = question.lower()
        
        # Research intent indicators
        research_indicators = ['what is', 'how does', 'why do', 'explain', 'definition', 'overview']
        if any(indicator in question_lower for indicator in research_indicators):
            return 'research'
        
        # Purchase intent indicators  
        purchase_indicators = ['buy', 'purchase', 'price', 'cost', 'where to', 'deal', 'discount']
        if any(indicator in question_lower for indicator in purchase_indicators):
            return 'purchase'
        
        # Default to consideration for comparison and evaluation questions
        return 'consideration'
    
    def _is_sentence_start_word(self, word: str, full_text: str) -> bool:
        """
        Check if a capitalized word is likely just a sentence start.
        
        Args:
            word (str): Word to check
            full_text (str): Full text for context
            
        Returns:
            bool: True if likely a sentence start word
        """
        # Simple heuristic: if word appears both capitalized and lowercase, 
        # it's probably just sentence capitalization
        word_lower = word.lower()
        return word_lower in full_text.lower() and word in full_text
    
    def _empty_analysis_result(self) -> Dict[str, Any]:
        """
        Return empty analysis result structure.
        
        Returns:
            dict: Empty analysis result with default values
        """
        return {
            'mentions': [],
            'citations': [],
            'visibility_score': 0.0,
            'brand_sentiments': {},
            'total_mentions': 0,
            'citation_count': 0,
            'analysis_timestamp': datetime.utcnow().isoformat()
        }