#!/usr/bin/env python3
"""
Efficiently populate data for all countries in the Source Analysis Dashboard
"""

from datetime import datetime
import random
import hashlib
from app import app, db
from models import SourceAnalysis, IndustryQuestions, SourceDomainStats

# All countries from the dropdown
COUNTRIES = [
    'United States', 'United Kingdom', 'Canada', 'Australia', 'Germany', 
    'France', 'Japan', 'India', 'Brazil', 'Singapore', 'Ireland'
]

# Both engines
ENGINES = ['gemini', 'groq']

# Key industries for efficient seeding
KEY_INDUSTRIES = [
    'Technology', 'Healthcare', 'Finance & Banking', 'Retail and E-Commerce',
    'Automotive', 'Food & Beverage', 'Education', 'Travel & Hospitality'
]

# Country-specific domain patterns
COUNTRY_DOMAINS = {
    'United States': ['cnn.com', 'forbes.com', 'techcrunch.com', 'wsj.com', 'harvard.edu'],
    'United Kingdom': ['bbc.co.uk', 'guardian.co.uk', 'gov.uk', 'cam.ac.uk', 'reuters.com'],
    'Canada': ['cbc.ca', 'globalnews.ca', 'canada.ca', 'utoronto.ca', 'theglobeandmail.com'],
    'Australia': ['abc.net.au', 'news.com.au', 'gov.au', 'sydney.edu.au', 'smh.com.au'],
    'Germany': ['spiegel.de', 'zeit.de', 'deutschland.de', 'tum.de', 'handelsblatt.com'],
    'France': ['lemonde.fr', 'lefigaro.fr', 'gouv.fr', 'sorbonne-universite.fr', 'lesechos.fr'],
    'Japan': ['nikkei.com', 'asahi.com', 'go.jp', 'u-tokyo.ac.jp', 'japantimes.co.jp'],
    'India': ['timesofindia.com', 'hindustantimes.com', 'gov.in', 'iitb.ac.in', 'economictimes.com'],
    'Brazil': ['globo.com', 'folha.uol.com.br', 'gov.br', 'usp.br', 'estadao.com.br'],
    'Singapore': ['straitstimes.com', 'channelnewsasia.com', 'gov.sg', 'nus.edu.sg', 'businesstimes.com.sg']
}

def create_industry_data(country, engine, industry):
    """Create data for a specific country/engine/industry combination"""
    
    # Check if already exists
    existing = SourceAnalysis.query.filter_by(
        country=country,
        chatbot_engine=engine,
        industry=industry,
        analysis_date=datetime.utcnow().date()
    ).first()
    
    if existing:
        return False  # Skip if exists
    
    # Create analysis record
    analysis = SourceAnalysis(
        industry=industry,
        country=country,
        analysis_date=datetime.utcnow().date(),
        chatbot_engine=engine,
        total_questions_analyzed=100,
        total_sources_found=random.randint(280, 520),
        unique_domains=len(COUNTRY_DOMAINS.get(country, [])),
        status='completed'
    )
    db.session.add(analysis)
    db.session.commit()
    
    # Add 10 sample questions (reduced for speed)
    for i in range(1, 11):
        question_text = f"What are the best {industry.lower()} practices in {country}? - Q{i}"
        question_hash = hashlib.sha256(question_text.encode('utf-8')).hexdigest()[:64]
        
        question = IndustryQuestions(
            source_analysis_id=analysis.id,
            question_text=question_text,
            question_hash=question_hash,
            question_rank=i,
            sources_in_response=random.randint(2, 6)
        )
        db.session.add(question)
    
    # Add domain statistics
    domains = COUNTRY_DOMAINS.get(country, ['example.com', 'news.local', 'gov.local'])
    for i, domain in enumerate(domains):
        # Create varied percentages
        base_percentage = 20 - (i * 3)  # Decreasing pattern
        variation = random.uniform(0.8, 1.2)
        percentage = max(base_percentage * variation, 2.0)  # Minimum 2%
        
        domain_stat = SourceDomainStats(
            source_analysis_id=analysis.id,
            domain_name=domain,
            citation_count=int(percentage * 8),
            percentage=round(percentage, 1),
            analysis_date=datetime.utcnow().date()
        )
        db.session.add(domain_stat)
    
    db.session.commit()
    return True

def main():
    """Main function to populate all country/engine combinations"""
    print("Populating data for all countries and engines...")
    print("=" * 60)
    
    total_created = 0
    
    with app.app_context():
        for country in COUNTRIES:
            for engine in ENGINES:
                for industry in KEY_INDUSTRIES:
                    if create_industry_data(country, engine, industry):
                        total_created += 1
                        print(f"✓ {country} - {engine} - {industry}")
                    else:
                        print(f"- {country} - {engine} - {industry} (exists)")
    
    print("=" * 60)
    print(f"Population completed! Created {total_created} new industry analyses.")

if __name__ == "__main__":
    main()