#!/usr/bin/env python3
"""
Beauty & Cosmetics Question Discovery
Discovers the TOP most frequently asked questions about Beauty & Cosmetics by volume for each country
"""

import os
import re
import logging
import hashlib
from datetime import datetime, date
from openai import OpenAI
import google.generativeai as genai
from app import app, db
from models import SourceAnalysis, IndustryQuestions

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Target industry and countries
TARGET_INDUSTRY = "Beauty & Cosmetics"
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

# Initialize AI clients
try:
    # Groq client (using OpenAI interface)
    groq_client = OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=os.getenv('GROQ_API_KEY')
    )
    
    # Gemini client
    genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
    gemini_client = genai
    
    logger.info("AI clients initialized successfully")

except Exception as e:
    logger.error(f"Failed to initialize AI clients: {e}")
    exit(1)

def query_groq_for_questions(country):
    """Ask Groq for the TOP beauty questions by frequency/volume for a specific country"""
    try:
        prompt = f"""I need the TOP 7 most frequently asked Beauty & Cosmetics questions about {country}, ranked by how often people ask them.

Please provide your TOP 7 highest-volume Beauty & Cosmetics questions specifically about {country}, ranked from most asked to least asked. These should be:
- The questions you receive MOST OFTEN about {country}'s beauty industry, cosmetics market, skincare trends, or beauty regulations
- Ranked by actual frequency/volume, not just examples
- Real questions people repeatedly ask, showing high user interest
- Specific to {country}'s beauty landscape, brands, trends, or industry

Format as a numbered list from 1 (most asked) to 7 (7th most asked), questions only:"""

        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800
        )
        
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        logger.error(f"Groq API error for {country}: {e}")
        return ""

def query_gemini_for_questions(country):
    """Ask Gemini for the TOP beauty questions by frequency/volume for a specific country"""
    try:
        prompt = f"""I need the TOP 7 most frequently asked Beauty & Cosmetics questions about {country}, ranked by how often people ask them.

Please provide your TOP 7 highest-volume Beauty & Cosmetics questions specifically about {country}, ranked from most asked to least asked. These should be:
- The questions you receive MOST OFTEN about {country}'s beauty industry, cosmetics market, skincare trends, or beauty regulations
- Ranked by actual frequency/volume, not just examples
- Real questions people repeatedly ask, showing high user interest
- Specific to {country}'s beauty landscape, brands, trends, or industry

Format as a numbered list from 1 (most asked) to 7 (7th most asked), questions only:"""

        model = gemini_client.GenerativeModel("gemini-2.5-flash")
        response = model.generate_content(prompt)
        
        return response.text.strip()
        
    except Exception as e:
        logger.error(f"Gemini API error for {country}: {e}")
        return ""

def extract_questions_from_response(response_text):
    """Extract numbered questions from AI response"""
    questions = []
    
    # Split by lines and look for numbered items
    lines = response_text.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Match numbered questions (1., 2., etc.)
        match = re.match(r'^(\d+)\.?\s*(.+)', line)
        if match:
            rank = int(match.group(1))
            question = match.group(2).strip()
            
            # Clean up the question
            question = question.rstrip('?') + '?'
            
            if question and len(question) > 10:  # Basic validation
                questions.append((rank, question))
    
    return questions

def store_questions_in_database(country, engine, questions):
    """Store discovered questions in the database"""
    
    # Get or create analysis for today
    today = date.today()
    analysis = SourceAnalysis.query.filter_by(
        industry=TARGET_INDUSTRY,
        country=country,
        chatbot_engine=engine,
        analysis_date=today
    ).first()
    
    if not analysis:
        analysis = SourceAnalysis(
            industry=TARGET_INDUSTRY,
            country=country,
            chatbot_engine=engine,
            analysis_date=today
        )
        db.session.add(analysis)
        db.session.commit()
    
    # Clear existing questions for this analysis
    IndustryQuestions.query.filter_by(source_analysis_id=analysis.id).delete()
    
    # Store new questions
    for rank, question_text in questions:
        question_hash = hashlib.sha256(question_text.encode()).hexdigest()
        
        question = IndustryQuestions(
            source_analysis_id=analysis.id,
            question_rank=rank,
            question_text=question_text,
            question_hash=question_hash
        )
        db.session.add(question)
    
    db.session.commit()
    
    return len(questions)

def discover_questions_for_country(country):
    """Discover frequency-ranked questions for a specific country"""
    logger.info(f"🌍 Discovering questions for {country}...")
    
    success_count = 0
    
    # Ask Groq
    logger.info(f"  Asking Groq about {country}...")
    groq_response = query_groq_for_questions(country)
    
    if groq_response:
        groq_questions = extract_questions_from_response(groq_response)
        if groq_questions:
            stored_count = store_questions_in_database(country, "groq", groq_questions)
            logger.info(f"  Groq found {len(groq_questions)} questions")
            success_count += 1
    
    # Ask Gemini  
    logger.info(f"  Asking Gemini about {country}...")
    gemini_response = query_gemini_for_questions(country)
    
    if gemini_response:
        gemini_questions = extract_questions_from_response(gemini_response)
        if gemini_questions:
            stored_count = store_questions_in_database(country, "gemini", gemini_questions)
            logger.info(f"  Gemini found {len(gemini_questions)} questions")
            success_count += 1
    
    return success_count

def main():
    """Main discovery process"""
    logger.info(f"[Beauty & Cosmetics] Starting question discovery for {len(COUNTRIES)} countries...")
    
    with app.app_context():
        total_success = 0
        total_attempts = 0
        
        for i, country in enumerate(COUNTRIES, 1):
            logger.info(f"[{i}/{len(COUNTRIES)}] Processing {country}...")
            
            success_count = discover_questions_for_country(country)
            total_success += success_count
            total_attempts += 2  # 2 engines per country
            
            if success_count == 2:
                logger.info(f"Stored {success_count} real questions for {country} + groq")
                logger.info(f"Stored {success_count} real questions for {country} + gemini")
                logger.info(f"✅ {country} completed successfully")
            else:
                logger.warning(f"⚠️ {country} had {2-success_count} failures")
        
        logger.info("=" * 80)
        logger.info(f"DISCOVERY COMPLETE: {total_success}/{total_attempts} engines successful")
        
        if total_success == total_attempts:
            logger.info("🎉 All countries discovered real questions successfully!")
        elif total_success > 0:
            logger.warning("⚠️ Some engines failed, but questions were discovered")
        else:
            logger.error("💀 All discovery attempts failed!")

if __name__ == "__main__":
    main()