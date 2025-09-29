#!/usr/bin/env python3
"""
Beauty & Cosmetics Data Collector - Groq Engine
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
TARGET_ENGINE = "groq"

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
    "Singapore"
]

def setup_groq_client():
    """Initialize Groq API client"""
    try:
        client = OpenAI(
            api_key=os.environ.get("GROQ_API_KEY"),
            base_url="https://api.groq.com/openai/v1"
        )
        logger.info("Groq client initialized successfully")
        return client
    except Exception as e:
        logger.error(f"Failed to setup Groq client: {e}")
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
    domain_pattern = r'(?:according to|from|via|source:|see|citing|reports)\s+([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
    domain_mentions = re.findall(domain_pattern, response_text, re.IGNORECASE)
    
    for domain in domain_mentions:
        domain = domain.lower().strip()
        if domain and '.' in domain:
            domains.add(domain)
    
    return list(domains)

def query_groq(client, question):
    """Query Groq API with a question"""
    try:
        prompt = f"""Please answer this question and include specific sources and citations where possible: {question}
        
        Please provide authoritative sources and website citations to support your answer."""
        
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800
        )
        
        if response.choices[0].message.content:
            logger.debug(f"Groq response length: {len(response.choices[0].message.content)}")
            return response.choices[0].message.content
        else:
            logger.warning("Empty response from Groq")
            return None
        
    except Exception as e:
        logger.error(f"Groq API error: {e}")
        return None

def collect_data_for_country(country, client):
    """Collect citation data for a specific country"""
    logger.info(f"🌍 Starting {TARGET_ENGINE} collection for {country}...")
    
    # Check if we already have a completed analysis for this country and engine
    existing_analysis = SourceAnalysis.query.filter_by(
        industry=TARGET_INDUSTRY,
        country=country,
        chatbot_engine=TARGET_ENGINE,
        status='completed'
    ).order_by(SourceAnalysis.analysis_date.desc()).first()
    
    if existing_analysis:
        logger.info(f"Found existing completed analysis for {country} from {existing_analysis.analysis_date}")
        return True
    
    # Find the most recent analysis that has questions for this country (preferably Gemini)
    analysis_with_questions = SourceAnalysis.query.join(
        IndustryQuestions, SourceAnalysis.id == IndustryQuestions.source_analysis_id
    ).filter(
        SourceAnalysis.industry == TARGET_INDUSTRY,
        SourceAnalysis.country == country
    ).order_by(SourceAnalysis.analysis_date.desc()).first()
    
    if not analysis_with_questions:
        logger.error(f"No analysis with questions found for {country}! Need to run question discovery first.")
        return False
    
    # Create new analysis for Groq engine
    analysis = SourceAnalysis(
        industry=TARGET_INDUSTRY,
        country=country,
        chatbot_engine=TARGET_ENGINE,
        analysis_date=date.today(),
        status='processing'
    )
    db.session.add(analysis)
    db.session.commit()
    
    logger.info(f"Created new {TARGET_ENGINE} analysis for {country}")
    
    # Get frequency-ranked questions from the reference analysis
    reference_questions = IndustryQuestions.query.filter_by(
        source_analysis_id=analysis_with_questions.id
    ).order_by(IndustryQuestions.question_rank.asc()).limit(5).all()  # Reduced for speed
    
    if not reference_questions:
        logger.error(f"No questions found for {country}! Need to run question discovery first.")
        return False
    
    # Create questions for our new analysis
    questions = []
    for ref_q in reference_questions:
        question = IndustryQuestions(
            source_analysis_id=analysis.id,
            question_text=ref_q.question_text,
            question_rank=ref_q.question_rank,
            discovery_method=f'copied_from_analysis_{analysis_with_questions.id}',
            discovery_date=analysis.analysis_date
        )
        db.session.add(question)
        questions.append(question)
    
    db.session.commit()
    logger.info(f"Processing {len(questions)} questions (reduced for speed)...")
    
    all_citations = []
    questions_processed = 0
    
    for question in questions:
        questions_processed += 1
        question_text = question.question_text
        logger.info(f"Question {questions_processed}/{len(questions)}: {question_text[:50]}...")
        
        # Query Groq
        response = query_groq(client, question_text)
        
        if response:
            domains = extract_domains_from_response(response)
            logger.info(f"  Found domains: {domains}")
            
            # Store citations
            for domain in domains:
                citation = SourceCitations(
                    source_analysis_id=analysis.id,
                    question_id=question.id,
                    domain_name=domain,
                    context_snippet=response[:2000]  # Truncate for storage
                )
                db.session.add(citation)
                all_citations.append(domain)
        
        # Save progress periodically
        if questions_processed % 2 == 0:
            db.session.commit()
            logger.info(f"  Saved progress after {questions_processed} questions")
        
        # Brief pause between questions
        time.sleep(1)
    
    # Calculate domain statistics
    if all_citations:
        domain_counts = Counter(all_citations)
        total_citations = len(all_citations)
        
        # Clear existing stats
        SourceDomainStats.query.filter_by(source_analysis_id=analysis.id).delete()
        
        # Store new stats
        for domain, count in domain_counts.most_common(20):  # Top 20 domains
            percentage = (count / total_citations) * 100
            
            stat = SourceDomainStats(
                source_analysis_id=analysis.id,
                domain_name=domain,
                citation_count=count,
                percentage=percentage,
                analysis_date=analysis.analysis_date
            )
            db.session.add(stat)
    
    # Update analysis
    analysis.total_questions_analyzed = len(questions)
    # Count questions that have citations in the database
    questions_with_sources = 0
    for question in questions:
        has_citations = SourceCitations.query.filter_by(source_analysis_id=analysis.id, question_id=question.id).count() > 0
        if has_citations:
            questions_with_sources += 1
    
    analysis.questions_with_sources = questions_with_sources
    analysis.total_sources_found = len(all_citations)
    analysis.unique_domains = len(set(all_citations)) if all_citations else 0
    analysis.status = 'completed'
    analysis.completed_at = datetime.utcnow()
    
    db.session.commit()
    
    logger.info(f"✅ {country} collection complete!")
    logger.info(f"  Total questions processed: {len(questions)}")
    logger.info(f"  Total source citations: {len(all_citations)}")
    logger.info(f"  Unique domains found: {len(set(all_citations))}")
    
    # Show top domains
    if all_citations:
        domain_counts = Counter(all_citations)
        total = len(all_citations)
        for domain, count in domain_counts.most_common(5):
            percentage = (count / total) * 100
            logger.info(f"  {domain}: {percentage:.1f}% ({count}/{total})")
    
    return True

def main():
    """Main collection process"""
    logger.info("=" * 80)
    logger.info(f"BEAUTY & COSMETICS DATA COLLECTOR - Groq Engine")
    logger.info(f"Processing {len(COUNTRIES)} countries")
    logger.info(f"Started at: {datetime.now()}")
    logger.info("=" * 80)
    
    # Setup client
    client = setup_groq_client()
    if not client:
        logger.error("Failed to initialize Groq client")
        return 1
    
    with app.app_context():
        success_count = 0
        
        for i, country in enumerate(COUNTRIES, 1):
            logger.info(f"\n[{i}/{len(COUNTRIES)}] Processing {country}...")
            
            if collect_data_for_country(country, client):
                success_count += 1
            
            # Brief pause between countries
            time.sleep(2)
        
        logger.info("=" * 80)
        logger.info(f"COLLECTION SUMMARY: {success_count}/{len(COUNTRIES)} countries successful")
        logger.info(f"Success rate: {(success_count/len(COUNTRIES))*100:.1f}%")
        
        if success_count == len(COUNTRIES):
            logger.info("🎉 All countries completed successfully!")
            return 0
        elif success_count > 0:
            logger.warning("⚠️  Some countries failed, but data was collected")
            return 0
        else:
            logger.error("💀 All countries failed!")
            return 1

if __name__ == "__main__":
    exit(main())