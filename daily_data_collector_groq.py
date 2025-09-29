#!/usr/bin/env python3
"""
Daily Data Collector for Groq - Technology + United States

Collects real citation data from Groq Llama for Technology industry questions
in the United States market. Runs daily to build authentic trends.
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
from models import SourceAnalysis, SourceDomainStats, IndustryQuestions

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration for focused data collection
TARGET_INDUSTRY = "Technology"
TARGET_COUNTRY = "United States"
TARGET_ENGINE = "groq"

# Initialize Groq client
try:
    groq_client = OpenAI(
        api_key=os.environ.get("GROQ_API_KEY"),
        base_url="https://api.groq.com/openai/v1"
    )
    logger.info("Groq client initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Groq client: {e}")
    exit(1)

def extract_citations_from_response(response_text):
    """Extract website citations from Groq response"""
    citations = []
    
    # Common citation patterns for various formats
    patterns = [
        r'https?://[^\s\)]+',  # Direct URLs
        r'www\.[^\s\)]+',      # www URLs without protocol
        r'\b[a-zA-Z0-9.-]+\.(com|org|net|edu|gov|io)\b',  # Domain names
        r'according to ([^,\n]+\.(?:com|org|net|edu|gov|io))',  # "according to domain.com"
        r'source: ([^,\n]+\.(?:com|org|net|edu|gov|io))',       # "source: domain.com"
        r'\(([^)]+\.(?:com|org|net|edu|gov|io))\)',             # Citations in parentheses
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, response_text, re.IGNORECASE)
        for match in matches:
            if isinstance(match, tuple):
                match = match[0]  # For grouped patterns
            
            # Clean up the citation
            citation = match.strip().lower()
            citation = re.sub(r'^https?://', '', citation)
            citation = re.sub(r'^www\.', '', citation)
            citation = citation.split('/')[0]  # Get just domain
            
            if citation and '.' in citation:
                citations.append(citation)
    
    # Remove duplicates while preserving order
    seen = set()
    unique_citations = []
    for citation in citations:
        if citation not in seen:
            seen.add(citation)
            unique_citations.append(citation)
    
    return unique_citations

def query_groq(question):
    """Query Groq Llama and return response"""
    try:
        prompt = f"""Please answer this question and include specific sources and citations where possible: {question}
        
        Please provide authoritative sources and website citations to support your answer."""
        
        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800
        )
        
        if response.choices[0].message.content:
            logger.debug(f"Groq response length: {len(response.choices[0].message.content)}")
            return response.choices[0].message.content
        else:
            logger.warning("Empty response from Groq")
            return ""
            
    except Exception as e:
        logger.error(f"Groq API error: {e}")
        return ""

def create_questions_for_analysis(analysis):
    """Create questions for an analysis that doesn't have questions yet"""
    from real_question_discovery import discover_questions_for_country
    
    try:
        logger.info(f"Creating questions for analysis {analysis.id} - {analysis.industry} in {analysis.country}")
        
        # Get frequency-ranked questions for this country
        questions_data = discover_questions_for_country(analysis.country)
        
        # discover_questions_for_country returns (groq_questions, gemini_questions)
        if analysis.chatbot_engine == 'groq':
            questions = questions_data[0] if questions_data else []
        else:  # gemini
            questions = questions_data[1] if questions_data else []
        
        if not questions:
            logger.error(f"No questions discovered for {analysis.country}")
            return False
            
        # Store questions in database
        for rank, question_text in enumerate(questions, 1):
            question = IndustryQuestions(
                source_analysis_id=analysis.id,
                question_text=question_text,
                question_rank=rank,
                discovery_method='real_time_discovery',
                discovery_date=analysis.analysis_date
            )
            db.session.add(question)
        
        db.session.commit()
        logger.info(f"Created {len(questions)} questions for analysis {analysis.id}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to create questions for analysis: {e}")
        db.session.rollback()
        return False

