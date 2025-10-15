import re
import json
import logging
from typing import List, Dict, Tuple, Optional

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



def validate_url(url: str) -> bool:
    """Validate if URL is properly formatted"""
    import urllib.parse
    try:
        result = urllib.parse.urlparse(url)
        return bool(result.netloc and result.scheme in ('http', 'https'))
    except:
        return False

def extract_citations(text: str) -> List[str]:
    """Extract website URLs and source citations from LLM responses"""
    if not text:
        return []
    
    citations = []
    
    # Find direct URLs (already in proper format)
    # Updated pattern to avoid capturing trailing punctuation
    url_pattern = r'https?://[a-zA-Z0-9](?:[a-zA-Z0-9\-._~:/?#[\]@!$&\'*+,;=])*[a-zA-Z0-9]'
    urls = re.findall(url_pattern, text)
    citations.extend(urls)
    
    # Extract website names and convert to URL format
    website_patterns = [
        # Direct website mentions
        r'\b([a-zA-Z0-9-]+\.(?:com|org|net|edu|gov|co\.uk|de|fr|jp|cn|in))\b',
        # Source patterns with website names
        r'(?:Source|source|from|via|according to|based on)\s*:?\s*([a-zA-Z0-9-]+\.(?:com|org|net|edu|gov))',
        r'according to\s+([a-zA-Z0-9-]+\.(?:com|org|net|edu|gov))',
        r'via\s+([a-zA-Z0-9-]+\.(?:com|org|net|edu|gov))',
        r'from\s+([a-zA-Z0-9-]+\.(?:com|org|net|edu|gov))',
    ]
    
    # Known platform mapping to proper domains - only for explicitly mentioned sources
    platform_domains = {
        'global ncap': 'www.globalncap.org',
        'globalncap': 'www.globalncap.org',
        'autocar india': 'www.autocarindia.com',
        'autocarindia': 'www.autocarindia.com',
        'carwale': 'www.carwale.com',
        'zigwheels': 'www.zigwheels.com',
        'cardekho': 'www.cardekho.com',
        'motorbeam': 'www.motorbeam.com',
        'overdrive': 'www.overdrive.in',
        'auto ndt': 'auto.ndtv.com',
        'autondtv': 'auto.ndtv.com',
        'economic times auto': 'auto.economictimes.indiatimes.com',
        'economictimes': 'economictimes.indiatimes.com',
        'times of india': 'timesofindia.indiatimes.com',
        'timesofindia': 'timesofindia.indiatimes.com',
        'gsmarena': 'www.gsmarena.com',
        'techcrunch': 'techcrunch.com',
        'forbes': 'www.forbes.com',
        'cnn': 'www.cnn.com',
        'bbc': 'www.bbc.com',
        'reuters': 'www.reuters.com',
        'bloomberg': 'www.bloomberg.com',
        'cnet': 'www.cnet.com',
        'the verge': 'www.theverge.com',
        'theverge': 'www.theverge.com',
        'wired': 'www.wired.com',
        'engadget': 'www.engadget.com',
        'edmunds': 'www.edmunds.com',
        'consumer reports': 'www.consumerreports.org',
        'consumerreports': 'www.consumerreports.org',
        'kelley blue book': 'www.kbb.com',
        'kbb': 'www.kbb.com',
        'carmax': 'www.carmax.com',
        'autotrader': 'www.autotrader.com',
        'motor trend': 'www.motortrend.com',
        'motortrend': 'www.motortrend.com'
    }
    
    # Extract website patterns
    for pattern in website_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            if match and not match.startswith(('http://', 'https://')):
                citations.append(f"https://{match}")
    
    # Extract platform mentions and convert to proper URLs - only for explicitly mentioned sources
    platform_patterns = [
        r'(?:according to|from|via|source:?|based on)\s+([a-zA-Z\s]+?)(?:\s|,|\.|$)',
        r'\b(Global NCAP|globalncap|AutoCar India|autocarindia|CarWale|carwale|ZigWheels|zigwheels|CarDekho|cardekho|MotorBeam|motorbeam|Overdrive|overdrive|Auto NDT|autoNDTV|Economic Times Auto|economictimes|Times of India|timesofindia|GSMArena|gsmarena|TechCrunch|techcrunch|Forbes|forbes|CNN|cnn|BBC|bbc|Reuters|reuters|Bloomberg|bloomberg|CNET|cnet|The Verge|theverge|Wired|wired|Engadget|engadget|Edmunds|edmunds|Consumer Reports|consumerreports|Kelley Blue Book|kbb|CarMax|carmax|AutoTrader|autotrader|Motor Trend|motortrend)\b',
        r'\b([A-Z][a-zA-Z]+(?:\s[A-Z][a-zA-Z]+)*)\s+(?:reports?|says?|states?|mentions?|data|analysis|study|research)'
    ]
    
    for pattern in platform_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            match = match.strip().lower()
            if match in platform_domains:
                citations.append(f"https://{platform_domains[match]}")
    
    # Only use citations that are explicitly mentioned or referenced in the response
    # No synthetic citations - only extract what the AI actually references
    
    # Clean and deduplicate citations
    clean_citations = []
    for citation in citations:
        citation = citation.strip()
        if citation and citation not in clean_citations:
            # Clean up malformed URLs - remove common trailing characters
            citation = citation.rstrip('.,;:!?)"\'')
            
            # Ensure proper URL format
            if not citation.startswith(('http://', 'https://')):
                if '.' in citation:
                    # Remove any leading 'www.' if already there to avoid double www
                    citation = citation.replace('www.', '')
                    citation = f"https://{citation}"
            
            # Only add if it's a valid URL
            if validate_url(citation):
                clean_citations.append(citation)
    
    return clean_citations[:5]  # Limit to 5 most relevant citations
    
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

def analyze_response(text: str, brands: List[str], competitors: Optional[List[str]] = None) -> Dict:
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

