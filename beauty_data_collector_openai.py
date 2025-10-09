#!/usr/bin/env python3
"""
Beauty & Cosmetics Data Collector - OpenAI (ChatGPT) Engine
Collects real citation data using frequency-ranked beauty questions for all countries
"""

import os
import re
import json
import time
import logging
import hashlib
from datetime import datetime, date
from collections import Counter
from openai import OpenAI
from app import app, db
from models import SourceAnalysis, SourceDomainStats, IndustryQuestions, SourceCitations

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
TARGET_INDUSTRY = "Beauty & Cosmetics"
TARGET_ENGINE = "openai"

# Countries to process
COUNTRIES = [
    "United States",
    "United Kingdom", 
    "Canada",
    "Australia",
    "Germany",
    "France",
    "Japan",
    "India", 
    "Brazil",
    "Singapore",
    "Ireland"
]

def setup_openai_client():
    """Initialize OpenAI API client"""
    try:
        client = OpenAI(
            api_key=os.environ.get("OPENAI_API_KEY")
        )
        logger.info("OpenAI client initialized successfully")
        return client
    except Exception as e:
        logger.error(f"Failed to setup OpenAI client: {e}")
        return None

def extract_domains_from_response(response_text):
    """Extract domain names from AI response text"""
    domains = set()
    
    # Pattern to match URLs
    url_pattern = r'https?://(?:www\.)?([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
    urls = re.findall(url_pattern, response_text)
    
    for url in urls:
        domain = url.lower().strip()
        if domain and '.' in domain:
            domains.add(domain)
    
    # Look for domain mentions without full URLs
    domain_pattern = r'(?:according to|from|via|source:|see|citing|reports|per)\s+([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
    domain_mentions = re.findall(domain_pattern, response_text, re.IGNORECASE)
    
    for domain in domain_mentions:
        domain = domain.lower().strip()
        if domain and '.' in domain:
            domains.add(domain)
    
    # Enhanced: Look for bracketed domains [domain.com]
    bracket_pattern = r'\[([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})\]'
    bracket_domains = re.findall(bracket_pattern, response_text)
    
    for domain in bracket_domains:
        domain = domain.lower().strip()
        if domain and '.' in domain:
            domains.add(domain)
    
    return list(domains)

def query_openai(client, question):
    """Query OpenAI ChatGPT API with a question"""
    try:
        prompt = f"""Answer this beauty & cosmetics industry question with specific website citations and sources.

Question: {question}

IMPORTANT: Include authoritative website URLs/domains in your answer. Use format:
- According to [domain.com]
- Source: https://[domain.com]
- Via [domain.com] reports

Provide real beauty industry sources when available."""
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1000,
            temperature=0.7
        )
        
        if response.choices[0].message.content:
            logger.debug(f"OpenAI response length: {len(response.choices[0].message.content)}")
            return response.choices[0].message.content
        return None
        
    except Exception as e:
        logger.error(f"OpenAI API error: {e}")
        return None

