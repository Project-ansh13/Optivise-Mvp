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
    """Extract URLs and citations from text with improved patterns"""
    if not text:
        return []
    
    citations = []
    
    # Find direct URLs
    url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
    urls = re.findall(url_pattern, text)
    citations.extend(urls)
    
    # Find citation patterns
    citation_patterns = [
        r'\[(\d+)\]',  # [1], [2], etc.
        r'\(Source:([^)]+)\)',  # (Source: example.com)
        r'According to ([^,\.]+)',  # According to Wikipedia
        r'Source: ([^\n]+)',  # Source: example.com
        r'based on ([^,\.]+)',  # based on reports
        r'via ([^,\.]+)',  # via TechCrunch
        r'from ([A-Z][a-zA-Z\s]+)',  # from GSMArena, etc.
    ]
    
    for pattern in citation_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        citations.extend([match.strip() for match in matches if match.strip()])
    
    # Find brand/company mentions that could be citations (country-agnostic for now)
    tech_sources = [
        'GSMArena', 'TechCrunch', 'The Verge', 'Engadget', 'CNET', 'Android Authority',
        'XDA Developers', 'PhoneArena', 'Digital Trends', 'Tom\'s Guide', 'NotebookCheck',
        'AnandTech', 'Gadgets 360', '91mobiles', 'Times of India', 'Economic Times',
        'TechRadar', 'PC Mag', 'Wired', 'Ars Technica', 'ZDNet'
    ]
    
    for source in tech_sources:
        if source.lower() in text.lower():
            citations.append(source)
    
    # Remove duplicates and clean up
    citations = list(set([citation.strip() for citation in citations if citation.strip()]))
    
    return citations[:10]  # Limit to top 10 citations

def calculate_visibility_score(mentions: List[str], citations: List[str], text: str, brands: List[str]) -> float:
    """
    Calculate visibility score (0-100) based on comprehensive analysis:
    
    SCORING LOGIC:
    - Base score: 10 points per brand mention
    - Citation bonus: 5 points per citation/source reference
    - Position bonus: +10 points if mentioned in first sentence, +5 if in first half
    - Context bonus: +3 points per positive word, -2 points per negative word
    - Frequency bonus: +2 points for each additional mention beyond first
    - Authority bonus: +5 points for mentions with credible sources
    """
    if not text or not brands:
        return 0.0
    
    score = 0.0
    text_lower = text.lower()
    
    # Base score: 10 points per brand mention
    total_mentions = len(mentions)
    score += total_mentions * 10
    
    # Citation/source bonus: 5 points per citation
    score += len(citations) * 5
    
    # Context and position analysis
    for brand in mentions:
        brand_lower = brand.lower()
        
        # Find all occurrences of this brand
        brand_positions = []
        start = 0
        while True:
            pos = text_lower.find(brand_lower, start)
            if pos == -1:
                break
            brand_positions.append(pos)
            start = pos + 1
        
        # Frequency bonus: +2 points for each mention beyond first
        if len(brand_positions) > 1:
            score += (len(brand_positions) - 1) * 2
        
        # Position analysis for first mention
        if brand_positions:
            first_mention_pos = brand_positions[0]
            
            # First sentence bonus (+10)
            first_sentence_end = text.find('.') if '.' in text else len(text)
            if first_mention_pos < first_sentence_end:
                score += 10
            
            # First half bonus (+5)
            elif first_mention_pos < len(text) / 2:
                score += 5
    
    # Sentiment and context analysis
    positive_words = [
        'best', 'excellent', 'leading', 'top', 'recommended', 'innovative', 
        'quality', 'outstanding', 'superior', 'premium', 'flagship', 'impressive'
    ]
    negative_words = [
        'worst', 'poor', 'bad', 'inferior', 'disappointing', 'failing',
        'mediocre', 'subpar', 'inadequate', 'problematic'
    ]
    
    positive_count = sum(1 for word in positive_words if word in text_lower)
    negative_count = sum(1 for word in negative_words if word in text_lower)
    
    score += positive_count * 3  # +3 per positive word
    score -= negative_count * 2  # -2 per negative word
    
    # Authority bonus: +5 if mentioned with credible sources
    authority_indicators = ['according to', 'reports suggest', 'studies show', 'data indicates']
    for indicator in authority_indicators:
        if indicator in text_lower:
            score += 5
            break
    
    # Normalize to 0-100 range
    return round(min(max(score, 0), 100), 1)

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