def generate_optimization_suggestions(analysis_results: Dict, brands: List[str]) -> List[Dict]:
    """Generate research-backed AEO optimization suggestions with traffic light system"""
    suggestions = []
    visibility_score = analysis_results.get("visibility_score", 0)
    mentions = analysis_results.get("mentions", [])
    citations = analysis_results.get("citations", [])
    
    # 1. Structured Content Optimization (Based on meta-analysis findings)
    if visibility_score < 40:
        suggestions.append({
            "priority": "🔴 Critical",
            "category": "Content Structure",
            "title": "Implement Structured Content Formatting",
            "description": "Add bullet points, numbered lists, and clear headings to your content. Research shows structured formatting increases LLM citation rates by 40%.",
            "effort": "Low",
            "impact": "High",
            "timeline": "1-2 weeks"
        })
    elif visibility_score < 70:
        suggestions.append({
            "priority": "🟡 Moderate",
            "category": "Content Structure", 
            "title": "Enhance Content Formatting",
            "description": "Optimize existing content with better list structures and clear subheadings to improve AI visibility.",
            "effort": "Low",
            "impact": "Medium",
            "timeline": "1-2 weeks"
        })
    else:
        suggestions.append({
            "priority": "🟢 Good",
            "category": "Content Structure",
            "title": "Content Structure Optimized",
            "description": "Your content structure supports good AI visibility. Continue using structured formatting.",
            "effort": "Low",
            "impact": "Maintenance",
            "timeline": "Ongoing"
        })
    
    # 2. Schema Markup Implementation (Microsoft confirmed for Copilot)
    suggestions.append({
        "priority": "🔴 Critical",
        "category": "Technical SEO",
        "title": "Implement Schema Markup",
        "description": "Add FAQPage, HowTo, and Organization schema to your pages. Microsoft confirms schema helps Copilot include your content.",
        "effort": "Medium",
        "impact": "High", 
        "timeline": "2-4 weeks"
    })
    
    # 3. Authority Building (Based on citation bias research)
    if not citations or len(citations) < 3:
        suggestions.append({
            "priority": "🔴 Critical",
            "category": "Authority Building",
            "title": "Create Citation-Worthy Content",
            "description": "Develop research studies, industry reports, and data-driven content. LLMs favor authoritative, well-cited sources.",
            "effort": "High",
            "impact": "High",
            "timeline": "4-8 weeks"
        })
    else:
        suggestions.append({
            "priority": "🟡 Moderate", 
            "category": "Authority Building",
            "title": "Expand Authoritative Content",
            "description": "Build on existing authority with more research-backed content and industry insights.",
            "effort": "Medium",
            "impact": "Medium",
            "timeline": "2-4 weeks"
        })
    
    # 4. Content Freshness (Recency correlation found in research)
    suggestions.append({
        "priority": "🟡 Moderate",
        "category": "Content Strategy",
        "title": "Maintain Content Freshness",
        "description": "Regularly update existing content and publish new material. Recent content shows 60% higher LLM inclusion rates.",
        "effort": "Medium",
        "impact": "Medium",
        "timeline": "Ongoing"
    })
    
    # 5. Clear, Literal Phrasing (Retrieval-augmented generation research)
    if visibility_score < 50:
        suggestions.append({
            "priority": "🔴 Critical",
            "category": "Content Optimization",
            "title": "Use Clear, Literal Language", 
            "description": "Replace complex phrasing with direct, keyword-rich language. Clear phrasing improves LLM retrieval accuracy by 35%.",
            "effort": "Medium",
            "impact": "High",
            "timeline": "2-3 weeks"
        })
    else:
        suggestions.append({
            "priority": "🟢 Good",
            "category": "Content Optimization",
            "title": "Language Clarity Maintained",
            "description": "Your content uses clear, accessible language that supports AI understanding.",
            "effort": "Low",
            "impact": "Maintenance", 
            "timeline": "Ongoing"
        })
    
    # 6. High-Authority Domain Mentions (News site correlation research)
    mentions_count = len(mentions) if mentions else 0
    if mentions_count < 2:
        suggestions.append({
            "priority": "🔴 Critical",
            "category": "PR & Outreach",
            "title": "Secure High-Authority Mentions",
            "description": "Get featured on top news sites and industry publications. High-authority mentions increase LLM brand inclusion by 80%.",
            "effort": "High", 
            "impact": "High",
            "timeline": "4-12 weeks"
        })
    else:
        suggestions.append({
            "priority": "🟡 Moderate",
            "category": "PR & Outreach", 
            "title": "Expand Media Coverage",
            "description": "Continue building relationships with authoritative publications and industry media.",
            "effort": "Medium",
            "impact": "Medium",
            "timeline": "Ongoing"
        })
    
    return suggestions