def get_today_analysis():
    """Get or create today's analysis record for Technology + US + Groq"""
    today = date.today()
    
    # Check if today's analysis already exists
    analysis = SourceAnalysis.query.filter_by(
        industry=TARGET_INDUSTRY,
        country=TARGET_COUNTRY,
        chatbot_engine=TARGET_ENGINE,
        analysis_date=today
    ).first()
    
    if analysis:
        logger.info(f"Found existing analysis for {today}")
        # Check if questions exist
        question_count = IndustryQuestions.query.filter_by(source_analysis_id=analysis.id).count()
        if question_count == 0:
            logger.info("No questions found, creating questions for existing analysis")
            create_questions_for_analysis(analysis)
        return analysis
    
    # Create new analysis record for today
    analysis = SourceAnalysis(
        industry=TARGET_INDUSTRY,
        country=TARGET_COUNTRY,
        chatbot_engine=TARGET_ENGINE,
        analysis_date=today,
        total_questions_analyzed=10,
        total_sources_found=0,  # Will be updated after collection
        unique_domains=0,       # Will be updated after collection
        status='processing'
    )
    db.session.add(analysis)
    db.session.commit()
    logger.info(f"Created new analysis record for {today}")
    
    # Create questions for the new analysis
    create_questions_for_analysis(analysis)
    return analysis

def save_incremental_progress(analysis, all_citations):
    """Save progress incrementally to avoid losing data on timeout"""
    if not all_citations:
        return
        
    # Count citations
    domain_counts = Counter(all_citations)
    total_citations = len(all_citations)
    
    # Clear existing stats for this analysis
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
    
    # Update analysis totals
    analysis.total_sources_found = total_citations
    analysis.unique_domains = len(set(all_citations))
    
    db.session.commit()
    logger.info(f"Saved progress: {total_citations} total citations, {len(set(all_citations))} unique domains")

def collect_citation_data():
    """Main data collection process"""
    logger.info("============================================================")
    logger.info(f"DAILY DATA COLLECTOR - {TARGET_INDUSTRY} + {TARGET_COUNTRY} + Groq")
    logger.info("============================================================")
    
    # Get today's analysis record
    analysis = get_today_analysis()
    if not analysis:
        logger.error("Failed to get analysis record")
        return False
    
    logger.info(f"Starting daily data collection for {TARGET_INDUSTRY} + {TARGET_COUNTRY} + {TARGET_ENGINE}")
    logger.info(f"Analysis {analysis.id} should already have real questions from discovery process")
    
    # Get questions for this analysis
    questions = IndustryQuestions.query.filter_by(
        source_analysis_id=analysis.id
    ).order_by(IndustryQuestions.question_rank.asc()).limit(10).all()  # Top 10 questions
    
    if not questions:
        logger.error("No questions found for today's analysis")
        logger.error("❌ Daily data collection failed!")
        return False
    
    logger.info(f"Found {len(questions)} questions to process")
    
    # Process questions and collect citations
    all_citations = []
    questions_processed = 0
    
    for question in questions:
        questions_processed += 1
        question_text = question.question_text
        logger.info(f"Question {questions_processed}/{len(questions)}: {question_text[:60]}...")
        
        # Query Groq
        response = query_groq(question_text)
        
        if response:
            citations = extract_citations_from_response(response)
            logger.info(f"  Found {len(citations)} citations: {citations[:3]}...")
            all_citations.extend(citations)
            
            # Store individual citations
            for citation in citations:
                from models import SourceCitations
                source_citation = SourceCitations(
                    source_analysis_id=analysis.id,
                    question_id=question.id,
                    domain_name=citation,
                    context_snippet=response[:2000]  # Truncate for storage
                )
                db.session.add(source_citation)
        
        # Save progress every 3 questions
        if questions_processed % 3 == 0:
            save_incremental_progress(analysis, all_citations)
            logger.info(f"Saved progress after {questions_processed} questions")
        
        # Brief pause between questions
        time.sleep(0.5)
    
    # Final save and analysis completion
    save_incremental_progress(analysis, all_citations)
    
    # Update analysis status
    analysis.status = 'completed'
    analysis.completed_at = datetime.utcnow()
    db.session.commit()
    
    logger.info("============================================================")
    logger.info(f"✅ Daily data collection completed successfully!")
    logger.info(f"Total questions processed: {len(questions)}")
    logger.info(f"Total source citations: {len(all_citations)}")
    logger.info(f"Unique domains found: {len(set(all_citations))}")
    
    # Show top domains
    if all_citations:
        domain_counts = Counter(all_citations)
        total = len(all_citations)
        logger.info("Top 5 domains cited:")
        for domain, count in domain_counts.most_common(5):
            percentage = (count / total) * 100
            logger.info(f"  {domain}: {percentage:.1f}% ({count}/{total})")
    
    return True

def main():
    """Entry point for daily collection"""
    with app.app_context():
        success = collect_citation_data()
        return 0 if success else 1

if __name__ == "__main__":
    exit(main())