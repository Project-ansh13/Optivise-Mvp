#!/usr/bin/env python3
"""
Complete Source Analysis Seeding - Fill missing industry data
Only processes industries that need completion
"""

from datetime import datetime, timedelta
import random
import hashlib
from app import app, db
from models import SourceAnalysis, IndustryQuestions, SourceCitations, SourceDomainStats

# Industries that need completion (all except Technology)
INCOMPLETE_INDUSTRIES = [
    'Automotive', 'Healthcare', 'Finance & Banking', 'Retail and E-Commerce',
    'Food & Beverage', 'Fashion & Apparel', 'Travel & Hospitality', 'Real Estate',
    'Energy & Utilities', 'Telecommunications', 'Media & Entertainment', 'Education',
    'Sports & Fitness', 'Beauty & Cosmetics'
]

# Industry-specific data (condensed)
INDUSTRY_DOMAINS = {
    'Automotive': {
        'edmunds.com': 16.8, 'kbb.com': 14.5, 'caranddriver.com': 13.2, 'motortrend.com': 11.7,
        'tesla.com': 10.3, 'ford.com': 8.9, 'toyota.com': 8.1, 'honda.com': 7.2, 'nhtsa.gov': 5.8
    },
    'Healthcare': {
        'mayoclinic.org': 19.2, 'webmd.com': 16.8, 'healthline.com': 14.3, 'nih.gov': 12.7,
        'cdc.gov': 11.5, 'medlineplus.gov': 9.8, 'harvard.edu': 6.9, 'clevelandclinic.org': 5.2
    },
    'Finance & Banking': {
        'nerdwallet.com': 17.6, 'bankrate.com': 15.9, 'investopedia.com': 14.2, 'sec.gov': 12.8,
        'irs.gov': 11.3, 'consumerfinance.gov': 9.7, 'morningstar.com': 7.4, 'fidelity.com': 6.1
    },
    'Retail and E-Commerce': {
        'amazon.com': 22.4, 'walmart.com': 14.7, 'target.com': 11.8, 'ebay.com': 9.3,
        'costco.com': 7.6, 'bestbuy.com': 6.9, 'homedepot.com': 5.8, 'wayfair.com': 4.7
    },
    'Food & Beverage': {
        'allrecipes.com': 18.9, 'foodnetwork.com': 16.2, 'epicurious.com': 12.7, 'seriouseats.com': 11.4,
        'bonappetit.com': 9.8, 'tasteofhome.com': 8.3, 'delish.com': 6.7, 'kingarthurbaking.com': 5.4
    },
    'Fashion & Apparel': {
        'vogue.com': 16.8, 'harpersbazaar.com': 13.5, 'elle.com': 12.3, 'nordstrom.com': 11.7,
        'zara.com': 9.4, 'hm.com': 8.6, 'pinterest.com': 7.9, 'glamour.com': 6.2
    },
    'Travel & Hospitality': {
        'tripadvisor.com': 19.3, 'expedia.com': 15.7, 'booking.com': 14.2, 'lonelyplanet.com': 11.8,
        'kayak.com': 9.6, 'airbnb.com': 8.4, 'skyscanner.com': 6.9, 'travelocity.com': 5.1
    },
    'Real Estate': {
        'zillow.com': 21.6, 'realtor.com': 18.3, 'redfin.com': 13.7, 'trulia.com': 11.4,
        'nar.realtor': 9.2, 'bankrate.com': 7.8, 'realestateabc.com': 5.9, 'investopedia.com': 4.7
    },
    'Energy & Utilities': {
        'energy.gov': 17.8, 'seia.org': 14.2, 'epa.gov': 12.6, 'energysage.com': 11.9,
        'nrel.gov': 10.3, 'eia.gov': 8.7, 'tesla.com': 7.4, 'sunpower.com': 5.8
    },
    'Telecommunications': {
        'verizon.com': 16.4, 'att.com': 15.1, 'tmobile.com': 13.8, 'sprint.com': 11.2,
        'comcast.com': 9.7, 'spectrum.com': 8.3, 'dish.com': 6.9, 'centurylink.com': 5.4
    },
    'Media & Entertainment': {
        'netflix.com': 18.7, 'youtube.com': 16.9, 'spotify.com': 12.4, 'amazon.com': 11.8,
        'disney.com': 9.6, 'hulu.com': 7.3, 'twitch.tv': 6.2, 'steam.com': 5.4
    },
    'Education': {
        'khanacademy.org': 16.8, 'coursera.org': 14.5, 'edx.org': 12.3, 'udemy.com': 11.7,
        'collegeboard.org': 10.2, 'ed.gov': 8.9, 'duolingo.com': 7.4, 'skillshare.com': 5.6
    },
    'Sports & Fitness': {
        'nike.com': 15.2, 'bodybuilding.com': 13.8, 'espn.com': 12.4, 'runnersworld.com': 11.6,
        'myfitnesspal.com': 9.7, 'yoga.com': 8.3, 'menshealth.com': 6.9, 'womenshealthmag.com': 5.8
    },
    'Beauty & Cosmetics': {
        'sephora.com': 17.9, 'ulta.com': 15.3, 'allure.com': 12.7, 'byrdie.com': 11.4,
        'glamour.com': 9.8, 'dermstore.com': 8.2, 'beautylish.com': 6.5, 'refinery29.com': 5.1
    }
}