def extract_brands_from_response_text(text: str, industry: str = 'technology') -> List[str]:
    """
    Dynamically extract brand names from AI response text using intelligent pattern matching.
    This is critical for capturing brands mentioned by AI that aren't in predefined lists.
    ENHANCED: Comprehensive filtering to exclude random words and non-company terms.
    """
    import re
    
    extracted_brands = []
    
    # MASSIVELY expanded filter words - common words that are NEVER brands
    filter_words = {
        # Articles, conjunctions, prepositions
        'the', 'and', 'or', 'but', 'for', 'with', 'from', 'to', 'in', 'on', 'at', 'by', 'as',
        'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did',
        'will', 'would', 'could', 'should', 'may', 'might', 'can', 'must', 'shall',
        'here', 'there', 'where', 'when', 'why', 'how', 'what', 'which', 'who', 'whom',
        'this', 'that', 'these', 'those', 'a', 'an', 'some', 'any', 'all', 'each', 'every',
        'their', 'there', 'they', 'them', 'themselves', 'we', 'us', 'our', 'ours', 'ourselves',
        'you', 'your', 'yours', 'yourself', 'yourselves', 'he', 'him', 'his', 'himself',
        'she', 'her', 'hers', 'herself', 'it', 'its', 'itself', 'i', 'me', 'my', 'mine', 'myself',
        
        # Time-related words & retail event keywords
        'today', 'tomorrow', 'yesterday', 'now', 'then', 'soon', 'later', 'before', 'after', 'during',
        'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday',
        'january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december',
        'black', 'cyber', 'holiday', 'sale', 'sales', 'deal', 'deals', 'discount', 'discounts', 'offer', 'offers',
        'promotion', 'promotions', 'clearance', 'bargain', 'bargains', 'savings', 'special', 'specials',
        
        # Generic descriptive words that are NEVER brands
        'timing', 'standard', 'sister', 'brother', 'family', 'experience', 'bespoke', 'budget', 'premium',
        'luxury', 'basic', 'advanced', 'simple', 'complex', 'general', 'specific', 'unique', 'common',
        'regular', 'irregular', 'normal', 'abnormal', 'typical', 'atypical', 'usual', 'unusual',
        'traditional', 'modern', 'contemporary', 'classic', 'vintage', 'retro', 'current', 'previous',
        
        # Generic locations/regions
        'america', 'american', 'europe', 'european', 'asia', 'asian', 'africa', 'african', 'australia', 'australian',
        'north', 'south', 'east', 'west', 'central', 'western', 'eastern', 'northern', 'southern',
        'united', 'states', 'kingdom', 'country', 'countries', 'city', 'cities', 'region', 'regions',
        'local', 'national', 'international', 'global', 'worldwide', 'domestic', 'foreign',
        
        # Business/corporate generic terms
        'training', 'education', 'learning', 'development', 'corporate', 'business', 'enterprise',
        'professional', 'organization', 'organizations', 'institution', 'institutions',
        'program', 'programs', 'course', 'courses', 'certification', 'certifications',
        'solution', 'solutions', 'service', 'services', 'platform', 'platforms', 'system', 'systems',
        'technology', 'technologies', 'software', 'hardware', 'application', 'applications',
        'company', 'companies', 'firm', 'firms', 'corporation', 'corporations', 'inc', 'llc', 'ltd',
        
        # Job titles and roles
        'manager', 'director', 'executive', 'president', 'ceo', 'cfo', 'cto', 'vp', 'officer',
        'specialist', 'analyst', 'consultant', 'coordinator', 'administrator', 'supervisor',
        'employee', 'employees', 'staff', 'team', 'teams', 'member', 'members',
        
        # Action/descriptive words
        'different', 'various', 'several', 'many', 'few', 'other', 'another', 'such', 'same', 'new', 'old',
        'first', 'second', 'third', 'last', 'next', 'previous', 'following', 'based', 'using', 'including',
        'whether', 'while', 'since', 'because', 'although', 'however', 'therefore', 'thus', 'hence',
        'between', 'among', 'within', 'without', 'through', 'throughout', 'across', 'along',
        
        # Measurement/quantity words  
        'number', 'numbers', 'amount', 'amounts', 'total', 'sum', 'average', 'percent', 'percentage',
        'part', 'parts', 'piece', 'pieces', 'item', 'items', 'thing', 'things', 'type', 'types',
        'kind', 'kinds', 'form', 'forms', 'level', 'levels', 'degree', 'degrees',
        
        # Quality/status words
        'good', 'bad', 'best', 'worst', 'better', 'worse', 'great', 'excellent', 'poor',
        'high', 'low', 'higher', 'lower', 'highest', 'lowest', 'top', 'bottom',
        'major', 'minor', 'primary', 'secondary', 'main', 'key', 'essential', 'important',
        'significant', 'critical', 'vital', 'crucial', 'necessary', 'required', 'optional',
        'other', 'notable', 'some', 'leading', 'popular', 'irish', 'british', 'european',
        'american', 'global', 'international', 'national', 'local', 'regional',
        
        # Common abstract nouns that get capitalized but aren't brands
        'experience', 'quality', 'certification', 'expertise', 'delivery', 'support', 'success',
        'value', 'innovation', 'excellence', 'performance', 'reliability', 'flexibility',
        'efficiency', 'productivity', 'collaboration', 'communication', 'leadership', 'management',
        
        # Common adjectives/nouns that aren't brands
        'strong', 'weak', 'powerful', 'consumers', 'customers', 'buyers', 'shoppers', 'users',
        'clients', 'people', 'individuals', 'adults', 'children', 'families', 'groups'
    }
    
    # Universal generic terms that are NEVER brand names (industry-agnostic)
    generic_terms = [
        # Business terms
        'product', 'brand', 'company', 'market', 'industry', 'service', 'website', 'online', 'store',
        'business', 'enterprise', 'startup', 'vendor', 'provider', 'supplier', 'manufacturer',
        
        # Descriptive adjectives
        'diverse', 'capabilities', 'sustainability', 'nyse', 'nasdaq', 'innovative', 'advanced', 
        'cutting-edge', 'breakthrough', 'pioneering', 'leading', 'major', 'largest', 'biggest',
        'premier', 'renowned', 'established', 'emerging', 'growing', 'expanding',
        
        # Industry terms (cross-industry)
        'pharmaceutical', 'research', 'development', 'pipeline', 'portfolio', 'revenue', 'sales', 
        'global', 'international', 'worldwide', 'healthcare', 'medical', 'biotechnology', 
        'biopharmaceutical', 'life sciences', 'clinical', 'trials', 'medicines', 'drugs', 
        'medication', 'therapy', 'treatment',
        
        # Training/education terms
        'training', 'education', 'learning', 'development', 'course', 'program', 'curriculum',
        'workshop', 'seminar', 'webinar', 'certification', 'degree', 'diploma', 'qualification',
        
        # Technology terms
        'technology', 'software', 'hardware', 'platform', 'solution', 'system', 'application',
        'digital', 'cloud', 'mobile', 'web', 'internet', 'network', 'database', 'server',
        
        # Generic activity words
        'offering', 'offerings', 'providing', 'delivering', 'creating', 'building', 'developing',
        'operating', 'managing', 'running', 'supporting', 'helping', 'serving', 'working'
    ]
    
    # Brand identification patterns - ONLY high-confidence patterns
    brand_patterns = [
        # HIGH PRIORITY: Direct brand mentions with strong business context
        r'\b([A-Z][a-zA-Z&\'\-\.]+(?:\s+[A-Z][a-zA-Z&\'\-\.]*)*)\s+(?:is|offers|provides|makes|creates|produces|sells|specializes)',
        r'\b([A-Z][a-zA-Z&\'\-\.]+(?:\s+[A-Z][a-zA-Z&\'\-\.]*)*)\s+(?:brand|company|corporation|inc|llc|ltd)',
        
        # MEDIUM PRIORITY: Brands mentioned with product/service context
        r'\b(?:brand|company|provider|firm|companies|providers|firms)s?\s+(?:like|such as|including)\s+([A-Z][a-zA-Z&\'\-\.]+(?:\s+[A-Z][a-zA-Z&\'\-\.]*)*)',
        r'\b(?:founded|established|created)\s+([A-Z][a-zA-Z&\'\-\.]+(?:\s+[A-Z][a-zA-Z&\'\-\.]*)*)',
        
        # Remove overly-broad list pattern that captures random capitalized words
    ]
    
    # Track brands by priority - contextual matches are more trustworthy
    contextual_brands = []
    list_brands = []
    
    for i, pattern in enumerate(brand_patterns):
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            brand = match.strip()
            
            # Skip if too short or too long
            if not brand or len(brand) < 3 or len(brand) > 30:
                continue
            
            # CRITICAL: Reject sentence fragments with period followed by capitalized word
            # But ALLOW abbreviations like "T.J. Maxx" where period is part of initials
            # Invalid: "reunions. This", "budget. The"  Valid: "T.J. Maxx", "P.F. Chang's"
            # Check: period must be preceded by lowercase letter to be sentence-ending punctuation
            if re.search(r'[a-z]\.\s+[A-Z]', brand):
                continue
            
            # Reject other problematic punctuation (but allow periods in abbreviations like T.J. Maxx)
            if ',' in brand or '?' in brand or '!' in brand or ';' in brand or ':' in brand:
                continue
            
            # CRITICAL: Reject sentence fragments - but preserve legitimate brands with "and"/"or"
            # Check if fragment indicators appear WITH lowercase context (sentence fragments)
            # Valid: "Procter and Gamble", "Barnes and Noble"  Invalid: "experience if budget", "reunions. this"
            fragment_indicators = [' if ', ' while ', ' this ', ' that ', ' these ', ' those ', 
                                  ' when ', ' where ', ' which ', ' who ', ' whom ']
            brand_with_spaces = ' ' + brand.lower() + ' '
            if any(indicator in brand_with_spaces for indicator in fragment_indicators):
                continue
            
            # For "and"/"or"/"but" - only reject if they're NOT connecting two capitalized words (proper nouns)
            skip_brand = False
            for connector in [' and ', ' or ', ' but ']:
                if connector in brand_with_spaces:
                    # Check if both sides of connector are capitalized (legitimate brand)
                    # Use regex split to preserve word boundaries properly
                    parts = re.split(r'\s+' + connector.strip() + r'\s+', brand, maxsplit=1)
                    if len(parts) == 2:
                        # Strip and check if both parts start with capital letter (e.g., "Procter and Gamble")
                        left = parts[0].strip()
                        right = parts[1].strip()
                        if not (left and left[0].isupper() and right and right[0].isupper()):
                            skip_brand = True
                            break
                    else:
                        # Multiple connectors or weird structure
                        skip_brand = True
                        break
            
            if skip_brand:
                continue
            
            # Check against filter words - only reject if ALL words are generic
            brand_words = brand.lower().split()
            if all(word in filter_words for word in brand_words):
                continue
            
            # Check against generic terms - only reject if brand exactly matches or all words are generic
            brand_lower = brand.lower()
            if brand_lower in generic_terms or all(word in generic_terms for word in brand_words):
                continue
            
            # Exclude phrases with common non-brand words
            excluded_phrases = ['of ', 'the ', 'and ', 'for ', 'with ', 'in ', 'on ', 'at ', 'to ', 'from ']
            if any(phrase in brand.lower() + ' ' for phrase in excluded_phrases):
                continue
            
            # Additional validation: must contain at least one word that's NOT in filter_words
            # This catches cases like "Based Training" where "Based" gets capitalized
            valid_words = [w for w in brand_words if w not in filter_words and w not in generic_terms]
            if not valid_words:
                continue
            
            # Single word brands need extra validation - be very strict
            if len(brand_words) == 1:
                # Single words must be at least 5 characters and NOT be common nouns
                if len(brand) < 5:
                    continue
                # Skip if it looks like a common noun (all lowercase in our filters means it's common)
                if brand.lower() in filter_words or brand.lower() in generic_terms:
                    continue
                # For education/training, single-word brands must be whitelisted
                if industry and ('education' in industry.lower() or 'training' in industry.lower()):
                    # Skip single-word brands entirely for education/training unless multi-word
                    continue
            
            # All patterns are now high-confidence contextual patterns
            if brand not in contextual_brands:
                contextual_brands.append(brand)
    
    # Return only high-confidence contextual brands
    extracted_brands = contextual_brands
    
    # Limit to top 10 most relevant brands
    return extracted_brands[:10]