def extract_citations_by_country(text: str, country: str) -> List[str]:
    """Extract country-specific citations from text"""
    citations = extract_citations(text)
    
    # Country-specific source mapping
    country_sources = {
        'India': ['Times of India', 'Economic Times', 'Gadgets 360', '91mobiles', 'BusinessToday', 'Hindu', 'Mint', 'NDTV', 'India Today'],
        'United States': ['TechCrunch', 'The Verge', 'Engadget', 'CNET', 'Wired', 'Wall Street Journal', 'New York Times', 'USA Today', 'CNN'],
        'United Kingdom': ['BBC', 'Guardian', 'Telegraph', 'Independent', 'Sky News', 'TechRadar', 'Financial Times'],
        'Germany': ['Spiegel', 'Bild', 'Welt', 'Frankfurter Allgemeine', 'Handelsblatt', 'Suddeutsche Zeitung'],
        'France': ['Le Monde', 'Le Figaro', 'Liberation', 'Les Echos', 'Le Parisien'],
        'Japan': ['Nikkei', 'Asahi Shimbun', 'Mainichi', 'Japan Times', 'Yomiuri Shimbun'],
        'Canada': ['Globe and Mail', 'National Post', 'CBC', 'CTV News', 'Toronto Star'],
        'Australia': ['Sydney Morning Herald', 'Australian', 'Age', 'ABC News Australia', 'Herald Sun'],
        'Singapore': ['Straits Times', 'Channel NewsAsia', 'Business Times Singapore', 'TODAY'],
        'Brazil': ['Folha de S.Paulo', 'O Globo', 'Estado de S. Paulo', 'UOL', 'G1']
    }
    
    # Filter citations to include only country-specific sources
    country_citations = []
    if country in country_sources:
        for citation in citations:
            for source in country_sources[country]:
                if source.lower() in citation.lower():
                    country_citations.append(citation)
                    break
    
    return country_citations

def analyze_brand_sentiment(text: str, brand_name: str) -> str:
    """Analyze sentiment of brand mentions in text"""
    text_lower = text.lower()
    brand_lower = brand_name.lower()
    
    # If brand is not mentioned, return neutral
    if brand_lower not in text_lower:
        return "neutral"
    
    # Extract sentences containing the brand
    import re
    sentences = re.split(r'[.!?]+', text)
    brand_sentences = [s for s in sentences if brand_lower in s.lower()]
    
    if not brand_sentences:
        return "neutral"
    
    # Positive indicators
    positive_words = [
        'best', 'top', 'excellent', 'outstanding', 'premium', 'leading', 'superior',
        'recommended', 'popular', 'trusted', 'reliable', 'quality', 'innovative',
        'award-winning', 'highly rated', 'preferred', 'great', 'amazing', 'fantastic',
        'impressive', 'successful', 'renowned', 'acclaimed', 'exceptional'
    ]
    
    # Negative indicators
    negative_words = [
        'poor', 'bad', 'worst', 'terrible', 'awful', 'disappointing', 'problematic',
        'unreliable', 'low-quality', 'overpriced', 'expensive', 'issues', 'problems',
        'complaints', 'controversy', 'scandal', 'failed', 'struggling', 'decline'
    ]
    
    positive_count = 0
    negative_count = 0
    
    for sentence in brand_sentences:
        sentence_lower = sentence.lower()
        positive_count += sum(1 for word in positive_words if word in sentence_lower)
        negative_count += sum(1 for word in negative_words if word in sentence_lower)
    
    if positive_count > negative_count:
        return "positive"
    elif negative_count > positive_count:
        return "negative"
    else:
        return "neutral"

def extract_urls_and_sources(text: str) -> List[str]:
    """Extract URLs and source names from text"""
    import re
    
    # URL patterns
    url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+|www\.[^\s<>"{}|\\^`\[\]]+|\b[a-zA-Z0-9-]+\.[a-zA-Z]{2,}[^\s<>"{}|\\^`\[\]]*'
    urls = re.findall(url_pattern, text)
    
    # Clean and deduplicate URLs
    cleaned_urls = []
    for url in urls:
        url = url.strip('.,!?;:')
        if url and url not in cleaned_urls:
            cleaned_urls.append(url)
    
    # Extract source mentions (publications, websites)
    source_patterns = [
        r'according to ([A-Z][a-zA-Z\s&]+)',
        r'reported by ([A-Z][a-zA-Z\s&]+)',
        r'from ([A-Z][a-zA-Z\s&]+)',
        r'via ([A-Z][a-zA-Z\s&]+)',
        r'source: ([A-Z][a-zA-Z\s&]+)',
        r'- ([A-Z][a-zA-Z\s&]+)$'
    ]
    
    sources = []
    for pattern in source_patterns:
        matches = re.findall(pattern, text, re.MULTILINE)
        sources.extend([match.strip() for match in matches if match.strip()])
    
    # Combine URLs and sources
    all_citations = cleaned_urls + sources
    return list(set(all_citations))  # Remove duplicates