def collect_data_for_country(country, client):
    """Collect citation data for a specific country"""
    logger.info(f"🌍 Starting {TARGET_ENGINE} collection for {country}...")
    
    # Check if we already have a completed analysis for this country and engine
    completed_analysis = SourceAnalysis.query.filter_by(
        industry=TARGET_INDUSTRY,
        country=country,
        chatbot_engine=TARGET_ENGINE,
        status='completed'
    ).order_by(SourceAnalysis.analysis_date.desc()).first()
    
    if completed_analysis and completed_analysis.analysis_date >= date(2025, 9, 27):
        logger.info(f"Found recent completed analysis for {country} from {completed_analysis.analysis_date}")
        return True
    
    # Find the most recent analysis that has questions for this country (any engine)
    analysis_with_questions = SourceAnalysis.query.join(
        IndustryQuestions, SourceAnalysis.id == IndustryQuestions.source_analysis_id
    ).filter(
        SourceAnalysis.industry == TARGET_INDUSTRY,
        SourceAnalysis.country == country
    ).order_by(SourceAnalysis.analysis_date.desc()).first()
    
    if not analysis_with_questions:
        logger.error(f"No analysis with questions found for {country}! Need to run question discovery first.")
        return False
    
    # Create new analysis for today
    analysis = SourceAnalysis(
        industry=TARGET_INDUSTRY,
        country=country,
        chatbot_engine=TARGET_ENGINE,
        analysis_date=date.today(),
        status='processing',
        questions_analyzed=0,
        sources_found=0
    )
    db.session.add(analysis)
    db.session.commit()
    logger.info(f"Created analysis record {analysis.id} for {country}")
    
    # Get top 10 questions for this country
    questions = IndustryQuestions.query.filter_by(
        source_analysis_id=analysis_with_questions.id
    ).order_by(IndustryQuestions.engagement_score.desc()).limit(10).all()
    
    if not questions:
        logger.error(f"No questions found for {country}!")
        analysis.status = 'failed'
        db.session.commit()
        return False
    
    # Copy questions to new analysis
    for q in questions:
        new_question = IndustryQuestions(
            source_analysis_id=analysis.id,
            question_text=q.question_text,
            question_category=q.question_category,
            engagement_score=q.engagement_score
        )
        db.session.add(new_question)
    db.session.commit()
    logger.info(f"Copied {len(questions)} questions for {country}")
    
    # Process each question
    domain_counter = Counter()
    all_citations = []
    
    for idx, question_obj in enumerate(questions, 1):
        question_text = question_obj.question_text
        logger.info(f"  [{idx}/{len(questions)}] Processing: {question_text[:80]}...")
        
        # Query OpenAI
        response_text = query_openai(client, question_text)
        
        if not response_text:
            logger.warning(f"  No response for question {idx}")
            time.sleep(1)
            continue
        
        # Extract domains
        domains = extract_domains_from_response(response_text)
        logger.info(f"  ✓ Found {len(domains)} domains: {', '.join(domains[:5])}")
        
        # Store citation
        citation = SourceCitations(
            source_analysis_id=analysis.id,
            question_text=question_text,
            response_text=response_text,
            domains_found=json.dumps(domains),
            citation_count=len(domains)
        )
        db.session.add(citation)
        
        # Update counters
        for domain in domains:
            domain_counter[domain] += 1
        all_citations.append(citation)
        
        # Rate limiting
        time.sleep(2)
    
    db.session.commit()
    logger.info(f"💾 Stored {len(all_citations)} citations for {country}")
    
    # Create domain stats
    for domain, count in domain_counter.items():
        domain_stat = SourceDomainStats(
            source_analysis_id=analysis.id,
            domain=domain,
            mention_count=count,
            citation_percentage=round((count / len(questions)) * 100, 2) if questions else 0
        )
        db.session.add(domain_stat)
    
    # Update analysis summary
    analysis.questions_analyzed = len(questions)
    analysis.sources_found = len(domain_counter)
    analysis.status = 'completed'
    db.session.commit()
    
    logger.info(f"✅ {country} complete! {len(questions)} questions, {len(domain_counter)} unique domains")
    logger.info(f"Top domains: {', '.join([f'{d}({c})' for d, c in domain_counter.most_common(5)])}")
    
    return True

def run_collection():
    """Main collection runner"""
    logger.info("=" * 80)
    logger.info(f"STARTING {TARGET_ENGINE.upper()} DATA COLLECTION FOR {TARGET_INDUSTRY}")
    logger.info(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 80)
    
    # Initialize client
    client = setup_openai_client()
    if not client:
        logger.error("Failed to initialize OpenAI client. Exiting.")
        return
    
    # Process each country
    success_count = 0
    for idx, country in enumerate(COUNTRIES, 1):
        logger.info(f"\n{'=' * 60}")
        logger.info(f"COUNTRY {idx}/{len(COUNTRIES)}: {country}")
        logger.info(f"{'=' * 60}")
        
        try:
            success = collect_data_for_country(country, client)
            if success:
                success_count += 1
                logger.info(f"✓ {country} completed successfully")
            else:
                logger.warning(f"✗ {country} failed")
        except Exception as e:
            logger.error(f"✗ {country} failed with error: {e}")
        
        # Delay between countries
        if idx < len(COUNTRIES):
            logger.info(f"Waiting 5 seconds before next country...")
            time.sleep(5)
    
    # Final summary
    logger.info("\n" + "=" * 80)
    logger.info("COLLECTION COMPLETE")
    logger.info(f"Successful: {success_count}/{len(COUNTRIES)} countries")
    logger.info(f"Failed: {len(COUNTRIES) - success_count}/{len(COUNTRIES)} countries")
    logger.info("=" * 80)

if __name__ == "__main__":
    with app.app_context():
        run_collection()