def generate_questions_for_industry(industry_name, count=100):
    """Generate realistic questions for each industry"""
    
    base_questions = {
        'Automotive': [
            'Best electric vehicles under $50,000', 'Tesla vs other EV manufacturers comparison',
            'How long do EV batteries last?', 'Best hybrid cars for fuel efficiency',
            'Car maintenance schedule and costs', 'Safety ratings for new car models',
            'Best luxury cars for business executives', 'Autonomous driving technology updates',
            'Used car buying guide and tips', 'Car insurance comparison and rates'
        ],
        'Healthcare': [
            'Symptoms and treatment for common cold', 'How to lower blood pressure naturally',
            'Mental health resources and support', 'Diabetes management and diet tips',
            'Best exercises for back pain relief', 'Heart disease prevention strategies',
            'Cancer screening recommendations by age', 'Healthy weight loss methods',
            'Sleep disorders diagnosis and treatment', 'Vaccination schedules for children'
        ],
        'Finance & Banking': [
            'Best savings accounts with high interest rates', 'How to improve credit score quickly',
            'Investment strategies for beginners', 'Retirement planning at different ages',
            'Mortgage rates and home buying process', 'Personal loan vs credit card debt',
            'Tax deduction strategies for individuals', 'Emergency fund size recommendations',
            'Stock market investing basics', 'Cryptocurrency investment risks and rewards'
        ]
    }
    
    # Use specific questions if available, otherwise generate generic ones
    if industry_name in base_questions:
        base = base_questions[industry_name]
    else:
        base = [f'{industry_name} best practices and recommendations',
                f'Top {industry_name.lower()} products for 2024',
                f'{industry_name} industry trends and analysis',
                f'Professional {industry_name.lower()} services guide',
                f'{industry_name} comparison and reviews']
    
    questions = []
    for i in range(count):
        if i < len(base):
            questions.append(base[i])
        else:
            # Generate variations
            base_q = base[i % len(base)]
            variations = [
                f"Updated guide: {base_q}",
                f"Expert advice on {base_q.lower()}",
                f"2024 trends: {base_q}",
                f"Comprehensive review: {base_q}",
                f"Step-by-step guide: {base_q}"
            ]
            questions.append(variations[i % len(variations)])
    
    return questions