def extract_industry_brands(text: str, industry: str = 'technology') -> List[str]:
    """Extract ONLY verified brand names based on industry - no random terms allowed"""
    import re
    import logging
    
    # Industry-specific brand whitelists
    automotive_brands = [
        'Toyota', 'Honda', 'BMW', 'Mercedes', 'Mercedes-Benz', 'Audi', 'Volkswagen', 'Ford', 'GM', 'General Motors',
        'Chevrolet', 'Nissan', 'Hyundai', 'Kia', 'Mazda', 'Subaru', 'Volvo', 'Jaguar', 'Land Rover',
        'Porsche', 'Ferrari', 'Lamborghini', 'Maserati', 'Bentley', 'Rolls-Royce', 'McLaren',
        'Tesla', 'Lucid', 'Rivian', 'BYD', 'NIO', 'XPeng', 'Li Auto',
        'Maruti Suzuki', 'Maruti', 'Suzuki', 'Tata Motors', 'Tata', 'Mahindra', 'Bajaj', 'Hero MotoCorp',
        'TVS', 'Royal Enfield', 'Ashok Leyland', 'Eicher Motors', 'Force Motors',
        'Jeep', 'Chrysler', 'Dodge', 'Ram', 'Fiat', 'Alfa Romeo', 'Peugeot', 'Citroën', 'Renault',
        'Skoda', 'SEAT', 'Mini', 'Mitsubishi', 'Isuzu', 'Daihatsu', 'Acura', 'Infiniti', 'Lexus',
        'Genesis', 'Cadillac', 'Lincoln', 'Buick', 'GMC', 'Saab', 'Opel', 'Vauxhall'
    ]
    
    tech_brands = [
        'Apple', 'Samsung', 'Google', 'Microsoft', 'Meta', 'Tesla', 'NVIDIA', 'Intel', 'AMD',
        'Dell', 'HP', 'Lenovo', 'ASUS', 'Acer', 'MSI', 'Sony', 'LG', 'Panasonic', 'Toshiba',
        'IBM', 'Oracle', 'Salesforce', 'Adobe', 'Cisco', 'VMware', 'Slack', 'Zoom',
        'Netflix', 'Spotify', 'Uber', 'Airbnb', 'PayPal', 'Square', 'Stripe', 'Shopify',
        'Canon', 'Nikon', 'Epson', 'Brother', 'Xerox', 'Fitbit', 'Garmin', 'GoPro',
        'Nintendo', 'PlayStation', 'Xbox', 'Steam', 'Logitech', 'OnePlus',
        'Xiaomi', 'Huawei', 'Oppo', 'Vivo', 'Nothing', 'Motorola', 'HTC', 'BlackBerry'
    ]
    
    sports_outdoor_brands = [
        # Wetsuit and Water Sports Brands ONLY
        'O\'Neill', 'Rip Curl', 'Billabong', 'Quiksilver', 'Patagonia', 'Body Glove', 'Xcel', 'Vissla', 
        'Hurley', 'Dakine', 'Mystic', 'ION', 'NeilPryde', 'Gul', 'Alder', 'Typhoon', 'C-Skins',
        'Prolimit', 'Manera', 'Picture Organic', 'Seventyone Percent', 'Sooruz', 'Orca', 'Zone3',
        'Blueseventy', 'TYR', 'Speedo', 'Arena', 'Aqua Sphere', 'Xterra Wetsuits', 'Zoot',
        
        # Premium Outdoor Brands (that make wetsuits/water gear)
        'Nike', 'Adidas', 'Under Armour', 'Columbia', 'The North Face', 'Arc\'teryx', 
        'Merrell', 'Salomon', 'Oakley', 'Garmin', 'Suunto', 'Polar'
    ]
    
    mattress_furniture_brands = [
        # Online Direct-to-Consumer Mattress Brands
        'Casper', 'Purple', 'Tuft & Needle', 'Nectar', 'Saatva', 'Helix', 'Layla', 'Avocado', 
        'Leesa', 'Tempur-Pedic', 'Sleep Number', 'Amerisleep', 'Ghostbed', 'Puffy', 'Zinus',
        'Lucid', 'Simmons', 'Serta', 'Sealy', 'Beautyrest', 'Stearns & Foster', 'Latex for Less',
        
        # UK Mattress Brands
        'Emma', 'Eve Sleep', 'Simba', 'Brook + Wilde', 'Silentnight', 'Hypnos', 'Vispring',
        'Harrison Spinks', 'Relyon', 'Rest Assured', 'Sealy UK', 'Dormeo', 'Otty',
        
        # Traditional Furniture Brands
        'IKEA', 'Ashley Furniture', 'La-Z-Boy', 'Wayfair', 'West Elm', 'Pottery Barn',
        'Crate & Barrel', 'Room & Board', 'CB2', 'Article', 'Overstock', 'Havertys',
        
        # Luxury Mattress Brands
        'Hastens', 'Savoir', 'Aireloom', 'Kluft', 'Shifman', 'Naturepedic', 'PlushBeds'
    ]
    
    travel_tourism_brands = [
        # Online Travel Agencies (OTAs)
        'Expedia', 'Booking.com', 'Priceline', 'Kayak', 'Orbitz', 'Travelocity', 'CheapTickets',
        'Momondo', 'Skyscanner', 'Trivago', 'Hotels.com', 'Agoda', 'Vrbo', 'HomeAway',
        
        # UK Travel Companies
        'TUI', 'Thomas Cook', 'Jet2holidays', 'easyJet holidays', 'British Airways Holidays',
        'Virgin Holidays', 'First Choice', 'On the Beach', 'Love Holidays', 'Lastminute.com',
        
        # Airlines
        'British Airways', 'Virgin Atlantic', 'easyJet', 'Ryanair', 'Lufthansa', 'Emirates',
        'Delta', 'American Airlines', 'United Airlines', 'Southwest', 'JetBlue', 'Air France',
        'KLM', 'Scandinavian Airlines', 'Icelandair', 'WOW air',
        
        # Travel Planning & Tours
        'Intrepid Travel', 'G Adventures', 'Contiki', 'EF Tours', 'Rick Steves', 'Lonely Planet',
        'TripAdvisor', 'Viator', 'GetYourGuide', 'Klook', 'Airbnb Experiences',
        
        # Cruise Lines
        'Royal Caribbean', 'Carnival', 'Norwegian', 'MSC Cruises', 'Princess Cruises',
        'Celebrity Cruises', 'Holland America', 'Disney Cruise Line',
        
        # Car Rental
        'Hertz', 'Avis', 'Enterprise', 'Budget', 'Europcar', 'Sixt', 'National Car Rental',
        
        # Accommodation
        'Airbnb', 'Marriott', 'Hilton', 'Hyatt', 'IHG', 'Accor', 'Wyndham', 'Choice Hotels',
        'Premier Inn', 'Travelodge', 'YHA'
    ]
    
    beauty_cosmetics_brands = [
        # International Beauty Brands
        'L\'Oreal', 'Maybelline', 'Revlon', 'CoverGirl', 'Max Factor', 'Rimmel', 'Bourjois',
        'NYX', 'Urban Decay', 'MAC', 'Sephora', 'Clinique', 'Estee Lauder', 'Lancome',
        'Chanel', 'Dior', 'YSL', 'Guerlain', 'Givenchy', 'Tom Ford', 'NARS', 'Bobbi Brown',
        'Too Faced', 'Tarte', 'Benefit', 'Anastasia Beverly Hills', 'Fenty Beauty', 'Rare Beauty',
        
        # Indian Beauty Brands
        'Lakme', 'Lotus', 'Colorbar', 'Faces Canada', 'Sugar Cosmetics', 'MyGlamm', 'Nykaa',
        'Plum', 'Forest Essentials', 'Kama Ayurveda', 'Biotique', 'Himalaya', 'Patanjali',
        'Wow Skin Science', 'Mamaearth', 'The Body Shop', 'Bath & Body Works',
        
        # Skincare Brands
        'Olay', 'Neutrogena', 'Cetaphil', 'Dove', 'Nivea', 'Garnier', 'Pond\'s', 'Fair & Lovely',
        'Clean & Clear', 'Aveeno', 'La Roche Posay', 'Vichy', 'The Ordinary', 'Paula\'s Choice',
        'Drunk Elephant', 'Glossier', 'Cerave', 'Eucerin', 'Kiehl\'s', 'Origins',
        
        # Premium Luxury Brands
        'La Mer', 'SK-II', 'Sisley', 'La Prairie', 'Creme de la Mer', 'Shiseido', 'Sulwhasoo',
        'Charlotte Tilbury', 'Pat McGrath Labs', 'Hourglass', 'Laura Mercier', 'Armani Beauty'
    ]
    
    education_training_brands = [
        # Global Online Learning Platforms
        'Coursera', 'Udemy', 'LinkedIn Learning', 'Udacity', 'Pluralsight', 'Skillshare', 
        'edX', 'Khan Academy', 'Codecademy', 'DataCamp', 'Treehouse', 'FutureLearn',
        
        # Corporate Training Providers
        'Skillsoft', 'Cornerstone', 'SAP SuccessFactors', 'Oracle University', 'Workday Learning',
        'Degreed', 'EdCast', 'Docebo', 'TalentLMS', 'Adobe Captivate Prime',
        
        # Professional Development
        'Dale Carnegie', 'Franklin Covey', 'AMA', 'ATD', 'Ken Blanchard Companies',
        'Wilson Learning', 'DDI', 'GP Strategies', 'BTS', 'Korn Ferry',
        
        # IT & Technical Training
        'Global Knowledge', 'New Horizons', 'Learning Tree International', 'Firebrand',
        'QA', 'CompTIA', 'Red Hat Training', 'Microsoft Learn', 'AWS Training',
        'Google Cloud Training', 'Cisco Learning Network',
        
        # Business Schools & Executive Education
        'Harvard Business School', 'INSEAD', 'London Business School', 'Wharton',
        'Stanford GSB', 'MIT Sloan', 'Columbia Business School', 'Kellogg',
        
        # Ireland-specific Training Companies
        'FIT', 'Pitman Training', 'Griffith College', 'Portobello Institute',
        'National College', 'Independent Colleges', 'Dorset College'
    ]
    
    food_beverage_brands = [
        # Famous London Indian Restaurants
        'Gymkhana', 'Dishoom', 'Benares', 'Amaya', 'Zaika', 'Tamarind', 'Veeraswamy', 'Cinnamon Club',
        'Indian Accent', 'Quilon', 'Roti Chai', 'Hoppers', 'Kricket', 'Gunpowder', 'Brigadiers',
        'Bombay Brasserie', 'Chutney Mary', 'Masala Zone', 'Malabar Junction', 'Chakra',
        
        # Chain Restaurants
        'McDonald\'s', 'KFC', 'Burger King', 'Subway', 'Pizza Hut', 'Domino\'s', 'Nando\'s',
        'Starbucks', 'Costa Coffee', 'Pret A Manger', 'Greggs', 'Wagamama', 'YO! Sushi',
        'Pizza Express', 'Zizzi', 'Ask Italian', 'Prezzo', 'Bella Italia', 'Frankie & Benny\'s',
        
        # Fine Dining
        'Gordon Ramsay', 'Nobu', 'Sketch', 'Duck & Waffle', 'Aqua Shard', 'Hutong', 'Oblix',
        'Rules', 'Simpson\'s', 'Savoy Grill', 'Hakkasan', 'Yauatcha', 'Roka', 'Zuma',
        
        # Casual Dining
        'Nando\'s', 'TGI Friday\'s', 'Hard Rock Cafe', 'Rainforest Cafe', 'Planet Hollywood',
        'Bill\'s', 'Carluccio\'s', 'Jamie\'s Italian', 'Byron', 'Honest Burgers', 'Five Guys',
        
        # Coffee Chains
        'Starbucks', 'Costa Coffee', 'Caffè Nero', 'Pret A Manger', 'Paul', 'Eat', 'Leon',
        
        # Pubs & Bars
        'Wetherspoons', 'Fuller\'s', 'Young\'s', 'Nicholson\'s', 'All Bar One', 'Slug & Lettuce',
        
        # Dairy & Yogurt Brands
        'Glenisk', 'Müller', 'Muller', 'Clonakilty', 'Clonakilty Farm Foods', 'Killowen Farm', 'Killowen',
        'Alpro', 'Activia', 'Actimel', 'Fage', 'Fage Total', 'Arla', 'Arla Skyr', 'Danone',
        'Yeo Valley', 'Yoplait', 'Chobani', 'Siggi\'s', 'Skyr', 'Rachel\'s Organic', 'Onken',
        'Liberté', 'Oikos', 'Dannon', 'Emmi', 'Nestlé', 'Nestle'
    ]
    
    pharma_brands = [
        # Big Pharma - Global Leaders
        'Pfizer', 'Johnson & Johnson', 'J&J', 'Roche', 'Novartis', 'Merck', 'AbbVie', 'Sanofi', 
        'GlaxoSmithKline', 'GSK', 'AstraZeneca', 'Bristol Myers Squibb', 'BMS', 'Eli Lilly', 'Lilly',
        'Amgen', 'Gilead Sciences', 'Biogen', 'Regeneron', 'Vertex', 'Moderna', 'BioNTech',
        
        # Major US Pharma
        'Abbott', 'Merck & Co', 'Takeda', 'Boehringer Ingelheim', 'Bayer', 'Teva', 'Mylan', 
        'Viatris', 'Allergan', 'Celgene', 'Shire', 'Genzyme', 'Biogen Idec',
        
        # European Pharma
        'Novo Nordisk', 'Lundbeck', 'UCB', 'Servier', 'Ipsen', 'Pierre Fabre', 'Almirall',
        'Ferrer', 'Grifols', 'Recordati', 'Menarini', 'Chiesi',
        
        # Indian Pharma - Major Players
        'Sun Pharma', 'Dr. Reddy\'s', 'Dr Reddy\'s', 'Cipla', 'Aurobindo', 'Lupin', 'Cadila Healthcare',
        'Zydus Cadila', 'Biocon', 'Divi\'s Labs', 'Glenmark', 'Torrent Pharma', 'Alkem Labs',
        'Mankind Pharma', 'Strides Pharma', 'Natco Pharma', 'Hetero', 'Divis Labs',
        
        # Biotech & Specialty
        'Genentech', 'Immunex', 'Amylin', 'Onyx', 'Pharmacyclics', 'Incyte', 'Kite Pharma',
        'CAR-T', 'Juno Therapeutics', 'Seattle Genetics', 'Alexion', 'Alnylam', 'Ionis',
        
        # Generic & OTC
        'Sandoz', 'Actavis', 'Perrigo', 'Impax', 'Par Pharmaceutical', 'Mallinckrodt',
        'Endo Pharmaceuticals', 'West-Ward', 'Amneal', 'Zydus'
    ]
    
    retail_brands = [
        # Major Global Retailers
        'Amazon', 'Walmart', 'Target', 'Costco', 'Best Buy', 'Home Depot', 'Lowe\'s', 'Macy\'s',
        'Nordstrom', 'JCPenney', 'Kohl\'s', 'TJX Companies', 'T.J. Maxx', 'Marshall\'s', 'HomeGoods',
        
        # UK Retailers
        'Tesco', 'ASDA', 'Sainsbury\'s', 'Morrisons', 'John Lewis', 'Marks & Spencer', 'M&S',
        'Next', 'Argos', 'Currys', 'Debenhams', 'House of Fraser', 'Primark', 'H&M', 'Zara',
        'IKEA', 'B&Q', 'Homebase', 'Screwfix', 'Wickes', 'Sports Direct', 'JD Sports',
        
        # Department Stores & Fashion
        'Bloomingdale\'s', 'Saks Fifth Avenue', 'Neiman Marcus', 'Dillard\'s', 'Belk',
        'Anthropologie', 'Urban Outfitters', 'Forever 21', 'Gap', 'Old Navy', 'Banana Republic',
        'Abercrombie & Fitch', 'American Eagle', 'Hollister', 'Express', 'Ann Taylor',
        
        # Electronics & Tech Retailers
        'Apple Store', 'Microsoft Store', 'GameStop', 'Micro Center', 'Fry\'s Electronics',
        'RadioShack', 'PC World', 'Maplin', 'Dixons Carphone', 'Carphone Warehouse',
        
        # Online Retailers
        'eBay', 'Alibaba', 'AliExpress', 'Etsy', 'Overstock', 'Wayfair', 'Zappos', 'ASOS',
        'Boohoo', 'Very', 'Shop Direct', 'Littlewoods', 'Studio', 'QVC', 'HSN',
        
        # Discount & Warehouse
        'Dollar General', 'Dollar Tree', 'Family Dollar', 'Big Lots', 'Ross Dress for Less',
        'Burlington', 'Marshalls', 'Sam\'s Club', 'BJ\'s Wholesale', 'Menards', 'Fleet Farm',
        
        # Specialty Retailers
        'Bed Bath & Beyond', 'Bath & Body Works', 'Victoria\'s Secret', 'Sephora', 'Ulta Beauty',
        'Sally Beauty', 'GameStop', 'Hot Topic', 'Spencer\'s', 'Claire\'s', 'Build-A-Bear',
        'Williams Sonoma', 'Pottery Barn', 'West Elm', 'Crate & Barrel', 'Restoration Hardware',
        
        # Grocery & Supermarkets
        'Kroger', 'Safeway', 'Albertsons', 'Publix', 'Wegmans', 'Whole Foods', 'Trader Joe\'s',
        'Aldi', 'Lidl', 'Stop & Shop', 'Giant', 'Food Lion', 'Winn-Dixie', 'H-E-B',
        
        # Pharmacies & Health
        'CVS', 'Walgreens', 'Rite Aid', 'Boots', 'Superdrug'
    ]
    
    # Select appropriate brand list based on industry
    if industry and 'automotive' in industry.lower():
        verified_brands = automotive_brands
        logging.info(f"Using automotive brand list for industry: {industry}")
    elif industry and any(keyword in industry.lower() for keyword in ['pharma', 'pharmaceutical', 'medicine', 'drug', 'biotech', 'healthcare']):
        verified_brands = pharma_brands
        logging.info(f"Using pharma brand list for industry: {industry}")
    elif industry and any(keyword in industry.lower() for keyword in ['beauty', 'cosmetic', 'makeup', 'skincare', 'cosmetics']):
        verified_brands = beauty_cosmetics_brands
        logging.info(f"Using beauty/cosmetics brand list for industry: {industry}")
    elif industry and any(keyword in industry.lower() for keyword in ['food', 'beverage', 'restaurant', 'dining', 'cuisine', 'cafe', 'coffee']):
        verified_brands = food_beverage_brands
        logging.info(f"Using food/beverage brand list for industry: {industry}")
    elif industry and any(keyword in industry.lower() for keyword in ['travel', 'tourism', 'vacation', 'trip', 'holiday', 'flight', 'hotel', 'booking']):
        verified_brands = travel_tourism_brands
        logging.info(f"Using travel/tourism brand list for industry: {industry}")
    elif industry and any(keyword in industry.lower() for keyword in ['wetsuit', 'swimming', 'surfing', 'diving', 'water sports']):
        verified_brands = sports_outdoor_brands
        logging.info(f"Using sports/outdoor brand list for industry: {industry}")
    elif industry and any(keyword in industry.lower() for keyword in ['mattress', 'furniture', 'bedroom', 'sleep', 'bed']):
        verified_brands = mattress_furniture_brands
        logging.info(f"Using mattress/furniture brand list for industry: {industry}")
    elif industry and any(keyword in industry.lower() for keyword in ['sports', 'outdoor']):
        verified_brands = sports_outdoor_brands
        logging.info(f"Using sports/outdoor brand list for industry: {industry}")
    elif industry and any(keyword in industry.lower() for keyword in ['retail', 'black friday', 'cyber monday', 'shopping', 'store', 'ecommerce']):
        verified_brands = retail_brands
        logging.info(f"Using retail brand list for industry: {industry}")
    elif industry and any(keyword in industry.lower() for keyword in ['education', 'training', 'learning', 'course', 'corporate training', 'professional development', 'elearning', 'edtech']):
        verified_brands = education_training_brands
        logging.info(f"Using education/training brand list for industry: {industry}")
    else:
        verified_brands = tech_brands
        logging.info(f"Using tech brand list for industry: {industry}")
    
    brands_found = []
    
    # PRIMARY: Look for exact matches from our verified list 
    for brand in verified_brands:
        # Use strict word boundaries to match whole words only
        pattern = r'\b' + re.escape(brand) + r'\b'
        if re.search(pattern, text, re.IGNORECASE):
            if brand not in brands_found:
                brands_found.append(brand)
    
    # SECONDARY: Dynamic brand extraction from response text using AI response parsing
    # DISABLED ONLY FOR PHARMA - retail now allows dynamic extraction to find product brands
    if not (industry and any(keyword in industry.lower() for keyword in ['pharma', 'pharmaceutical', 'medicine', 'drug', 'biotech', 'healthcare'])):
        dynamic_brands = extract_brands_from_response_text(text, industry)
        for brand in dynamic_brands:
            if brand not in brands_found:
                brands_found.append(brand)
    else:
        logging.info("Skipping dynamic brand extraction for pharma industry - using ONLY verified brands")
    
    # Industry-specific product patterns - but ONLY map to verified brands
    if industry and 'automotive' in industry.lower():
        product_patterns = {
            r'\b(?:Camry|Corolla|Prius|RAV4)\b': 'Toyota',
            r'\b(?:Civic|Accord|CR-V|Pilot)\b': 'Honda',
            r'\b(?:3 Series|5 Series|7 Series|X3|X5)\b': 'BMW',
            r'\b(?:C-Class|E-Class|S-Class|GLE|GLS)\b': 'Mercedes-Benz',
            r'\b(?:A4|A6|A8|Q5|Q7)\b': 'Audi',
            r'\b(?:Golf|Passat|Jetta|Tiguan)\b': 'Volkswagen',
            r'\b(?:F-150|Escape|Explorer|Mustang)\b': 'Ford',
            r'\b(?:Silverado|Malibu|Equinox|Tahoe)\b': 'Chevrolet',
            r'\b(?:Altima|Sentra|Rogue|Pathfinder)\b': 'Nissan',
            r'\b(?:Elantra|Sonata|Santa Fe|Tucson)\b': 'Hyundai',
            r'\b(?:Optima|Sorento|Sportage|Forte)\b': 'Kia',
            r'\b(?:CX-5|Mazda3|Mazda6|CX-9)\b': 'Mazda',
            r'\b(?:Outback|Forester|Impreza|Legacy)\b': 'Subaru',
            r'\b(?:Model S|Model 3|Model X|Model Y)\b': 'Tesla',
            r'\b(?:Swift|Baleno|Vitara|Dzire)\b': 'Maruti Suzuki',
            r'\b(?:Nexon|Tiago|Harrier|Safari)\b': 'Tata',
            r'\b(?:Scorpio|XUV|Bolero|Thar)\b': 'Mahindra'
        }
    else:
        # Sports/Outdoor product patterns
        if industry and any(keyword in industry.lower() for keyword in ['retail', 'sports', 'outdoor', 'wetsuit', 'swimming', 'surfing', 'diving']):
            product_patterns = {
                r'\b(?:Psycho|Epic|Heat|Hyperfreak)\b': 'O\'Neill',
                r'\b(?:Flashbomb|Dawn Patrol|E-Bomb)\b': 'Rip Curl',
                r'\b(?:Foil|Furnace|Absolute)\b': 'Billabong',
                r'\b(?:Syncro|Highline|Everyday Sessions)\b': 'Quiksilver',
                r'\b(?:R1|R2|R3|Yulex)\b': 'Patagonia',
                r'\b(?:Phoenix|Reactor|Method)\b': 'Body Glove',
                r'\b(?:Drylock|Infiniti|Comp)\b': 'Xcel',
                r'\b(?:Seven Seas|High Seas)\b': 'Vissla',
                r'\b(?:Advantage|Fusion)\b': 'Hurley',
                r'\b(?:Heavy Duty|Storm)\b': 'Dakine'
            }
        else:
            product_patterns = {
                r'\bROG\b': 'ASUS',
                r'\bThinkPad\b': 'Lenovo',
                r'\b(?:MacBook|iPhone|iPad|iMac)\b': 'Apple',
                r'\bSurface\b': 'Microsoft',
                r'\bGalaxy\b': 'Samsung',
                r'\bAlienware\b': 'Dell',
                r'\bGeForce\b': 'NVIDIA',
                r'\b(?:Radeon|Ryzen)\b': 'AMD',
                r'\bPredator\b': 'Acer',
                r'\bLegion\b': 'Lenovo',
                r'\b(?:Pavilion|Envy|Omen)\b': 'HP',
                r'\bZephyrus\b': 'ASUS',
                r'\bStrix\b': 'ASUS',
                r'\bPixel\b': 'Google',
            }
    
    for pattern, parent_brand in product_patterns.items():
        if re.search(pattern, text, re.IGNORECASE) and parent_brand not in brands_found:
            brands_found.append(parent_brand)
    
    # Count frequency for sorting
    brand_counts = {}
    for brand in brands_found:
        pattern = r'\b' + re.escape(brand) + r'\b'
        count = len(re.findall(pattern, text, re.IGNORECASE))
        brand_counts[brand] = count
    
    # Sort by frequency and return top brands
    sorted_brands = sorted(brand_counts.items(), key=lambda x: x[1], reverse=True)
    result_brands = [brand for brand, count in sorted_brands[:10]]
    
    logging.info(f"Extracted verified brands from text: {result_brands}")
    return result_brands

