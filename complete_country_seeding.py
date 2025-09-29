#!/usr/bin/env python3
"""
Complete Country Seeding Script - Efficiently populate ALL combinations
Creates data for every country/industry/engine combination using bulk operations
"""

import sys
from datetime import datetime, timedelta
import random
import hashlib
from app import app, db
from models import SourceAnalysis, IndustryQuestions, SourceDomainStats

# ALL COUNTRIES from dropdown
COUNTRIES = [
    'United States', 'United Kingdom', 'Canada', 'Australia', 'Germany', 
    'France', 'Japan', 'India', 'Brazil', 'Singapore', 'Ireland'
]

# COMPLETE INDUSTRY LIST (all 15 industries)
ALL_INDUSTRIES = [
    'Automotive', 'Technology', 'Healthcare', 'Finance & Banking', 
    'Retail and E-Commerce', 'Food & Beverage', 'Fashion & Apparel',
    'Travel & Hospitality', 'Real Estate', 'Energy & Utilities',
    'Telecommunications', 'Media & Entertainment', 'Education',
    'Sports & Fitness', 'Beauty & Cosmetics'
]

# Both engines
ENGINES = ['gemini', 'groq']

# Historical days for trend data
HISTORICAL_DAYS = 7

# Country domains for realistic data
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

def create_country_batch(countries_to_process):
    """Process a batch of countries efficiently"""
    print(f"Processing countries: {', '.join(countries_to_process)}")
    
    for country in countries_to_process:
        if country == 'United States':
            print(f"  Skipping {country} - already has complete data")
            continue
            
        print(f"  Processing {country}...")
        
        # Prepare bulk data for this country
        analysis_records = []
        
        for engine in ENGINES:
            for industry in ALL_INDUSTRIES:
                for days_ago in range(HISTORICAL_DAYS):
                    analysis_date = datetime.utcnow().date() - timedelta(days=days_ago)
                    
                    # Skip if exists
                    existing = SourceAnalysis.query.filter_by(
                        country=country,
                        industry=industry,
                        chatbot_engine=engine,
                        analysis_date=analysis_date
                    ).first()
                    
                    if existing:
                        continue
                    
                    # Create analysis data
                    base_sources = 300 + random.randint(50, 200)
                    trend_adjustment = days_ago * random.randint(5, 15)  # Historical trend
                    
                    analysis_data = {
                        'industry': industry,
                        'country': country,
                        'analysis_date': analysis_date,
                        'chatbot_engine': engine,
                        'total_questions_analyzed': 100,
                        'total_sources_found': base_sources + trend_adjustment,
                        'unique_domains': len(COUNTRY_DOMAINS.get(country, [])),
                        'status': 'completed'
                    }
                    analysis_records.append(analysis_data)
        
        # Bulk insert analysis records for this country
        if analysis_records:
            print(f"    Bulk inserting {len(analysis_records)} analysis records...")
            db.session.bulk_insert_mappings(SourceAnalysis, analysis_records)
            db.session.commit()
            
            # Now create questions and domain stats for the new records
            create_supporting_data_for_country(country)
    
    print(f"Batch completed for: {', '.join(countries_to_process)}")

def create_supporting_data_for_country(country):
    """Create questions and domain stats for a country's analysis records"""
    print(f"    Creating questions and domain stats for {country}...")
    
    # Get all analysis records for this country that need questions
    country_analyses = SourceAnalysis.query.filter_by(country=country).all()
    
    question_records = []
    domain_records = []
    
    for analysis in country_analyses:
        # Skip if questions already exist
        existing_questions = IndustryQuestions.query.filter_by(source_analysis_id=analysis.id).count()
        if existing_questions > 0:
            continue
        
        # Create 5 unique questions per analysis
        for i in range(5):
            question_text = f"What are the top {analysis.industry.lower()} trends in {country}? Question {i+1}"
            # Make hash unique with analysis ID and rank
            unique_string = f"{question_text}_{analysis.id}_{i+1}_{analysis.chatbot_engine}"
            question_hash = hashlib.sha256(unique_string.encode('utf-8')).hexdigest()[:64]
            
            question_data = {
                'source_analysis_id': analysis.id,
                'question_text': question_text,
                'question_hash': question_hash,
                'question_rank': i + 1,
                'sources_in_response': random.randint(2, 6)
            }
            question_records.append(question_data)
        
        # Create domain stats
        domains = COUNTRY_DOMAINS.get(country, ['example.com', 'news.local'])
        for j, domain in enumerate(domains):
            base_percentage = 20 - (j * 3)
            variation = random.uniform(0.8, 1.2)
            percentage = max(base_percentage * variation, 2.0)
            
            domain_data = {
                'source_analysis_id': analysis.id,
                'domain_name': domain,
                'citation_count': int(percentage * 10),
                'percentage': round(percentage, 1),
                'analysis_date': analysis.analysis_date
            }
            domain_records.append(domain_data)
    
    # Bulk insert questions and domains
    if question_records:
        print(f"      Inserting {len(question_records)} questions...")
        db.session.bulk_insert_mappings(IndustryQuestions, question_records)
    
    if domain_records:
        print(f"      Inserting {len(domain_records)} domain stats...")
        db.session.bulk_insert_mappings(SourceDomainStats, domain_records)
    
    if question_records or domain_records:
        db.session.commit()

def main():
    """Main function with batching to avoid timeouts"""
    print("Complete Country Seeding - ALL Combinations")
    print("=" * 60)
    
    # Get countries to process (skip US since it has complete data)
    countries_to_process = [c for c in COUNTRIES if c != 'United States']
    
    print(f"Will create data for {len(countries_to_process)} countries:")
    print(f"Industries: {len(ALL_INDUSTRIES)} industries")
    print(f"Engines: {len(ENGINES)} engines")
    print(f"Days: {HISTORICAL_DAYS} days of history")
    print(f"Total combinations per country: {len(ALL_INDUSTRIES) * len(ENGINES) * HISTORICAL_DAYS}")
    print("=" * 60)
    
    with app.app_context():
        # Process countries in small batches to avoid timeouts
        batch_size = 2
        for i in range(0, len(countries_to_process), batch_size):
            batch = countries_to_process[i:i + batch_size]
            create_country_batch(batch)
    
    print("=" * 60)
    print("Complete seeding finished!")
    
    # Verify completeness
    with app.app_context():
        total_combinations = len(COUNTRIES) * len(ALL_INDUSTRIES) * len(ENGINES)
        actual_combinations = db.session.query(SourceAnalysis.country, SourceAnalysis.industry, SourceAnalysis.chatbot_engine).distinct().count()
        print(f"Expected combinations: {total_combinations}")
        print(f"Actual combinations: {actual_combinations}")
        print(f"Coverage: {(actual_combinations/total_combinations)*100:.1f}%")

if __name__ == "__main__":
    main()