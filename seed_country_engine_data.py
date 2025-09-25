#!/usr/bin/env python3
"""
Seed country and engine specific data for Source Analysis Dashboard
Creates data for different country/engine combinations
"""

from datetime import datetime, timedelta
import random
import hashlib
from app import app, db
from models import SourceAnalysis, IndustryQuestions, SourceCitations, SourceDomainStats

# Countries and engines to populate
COUNTRIES = ['United Kingdom', 'Canada', 'Australia', 'Germany', 'Japan']
ENGINES = ['groq']  # Add Groq data since we already have Gemini

# Sample industries for quick testing
TEST_INDUSTRIES = ['Technology', 'Healthcare', 'Finance & Banking']

def create_engine_data_for_existing_industries():
    """Create Groq engine data for existing industries"""
    print("Creating Groq engine data for existing industries...")
    
    # Get all existing gemini analyses for US
    gemini_analyses = SourceAnalysis.query.filter_by(
        country='United States',
        chatbot_engine='gemini'
    ).all()
    
    for gemini_analysis in gemini_analyses:
        # Create corresponding Groq analysis
        groq_analysis = SourceAnalysis.query.filter_by(
            industry=gemini_analysis.industry,
            country='United States',
            chatbot_engine='groq',
            analysis_date=gemini_analysis.analysis_date
        ).first()
        
        if not groq_analysis:
            groq_analysis = SourceAnalysis(
                industry=gemini_analysis.industry,
                country='United States',
                analysis_date=gemini_analysis.analysis_date,
                chatbot_engine='groq',
                total_questions_analyzed=100,
                total_sources_found=random.randint(320, 480),  # Slightly different range
                unique_domains=random.randint(8, 12),
                status='completed'
            )
            db.session.add(groq_analysis)
            db.session.commit()
            
            # Copy questions with slight variations
            gemini_questions = IndustryQuestions.query.filter_by(
                source_analysis_id=gemini_analysis.id
            ).all()
            
            for q in gemini_questions:
                # Create Groq version with slight text variation
                groq_text = q.question_text.replace("best", "top").replace("guide", "advice")
                groq_hash = hashlib.sha256(groq_text.encode('utf-8')).hexdigest()[:64]
                
                groq_question = IndustryQuestions(
                    source_analysis_id=groq_analysis.id,
                    question_text=groq_text,
                    question_hash=groq_hash,
                    question_rank=q.question_rank,
                    sources_in_response=random.randint(1, 5)  # Different source counts
                )
                db.session.add(groq_question)
            
            # Copy domain stats with variations
            gemini_domains = SourceDomainStats.query.filter_by(
                source_analysis_id=gemini_analysis.id
            ).all()
            
            for domain_stat in gemini_domains:
                # Vary percentages slightly for Groq
                variation = random.uniform(0.7, 1.3)
                new_percentage = min(domain_stat.percentage * variation, 25.0)  # Cap at 25%
                
                groq_domain = SourceDomainStats(
                    source_analysis_id=groq_analysis.id,
                    domain_name=domain_stat.domain_name,
                    citation_count=int(new_percentage * 12),
                    percentage=round(new_percentage, 1),
                    analysis_date=domain_stat.analysis_date
                )
                db.session.add(groq_domain)
            
            db.session.commit()
            print(f"  ✓ Created Groq data for {gemini_analysis.industry}")

def create_country_data_for_key_industries():
    """Create country-specific data for key industries"""
    print("Creating country-specific data...")
    
    # Country-specific domain variations
    COUNTRY_DOMAINS = {
        'United Kingdom': {
            'Technology': {'bbc.co.uk': 18, 'gov.uk': 15, 'stackoverflow.com': 12, 'github.com': 10},
            'Healthcare': {'nhs.uk': 22, 'bbc.co.uk': 16, 'bmj.com': 14, 'healthline.com': 12},
            'Finance & Banking': {'fca.org.uk': 20, 'bankofengland.co.uk': 18, 'moneysavingexpert.com': 15, 'gov.uk': 12}
        },
        'Canada': {
            'Technology': {'cbc.ca': 17, 'gc.ca': 14, 'stackoverflow.com': 13, 'github.com': 11},
            'Healthcare': {'canada.ca': 21, 'healthcanada.gc.ca': 18, 'cbc.ca': 15, 'healthline.com': 10},
            'Finance & Banking': {'bankofcanada.ca': 19, 'canada.ca': 16, 'cbc.ca': 13, 'investopedia.com': 11}
        },
        'Australia': {
            'Technology': {'abc.net.au': 16, 'gov.au': 14, 'stackoverflow.com': 13, 'github.com': 12},
            'Healthcare': {'health.gov.au': 20, 'abc.net.au': 17, 'healthdirect.gov.au': 15, 'healthline.com': 11},
            'Finance & Banking': {'rba.gov.au': 18, 'asic.gov.au': 16, 'abc.net.au': 14, 'investopedia.com': 12}
        }
    }
    
    for country in ['United Kingdom', 'Canada', 'Australia']:
        for industry in TEST_INDUSTRIES:
            for engine in ['gemini', 'groq']:
                # Check if data already exists
                existing = SourceAnalysis.query.filter_by(
                    industry=industry,
                    country=country,
                    chatbot_engine=engine,
                    analysis_date=datetime.utcnow().date()
                ).first()
                
                if not existing:
                    # Create analysis
                    analysis = SourceAnalysis(
                        industry=industry,
                        country=country,
                        analysis_date=datetime.utcnow().date(),
                        chatbot_engine=engine,
                        total_questions_analyzed=100,
                        total_sources_found=random.randint(300, 500),
                        unique_domains=len(COUNTRY_DOMAINS.get(country, {}).get(industry, {})),
                        status='completed'
                    )
                    db.session.add(analysis)
                    db.session.commit()
                    
                    # Add sample questions (20 for quick testing)
                    for i in range(1, 21):
                        question_text = f"{country}-specific {industry.lower()} question {i}"
                        question_hash = hashlib.sha256(question_text.encode('utf-8')).hexdigest()[:64]
                        
                        question = IndustryQuestions(
                            source_analysis_id=analysis.id,
                            question_text=question_text,
                            question_hash=question_hash,
                            question_rank=i,
                            sources_in_response=random.randint(2, 5)
                        )
                        db.session.add(question)
                    
                    # Add domain statistics
                    country_domains = COUNTRY_DOMAINS.get(country, {}).get(industry, {})
                    for domain, percentage in country_domains.items():
                        domain_stat = SourceDomainStats(
                            source_analysis_id=analysis.id,
                            domain_name=domain,
                            citation_count=int(percentage * 8),
                            percentage=percentage,
                            analysis_date=datetime.utcnow().date()
                        )
                        db.session.add(domain_stat)
                    
                    db.session.commit()
                    print(f"  ✓ Created {country} - {industry} - {engine}")

def main():
    """Main seeding function"""
    print("Creating Country and Engine Specific Data...")
    print("=" * 50)
    
    with app.app_context():
        # First add Groq data for existing US industries
        create_engine_data_for_existing_industries()
        
        # Then add country-specific data for key industries
        create_country_data_for_key_industries()
        
        print("=" * 50)
        print("Country and engine data seeding completed!")

if __name__ == "__main__":
    main()