def extract_top_questions(text: str) -> List[str]:
    """Extract 5-6 relevant questions people commonly ask about the topic"""
    import re
    
    questions = []
    
    # Enhanced patterns for better question extraction
    question_patterns = [
        # Direct questions with question marks
        r'([A-Z][^?]{20,120}\?)',
        # What/How/Which/Why questions
        r'(What (?:are|is) (?:the (?:best|top|most popular|main|key)|some) [^.?]{10,80})',
        r'(How (?:to|do you|can I|does) [^.?]{10,80})',
        r'(Which [^.?]{10,80} (?:is|are) (?:better|best|recommended))',
        r'(Why (?:is|are|do|does|should) [^.?]{10,80})',
        r'(When (?:is|should|to|do you) [^.?]{10,80})',
        r'(Where (?:can I|do you|to) [^.?]{10,80})',
    ]
    
    # Extract questions using all patterns
    for pattern in question_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            question = match.strip()
            if not question.endswith('?'):
                question += '?'
            
            # Filter reasonable questions
            if (10 < len(question) < 120 and 
                question not in questions and
                not any(skip in question.lower() for skip in ['however', 'therefore', 'furthermore', 'additionally'])):
                questions.append(question)
    
    # Industry-specific question templates based on the topic
    if any(keyword in text.lower() for keyword in ['travel', 'trip', 'vacation', 'holiday', 'iceland', 'booking', 'flight', 'hotel']):
        common_questions = [
            "Which travel companies offer the best package deals?",
            "How do I find reliable travel agencies with good reviews?",
            "What should I look for when booking a complete vacation package?",
            "Which booking platforms are most trustworthy?",
            "How far in advance should I book flights and hotels?",
            "What are the hidden costs to watch out for when booking travel?"
        ]
    elif 'wetsuit' in text.lower() or any(keyword in text.lower() for keyword in ['surfing', 'diving', 'swimming', 'water sports']):
        common_questions = [
            "What thickness wetsuit do I need?",
            "Which wetsuit brands offer the best value?",
            "How should a wetsuit fit properly?",
            "What's the difference between spring suits and full suits?",
            "Which wetsuit is best for cold water surfing?",
            "How do I care for and maintain my wetsuit?"
        ]
    elif 'mattress' in text.lower() or any(keyword in text.lower() for keyword in ['bed', 'sleep', 'bedroom']):
        common_questions = [
            "Which mattress type is best for back pain?",
            "How do I choose the right mattress firmness?",
            "What's the difference between memory foam and latex?",
            "Which online mattress brands have the best sleep trials?",
            "How long do different types of mattresses last?",
            "Should I buy a mattress online or in-store?"
        ]
    elif 'automotive' in text.lower() or any(keyword in text.lower() for keyword in ['car', 'vehicle', 'driving']):
        common_questions = [
            "Which car brands are most reliable?",
            "What should I look for when buying a used car?",
            "How much should I budget for maintenance?",
            "Which cars have the best fuel efficiency?",
            "What are the safest car models?",
            "Should I buy or lease a new vehicle?"
        ]
    else:
        common_questions = [
            "What are the best options for beginners?",
            "How to choose the right product for your needs?", 
            "Which brands are most reliable and trusted?",
            "What factors should you consider when buying?",
            "How much should you expect to spend?",
            "What are the main differences between options?"
        ]
    
    # Add common questions if we don't have enough specific ones
    for common_q in common_questions:
        if len(questions) >= 6:
            break
        if common_q not in questions:
            questions.append(common_q)
    
    # Remove duplicates while preserving order
    unique_questions = []
    seen = set()
    for q in questions:
        q_lower = q.lower()
        if q_lower not in seen:
            unique_questions.append(q)
            seen.add(q_lower)
    
    return unique_questions[:6]