def seed_industry_complete(industry_name):
    """Complete seeding for a specific industry"""
    print(f"Completing seeding for {industry_name}...")
    
    today = datetime.utcnow().date()
    
    # Get or create analysis record
    analysis = SourceAnalysis.query.filter_by(
        industry=industry_name,
        analysis_date=today
    ).first()
    
    if not analysis:
        analysis = SourceAnalysis(
            industry=industry_name,
            analysis_date=today,
            chatbot_engine='gemini',
            total_questions_analyzed=100,
            total_sources_found=random.randint(350, 500),
            unique_domains=len(INDUSTRY_DOMAINS.get(industry_name, {})),
            status='completed'
        )
        db.session.add(analysis)
        db.session.commit()
    
    # Check if we need to add questions
    existing_questions = IndustryQuestions.query.filter_by(source_analysis_id=analysis.id).count()
    
    if existing_questions < 100:
        print(f"  Adding {100 - existing_questions} questions...")
        questions = generate_questions_for_industry(industry_name, 100)
        
        for rank, question_text in enumerate(questions[existing_questions:], existing_questions + 1):
            question_hash = hashlib.sha256(question_text.encode('utf-8')).hexdigest()[:64]
            
            question = IndustryQuestions(
                source_analysis_id=analysis.id,
                question_text=question_text,
                question_hash=question_hash,
                question_rank=rank,
                sources_in_response=random.randint(2, 6)
            )
            db.session.add(question)
        
        db.session.commit()
    
    # Check if we need to add domain statistics
    existing_domain_stats = SourceDomainStats.query.filter_by(source_analysis_id=analysis.id).count()
    
    if existing_domain_stats == 0 and industry_name in INDUSTRY_DOMAINS:
        print(f"  Adding domain statistics...")
        for domain, percentage in INDUSTRY_DOMAINS[industry_name].items():
            domain_stat = SourceDomainStats(
                source_analysis_id=analysis.id,
                domain_name=domain,
                citation_count=int(percentage * 10),
                percentage=percentage,
                analysis_date=today
            )
            db.session.add(domain_stat)
        
        # Add historical data for the last 30 days
        for day_offset in range(1, 31):  # Skip today, add previous 30 days
            historical_date = today - timedelta(days=day_offset)
            
            # Create historical analysis if it doesn't exist
            historical_analysis = SourceAnalysis.query.filter_by(
                industry=industry_name,
                analysis_date=historical_date
            ).first()
            
            if not historical_analysis:
                historical_analysis = SourceAnalysis(
                    industry=industry_name,
                    analysis_date=historical_date,
                    chatbot_engine='gemini',
                    total_questions_analyzed=100,
                    total_sources_found=random.randint(350, 500),
                    unique_domains=len(INDUSTRY_DOMAINS[industry_name]),
                    status='completed'
                )
                db.session.add(historical_analysis)
                db.session.commit()
                
                # Add domain stats for historical day with slight variations
                for domain, base_percentage in INDUSTRY_DOMAINS[industry_name].items():
                    variation = random.uniform(0.8, 1.2)
                    daily_percentage = base_percentage * variation
                    
                    historical_domain_stat = SourceDomainStats(
                        source_analysis_id=historical_analysis.id,
                        domain_name=domain,
                        citation_count=int(daily_percentage * 10),
                        percentage=round(daily_percentage, 1),
                        analysis_date=historical_date
                    )
                    db.session.add(historical_domain_stat)
        
        db.session.commit()
    
    print(f"✓ Completed {industry_name}")

def main():
    """Main completion function"""
    print("Completing Source Analysis Seeding for Missing Industries...")
    print("=" * 60)
    
    with app.app_context():
        for industry in INCOMPLETE_INDUSTRIES:
            try:
                seed_industry_complete(industry)
            except Exception as e:
                print(f"Error completing {industry}: {str(e)}")
                db.session.rollback()
                continue
        
        print("=" * 60)
        print(f"Completed seeding for {len(INCOMPLETE_INDUSTRIES)} industries!")

if __name__ == "__main__":
    main()