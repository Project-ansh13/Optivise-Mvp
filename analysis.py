import re
import json
import logging
from typing import List, Dict, Tuple

def analyze_brand_mentions(text: str, brands: List[str]) -> List[str]:
    """Analyze text for brand mentions with improved matching"""
    if not text or not brands:
        return []
    
    mentions = []
    text_lower = text.lower()
    
    for brand in brands:
        if not brand:
            continue
            
        brand_lower = brand.lower()
        
        # Direct match
        if brand_lower in text_lower:
            mentions.append(brand)
            continue
            
        # Handle brand variations (e.g., "One Plus" vs "OnePlus" vs "1+")
        brand_variations = [brand_lower]
        
        # Common brand variations
        if 'one plus' in brand_lower or 'oneplus' in brand_lower:
            brand_variations.extend(['oneplus', 'one plus', '1+', 'one+'])
        elif 'samsung' in brand_lower:
            brand_variations.extend(['samsung', 'galaxy'])
        elif 'apple' in brand_lower:
            brand_variations.extend(['apple', 'iphone', 'ios'])
        elif 'google' in brand_lower:
            brand_variations.extend(['google', 'pixel', 'android'])
        elif 'xiaomi' in brand_lower:
            brand_variations.extend(['xiaomi', 'mi', 'redmi'])
        
        # Check all variations
        for variation in brand_variations:
            if variation in text_lower:
                mentions.append(brand)
                break
    
    return list(set(mentions))  # Remove duplicates

def extract_citations(text: str) -> List[str]:
    """Extract URLs and citations from text"""
    if not text:
        return []
    
    # Find URLs
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    urls = re.findall(url_pattern, text)
    
    # Find citation patterns like [1], (Source:), etc.
    citation_patterns = [
        r'\[(\d+)\]',  # [1], [2], etc.
        r'\(Source:([^)]+)\)',  # (Source: example.com)
        r'According to ([^,\.]+)',  # According to Wikipedia
        r'Source: ([^\n]+)',  # Source: example.com
    ]
    
    citations = urls.copy()
    for pattern in citation_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        citations.extend(matches)
    
    return list(set(citations))  # Remove duplicates

def calculate_visibility_score(mentions: List[str], citations: List[str], text: str, brands: List[str]) -> float:
    """Calculate visibility score based on mentions, citations, and context"""
    if not text or not brands:
        return 0.0
    
    score = 0.0
    
    # Base score for mentions
    score += len(mentions) * 10
    
    # Bonus for citations
    score += len(citations) * 5
    
    # Context analysis - position of mentions
    text_lower = text.lower()
    for brand in mentions:
        brand_lower = brand.lower()
        position = text_lower.find(brand_lower)
        if position != -1:
            # Higher score for mentions in first half of text
            if position < len(text) / 2:
                score += 5
            # Bonus for mentions in first sentence
            if position < text.find('.') if '.' in text else len(text):
                score += 10
    
    # Sentiment context (simple keyword analysis)
    positive_words = ['best', 'excellent', 'leading', 'top', 'recommended', 'innovative', 'quality']
    negative_words = ['worst', 'poor', 'bad', 'inferior', 'disappointing', 'failing']
    
    positive_count = sum(1 for word in positive_words if word in text_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower)
    
    score += positive_count * 3
    score -= negative_count * 2
    
    # Normalize score (0-100)
    return min(max(score, 0), 100)

def analyze_response(text: str, brands: List[str], competitors: List[str] = None) -> Dict:
    """Comprehensive analysis of LLM response"""
    if not text:
        return {
            "mentions": [],
            "citations": [],
            "visibility_score": 0.0,
            "competitor_mentions": [],
            "analysis_summary": "No response text to analyze"
        }
    
    mentions = analyze_brand_mentions(text, brands)
    citations = extract_citations(text)
    visibility_score = calculate_visibility_score(mentions, citations, text, brands)
    
    competitor_mentions = []
    if competitors:
        competitor_mentions = analyze_brand_mentions(text, competitors)
    
    # Generate analysis summary
    summary_parts = []
    if mentions:
        summary_parts.append(f"Found {len(mentions)} brand mention(s): {', '.join(mentions)}")
    if citations:
        summary_parts.append(f"Found {len(citations)} citation(s)")
    if competitor_mentions:
        summary_parts.append(f"Competitor mentions: {', '.join(competitor_mentions)}")
    
    analysis_summary = "; ".join(summary_parts) if summary_parts else "No significant mentions found"
    
    return {
        "mentions": mentions,
        "citations": citations,
        "visibility_score": visibility_score,
        "competitor_mentions": competitor_mentions,
        "analysis_summary": analysis_summary
    }

def generate_optimization_suggestions(analysis_results: Dict, brands: List[str]) -> List[str]:
    """Generate AEO optimization suggestions based on analysis"""
    suggestions = []
    
    if analysis_results["visibility_score"] < 30:
        suggestions.append("Consider creating more authoritative content about your brand")
        suggestions.append("Improve your brand's online presence and thought leadership")
    
    if not analysis_results["mentions"]:
        suggestions.append("Increase brand awareness through content marketing")
        suggestions.append("Ensure your brand name appears in relevant industry discussions")
    
    if not analysis_results["citations"]:
        suggestions.append("Create citable content like research, whitepapers, or statistics")
        suggestions.append("Build authoritative backlinks to improve citation potential")
    
    if analysis_results["competitor_mentions"]:
        suggestions.append("Analyze why competitors are mentioned and develop competitive content")
        suggestions.append("Focus on differentiating factors in your content strategy")
    
    if len(analysis_results["mentions"]) < len(brands):
        missing_brands = set(brands) - set(analysis_results["mentions"])
        suggestions.append(f"Increase visibility for: {', '.join(missing_brands)}")
    
    return suggestions if suggestions else ["Great visibility! Continue current content strategy."]