def generate_engine_specific_questions(search_term: str, engine_name: str, industry: str = None) -> List[str]:
    """Generate contextual questions that people would ask on each specific engine"""
    
    # Clean the search term
    clean_term = search_term.replace('best ', '').replace('top ', '').replace('good ', '')
    
    # Engine-specific question styles
    if engine_name.lower() == 'gemini':
        if 'restaurant' in search_term.lower() or (industry and 'food' in industry.lower()):
            questions = [
                f"What makes a great {clean_term}?",
                f"How do I find authentic {clean_term}?",
                f"What should I expect from {clean_term}?",
                f"Which {clean_term} have the best reviews?",
                f"What are the signature dishes at top {clean_term}?"
            ]
        elif 'car' in search_term.lower() or (industry and 'automotive' in industry.lower()):
            questions = [
                f"What are the key features to look for?",
                f"How reliable are different car brands?",
                f"What's the best value for money option?",
                f"Which cars have the lowest maintenance costs?",
                f"What safety ratings should I consider?"
            ]
        else:
            questions = [
                f"What are the key factors in choosing {clean_term}?",
                f"How do I evaluate different {clean_term} options?",
                f"What features matter most for {clean_term}?",
                f"Which {clean_term} offer the best value?",
                f"What should beginners know about {clean_term}?"
            ]
            
    elif engine_name.lower() == 'mistral':
        if 'restaurant' in search_term.lower() or (industry and 'food' in industry.lower()):
            questions = [
                f"Where can I find the best {clean_term}?",
                f"What's the price range for {clean_term}?",
                f"Do I need reservations for {clean_term}?",
                f"What are the most popular {clean_term}?",
                f"Which {clean_term} are worth trying?"
            ]
        elif 'car' in search_term.lower() or (industry and 'automotive' in industry.lower()):
            questions = [
                f"What's the typical price range?",
                f"Which dealerships offer the best deals?",
                f"What financing options are available?",
                f"How do I negotiate the best price?",
                f"What's included in the warranty?"
            ]
        else:
            questions = [
                f"Where can I find the best {clean_term}?",
                f"What's the typical cost for {clean_term}?",
                f"How do I compare different {clean_term}?",
                f"What are the most popular {clean_term} choices?",
                f"Which {clean_term} brands are most trusted?"
            ]
            
    elif engine_name.lower() == 'openai':
        if 'restaurant' in search_term.lower() or (industry and 'food' in industry.lower()):
            questions = [
                f"What makes {clean_term} special?",
                f"How do I choose the right {clean_term}?",
                f"What's the dining experience like?",
                f"Are there vegetarian options available?",
                f"What's the best time to visit?"
            ]
        elif 'car' in search_term.lower() or (industry and 'automotive' in industry.lower()):
            questions = [
                f"What are the pros and cons of each option?",
                f"How do they compare in terms of reliability?",
                f"What's the resale value like?",
                f"Which option is best for city driving?",
                f"What are the fuel efficiency ratings?"
            ]
        else:
            questions = [
                f"How do I get started with {clean_term}?",
                f"What are the benefits of {clean_term}?",
                f"How do different {clean_term} compare?",
                f"What should I avoid when choosing {clean_term}?",
                f"What are the latest trends in {clean_term}?"
            ]
            
    else:  # For other engines (anthropic, etc.)
        if 'restaurant' in search_term.lower() or (industry and 'food' in industry.lower()):
            questions = [
                f"What type of cuisine do they serve?",
                f"Is the atmosphere suitable for families?",
                f"How far in advance should I book?",
                f"What are the standout menu items?",
                f"Do they accommodate dietary restrictions?"
            ]
        elif 'car' in search_term.lower() or (industry and 'automotive' in industry.lower()):
            questions = [
                f"What are the maintenance requirements?",
                f"How does it perform in different conditions?",
                f"What technology features are included?",
                f"How spacious is the interior?",
                f"What are the environmental impacts?"
            ]
        else:
            questions = [
                f"What are the main advantages of {clean_term}?",
                f"How long does it typically last?",
                f"What support is available?",
                f"Are there any common issues to be aware of?",
                f"How does it compare to alternatives?"
            ]
    
    return questions[:5]  # Return top 5 questions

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

def extract_top_brands_by_engine(responses) -> Dict[str, List[Dict]]:
    """Extract top 5 brands mentioned by each AI chatbot from industry analysis responses"""
    engine_brands = {}
    
    for response in responses:
        engine = response.llm_engine if hasattr(response, 'llm_engine') else response.get('llm_engine', '')
        text = response.raw_response if hasattr(response, 'raw_response') else response.get('raw_response', '')
        
        if not engine or not text:
            continue
            
        # Extract all brands from this response
        brands = extract_industry_brands(text)
        
        if engine not in engine_brands:
            engine_brands[engine] = {}
            
        # Count brand mentions
        for brand in brands:
            if brand in engine_brands[engine]:
                engine_brands[engine][brand] += 1
            else:
                engine_brands[engine][brand] = 1
    
    # Get top 5 brands for each engine
    result = {}
    for engine, brand_counts in engine_brands.items():
        # Sort by mention count and get top 5
        sorted_brands = sorted(brand_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        result[engine] = [{'brand': brand, 'mentions': count} for brand, count in sorted_brands]
    
    return result
