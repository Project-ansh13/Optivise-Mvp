#!/usr/bin/env python3
"""
Source Analysis Data Seeding Script
Generates realistic sample data for all 15 industries with questions, sources, and trends
"""

from datetime import datetime, timedelta
import random
import json
import hashlib
from app import app, db
from models import SourceAnalysis, IndustryQuestions, SourceCitations, SourceDomainStats

# Industry-specific sample data
INDUSTRY_DATA = {
    'Technology': {
        'questions': [
            'What are the best cloud computing platforms for startups?',
            'How does artificial intelligence impact cybersecurity?',
            'Which programming language should I learn in 2024?',
            'What are the top software development frameworks?',
            'How to implement machine learning in business?',
            'Best practices for mobile app development',
            'Cloud vs on-premise infrastructure comparison',
            'Top cybersecurity threats and prevention',
            'How to scale microservices architecture?',
            'Best data analytics tools for enterprises',
            'Open source vs proprietary software pros and cons',
            'IoT device security best practices',
            'Blockchain technology real-world applications',
            'DevOps tools and methodologies comparison',
            'Quantum computing potential and limitations',
            'Edge computing vs cloud computing benefits',
            'API design best practices and standards',
            'Container orchestration with Kubernetes',
            'Database optimization techniques',
            'Tech stack selection for web applications'
        ],
        'domains': {
            'stackoverflow.com': 18.5,
            'github.com': 15.2,
            'medium.com': 12.8,
            'techcrunch.com': 11.3,
            'aws.amazon.com': 9.7,
            'microsoft.com': 8.4,
            'developer.mozilla.org': 7.6,
            'google.com': 6.9,
            'hackernews.com': 5.2,
            'other': 4.4
        }
    },
    'Automotive': {
        'questions': [
            'Best electric vehicles under $50,000',
            'Tesla vs other EV manufacturers comparison',
            'How long do EV batteries last?',
            'Best hybrid cars for fuel efficiency',
            'Car maintenance schedule and costs',
            'Safety ratings for new car models',
            'Best luxury cars for business executives',
            'Autonomous driving technology updates',
            'Used car buying guide and tips',
            'Car insurance comparison and rates',
            'Best SUVs for families with children',
            'Motorcycle safety gear recommendations',
            'Electric vehicle charging infrastructure',
            'Classic car restoration projects',
            'Performance modifications for sports cars',
            'Winter driving tips and preparation',
            'Car financing vs leasing options',
            'Best compact cars for city driving',
            'Truck towing capacity and features',
            'Automotive technology trends 2024'
        ],
        'domains': {
            'edmunds.com': 16.8,
            'kbb.com': 14.5,
            'caranddriver.com': 13.2,
            'motortrend.com': 11.7,
            'tesla.com': 10.3,
            'ford.com': 8.9,
            'toyota.com': 8.1,
            'honda.com': 7.2,
            'nhtsa.gov': 5.8,
            'other': 3.5
        }
    },
    'Healthcare': {
        'questions': [
            'Symptoms and treatment for common cold',
            'How to lower blood pressure naturally',
            'Mental health resources and support',
            'Diabetes management and diet tips',
            'Best exercises for back pain relief',
            'Heart disease prevention strategies',
            'Cancer screening recommendations by age',
            'Healthy weight loss methods',
            'Sleep disorders diagnosis and treatment',
            'Vaccination schedules for children',
            'Nutrition guidelines for healthy eating',
            'Managing anxiety and stress naturally',
            'Elder care options and resources',
            'Pregnancy health and prenatal care',
            'Skin care routine for different ages',
            'Dental health and oral hygiene tips',
            'Chronic pain management techniques',
            'Immune system boosting strategies',
            'Eye health and vision protection',
            'Alternative medicine effectiveness'
        ],
        'domains': {
            'mayoclinic.org': 19.2,
            'webmd.com': 16.8,
            'healthline.com': 14.3,
            'nih.gov': 12.7,
            'cdc.gov': 11.5,
            'medlineplus.gov': 9.8,
            'harvard.edu': 6.9,
            'clevelandclinic.org': 5.2,
            'who.int': 2.8,
            'other': 0.8
        }
    },
    'Finance & Banking': {
        'questions': [
            'Best savings accounts with high interest rates',
            'How to improve credit score quickly',
            'Investment strategies for beginners',
            'Retirement planning at different ages',
            'Mortgage rates and home buying process',
            'Personal loan vs credit card debt',
            'Tax deduction strategies for individuals',
            'Emergency fund size recommendations',
            'Stock market investing basics',
            'Cryptocurrency investment risks and rewards',
            'Life insurance types and coverage',
            'Business loan qualification requirements',
            'Identity theft protection services',
            'Budgeting apps and financial planning',
            'Real estate investment opportunities',
            '401k vs IRA retirement accounts',
            'Student loan repayment options',
            'Financial advisor selection criteria',
            'Estate planning and will preparation',
            'International money transfer options'
        ],
        'domains': {
            'nerdwallet.com': 17.6,
            'bankrate.com': 15.9,
            'investopedia.com': 14.2,
            'sec.gov': 12.8,
            'irs.gov': 11.3,
            'consumerfinance.gov': 9.7,
            'morningstar.com': 7.4,
            'fidelity.com': 6.1,
            'vanguard.com': 3.5,
            'other': 1.5
        }
    },
    'Retail and E-Commerce': {
        'questions': [
            'Best online shopping deals and discounts',
            'Black Friday vs Cyber Monday sales',
            'Product review authenticity verification',
            'Return policy comparison across retailers',
            'E-commerce website design best practices',
            'Customer service quality rankings',
            'Sustainable shopping and eco-friendly brands',
            'Price comparison tools and apps',
            'Online payment security and protection',
            'Local vs online shopping benefits',
            'Fashion trends and seasonal styles',
            'Home goods and furniture shopping tips',
            'Electronics buying guide and warranties',
            'Grocery delivery service comparison',
            'Gift ideas for different occasions',
            'Loyalty programs and rewards benefits',
            'Counterfeit product identification',
            'Seasonal clearance sale timing',
            'International shipping costs and times',
            'Mobile shopping app features'
        ],
        'domains': {
            'amazon.com': 22.4,
            'walmart.com': 14.7,
            'target.com': 11.8,
            'ebay.com': 9.3,
            'costco.com': 7.6,
            'bestbuy.com': 6.9,
            'homedepot.com': 5.8,
            'wayfair.com': 4.7,
            'etsy.com': 3.2,
            'other': 13.6
        }
    },
    'Food & Beverage': {
        'questions': [
            'Healthy meal prep ideas for busy weeks',
            'Best restaurants for different cuisines',
            'Food allergy management and alternatives',
            'Weight loss diet plans and nutrition',
            'Cooking techniques for beginners',
            'Organic vs conventional food benefits',
            'Wine pairing with different dishes',
            'Vegetarian and vegan recipe collections',
            'Food safety and storage guidelines',
            'Local farmers market seasonal produce',
            'Baking tips and troubleshooting',
            'Coffee brewing methods and equipment',
            'Meal delivery service comparisons',
            'Food photography tips for social media',
            'Kitchen equipment recommendations',
            'International cuisine cooking methods',
            'Fermentation and preserving techniques',
            'Healthy snack options for kids',
            'Restaurant industry trends and news',
            'Cocktail recipes and mixology basics'
        ],
        'domains': {
            'allrecipes.com': 18.9,
            'foodnetwork.com': 16.2,
            'epicurious.com': 12.7,
            'seriouseats.com': 11.4,
            'bonappetit.com': 9.8,
            'tasteofhome.com': 8.3,
            'delish.com': 6.7,
            'kingarthurbaking.com': 5.4,
            'foodandwine.com': 4.2,
            'other': 6.4
        }
    },
    'Fashion & Apparel': {
        'questions': [
            'Latest fashion trends for this season',
            'Sustainable fashion brands and practices',
            'How to style outfits for different occasions',
            'Shoe size guide and fitting tips',
            'Color coordination and outfit matching',
            'Designer vs fast fashion quality comparison',
            'Wardrobe essentials for professionals',
            'Vintage and thrift shopping tips',
            'Fabric care and clothing maintenance',
            'Body type and flattering clothing styles',
            'Jewelry trends and styling advice',
            'Budget fashion shopping strategies',
            'Fashion week highlights and reviews',
            'Accessory selection and coordination',
            'Online clothing size charts accuracy',
            'Celebrity style inspiration and recreations',
            'Seasonal wardrobe transition tips',
            'Fashion brand ethics and labor practices',
            'Personal shopping services and stylists',
            'DIY fashion and clothing alterations'
        ],
        'domains': {
            'vogue.com': 16.8,
            'harpersbazaar.com': 13.5,
            'elle.com': 12.3,
            'nordstrom.com': 11.7,
            'zara.com': 9.4,
            'hm.com': 8.6,
            'pinterest.com': 7.9,
            'glamour.com': 6.2,
            'refinery29.com': 4.8,
            'other': 8.8
        }
    },
    'Travel & Hospitality': {
        'questions': [
            'Best travel destinations for families',
            'Budget travel tips and money-saving strategies',
            'Hotel booking comparison and deals',
            'Flight booking best practices and timing',
            'Travel insurance coverage and benefits',
            'Packing lists for different trip types',
            'Solo travel safety tips and destinations',
            'Local culture and etiquette guides',
            'Travel rewards credit cards comparison',
            'Vacation rental vs hotel pros and cons',
            'International travel document requirements',
            'Food and restaurant recommendations by city',
            'Transportation options in major cities',
            'Travel photography tips and equipment',
            'Weather considerations for travel planning',
            'Language learning for travelers',
            'Medical preparations for international travel',
            'Sustainable and eco-friendly travel',
            'Business travel efficiency and tips',
            'Adventure travel and outdoor activities'
        ],
        'domains': {
            'tripadvisor.com': 19.3,
            'expedia.com': 15.7,
            'booking.com': 14.2,
            'lonely planet.com': 11.8,
            'kayak.com': 9.6,
            'airbnb.com': 8.4,
            'skyscanner.com': 6.9,
            'travelocity.com': 5.1,
            'frommers.com': 4.2,
            'other': 4.8
        }
    },
    'Real Estate': {
        'questions': [
            'Home buying process for first-time buyers',
            'Real estate market trends and predictions',
            'Property investment strategies and tips',
            'Home valuation methods and accuracy',
            'Mortgage pre-approval requirements',
            'Real estate agent selection criteria',
            'Home inspection checklist and importance',
            'Refinancing benefits and considerations',
            'Rental property management best practices',
            'Neighborhood research and evaluation',
            'Home selling preparation and staging',
            'Commercial real estate investment opportunities',
            'Property tax calculations and appeals',
            'Real estate photography and marketing',
            'Foreclosure process and opportunities',
            'Real estate law and legal considerations',
            'International real estate investment',
            'Property maintenance and upkeep costs',
            'Real estate technology and apps',
            'Market analysis and data interpretation'
        ],
        'domains': {
            'zillow.com': 21.6,
            'realtor.com': 18.3,
            'redfin.com': 13.7,
            'trulia.com': 11.4,
            'nar.realtor': 9.2,
            'bankrate.com': 7.8,
            'realestateabc.com': 5.9,
            'investopedia.com': 4.7,
            'freddiemac.com': 3.8,
            'other': 3.6
        }
    },
    'Energy & Utilities': {
        'questions': [
            'Solar panel installation costs and benefits',
            'Energy efficiency tips for home savings',
            'Renewable energy options for households',
            'Electric utility rate comparison',
            'Home battery storage systems',
            'Wind energy feasibility for residential use',
            'Energy audit process and recommendations',
            'Smart home energy management systems',
            'Geothermal heating and cooling systems',
            'LED lighting conversion benefits',
            'Insulation upgrades and energy savings',
            'Electric vehicle charging at home',
            'Energy-efficient appliance recommendations',
            'Utility rebates and incentive programs',
            'Net metering policies and benefits',
            'Energy storage technology advances',
            'Carbon footprint reduction strategies',
            'Alternative energy investment opportunities',
            'Energy policy and regulation updates',
            'Sustainable living practices'
        ],
        'domains': {
            'energy.gov': 17.8,
            'seia.org': 14.2,
            'epa.gov': 12.6,
            'energysage.com': 11.9,
            'nrel.gov': 10.3,
            'eia.gov': 8.7,
            'tesla.com': 7.4,
            'sunpower.com': 5.8,
            'energystar.gov': 4.9,
            'other': 6.4
        }
    },
    'Telecommunications': {
        'questions': [
            'Best smartphone plans and carrier comparison',
            'Internet speed requirements for different uses',
            'VoIP phone service for businesses',
            '5G network coverage and benefits',
            'Home security system connectivity options',
            'Streaming service bandwidth requirements',
            'WiFi router setup and optimization',
            'International calling and data plans',
            'Cable TV alternatives and streaming',
            'Business phone system solutions',
            'Mobile hotspot devices and data plans',
            'Fiber internet availability and benefits',
            'Network security for home and business',
            'Cloud storage and backup solutions',
            'Video conferencing technology comparison',
            'Satellite internet rural connectivity',
            'IoT device networking and management',
            'Telecommunications for remote work',
            'Phone and internet bundle deals',
            'Technology troubleshooting and support'
        ],
        'domains': {
            'verizon.com': 16.4,
            'att.com': 15.1,
            'tmobile.com': 13.8,
            'sprint.com': 11.2,
            'comcast.com': 9.7,
            'spectrum.com': 8.3,
            'dish.com': 6.9,
            'centurylink.com': 5.4,
            'fcc.gov': 4.7,
            'other': 8.5
        }
    },
    'Media & Entertainment': {
        'questions': [
            'Best streaming services comparison',
            'Movie and TV show recommendations',
            'Gaming console features and performance',
            'Music streaming platform benefits',
            'Podcast creation and hosting tips',
            'Video editing software recommendations',
            'Social media content creation strategies',
            'Live streaming equipment and setup',
            'Photography equipment for beginners',
            'Book recommendations by genre',
            'Concert and event ticket purchasing',
            'Digital vs physical media collection',
            'Content creator monetization strategies',
            'Entertainment news and celebrity updates',
            'Gaming accessories and peripherals',
            'Audio equipment for music enthusiasts',
            'Film and TV production behind the scenes',
            'Virtual reality entertainment options',
            'Subscription service value comparison',
            'Entertainment technology trends'
        ],
        'domains': {
            'netflix.com': 18.7,
            'youtube.com': 16.9,
            'spotify.com': 12.4,
            'amazon.com': 11.8,
            'disney.com': 9.6,
            'hulu.com': 7.3,
            'twitch.tv': 6.2,
            'steam.com': 5.4,
            'ign.com': 4.1,
            'other': 7.6
        }
    },
    'Education': {
        'questions': [
            'Online learning platforms comparison',
            'Study techniques for exam preparation',
            'College admission requirements and tips',
            'Student loan options and repayment',
            'Career guidance and job market trends',
            'Educational technology tools for teachers',
            'Homeschooling curriculum and resources',
            'Language learning apps and methods',
            'Professional certification programs',
            'Graduate school application process',
            'Educational funding and scholarships',
            'Distance learning best practices',
            'STEM education programs for kids',
            'Adult education and career change',
            'Special needs education resources',
            'Educational research and methodologies',
            'School district ratings and comparison',
            'Teacher training and development',
            'Educational policy and reform',
            'Learning disabilities support and resources'
        ],
        'domains': {
            'khanacademy.org': 16.8,
            'coursera.org': 14.5,
            'edx.org': 12.3,
            'udemy.com': 11.7,
            'collegeboard.org': 10.2,
            'ed.gov': 8.9,
            'duolingo.com': 7.4,
            'skillshare.com': 5.6,
            'linkedin.com': 4.8,
            'other': 7.8
        }
    },
    'Sports & Fitness': {
        'questions': [
            'Best workout routines for beginners',
            'Nutrition for athletic performance',
            'Home gym equipment recommendations',
            'Running training plans and tips',
            'Yoga poses and benefits',
            'Weight loss exercise programs',
            'Sports injury prevention and treatment',
            'Fitness tracker accuracy and features',
            'Gym membership vs home workout costs',
            'Professional sports news and updates',
            'Fitness motivation and goal setting',
            'Strength training for different ages',
            'Cardiovascular exercise benefits',
            'Sports equipment buying guides',
            'Athletic wear and shoe recommendations',
            'Recovery techniques and rest importance',
            'Sports psychology and mental training',
            'Outdoor activities and adventure sports',
            'Fitness apps and digital coaching',
            'Competition training and preparation'
        ],
        'domains': {
            'nike.com': 15.2,
            'bodybuilding.com': 13.8,
            'espn.com': 12.4,
            'runnersworld.com': 11.6,
            'myfitnesspal.com': 9.7,
            'yoga.com': 8.3,
            'menshealth.com': 6.9,
            'womenshealthmag.com': 5.8,
            'nfl.com': 4.7,
            'other': 11.6
        }
    },
    'Beauty & Cosmetics': {
        'questions': [
            'Skincare routine for different skin types',
            'Best makeup products and brands',
            'Anti-aging treatments and products',
            'Hair care and styling tips',
            'Natural and organic beauty products',
            'Makeup tutorials and techniques',
            'Fragrance selection and application',
            'Nail care and manicure tips',
            'Beauty tools and equipment guide',
            'Seasonal beauty trends and looks',
            'Mens grooming and skincare',
            'Beauty product ingredients to avoid',
            'Budget beauty alternatives',
            'Professional vs at-home treatments',
            'Color matching for makeup',
            'Hair color and styling trends',
            'Beauty subscription box comparisons',
            'Sensitive skin product recommendations',
            'Celebrity beauty secrets and tips',
            'Beauty industry news and innovations'
        ],
        'domains': {
            'sephora.com': 17.9,
            'ulta.com': 15.3,
            'allure.com': 12.7,
            'byrdie.com': 11.4,
            'glamour.com': 9.8,
            'dermstore.com': 8.2,
            'beautylish.com': 6.5,
            'refinery29.com': 5.1,
            'vogue.com': 4.3,
            'other': 8.8
        }
    }
}

def generate_additional_questions(industry, base_questions, target_count=100):
    """Generate additional questions to reach target count"""
    additional_templates = {
        'Technology': [
            'How to implement {} in enterprise software?',
            'Best {} tools for developers in 2024',
            '{}vs alternatives comparison guide',
            'Security considerations for {} implementation',
            'Cost analysis of {} solutions'
        ],
        'Healthcare': [
            'Treatment options for {} condition',
            'Prevention strategies for {} disease',
            'Risk factors associated with {}',
            'Natural remedies for {} symptoms',
            'Latest research on {} therapy'
        ],
        'Finance & Banking': [
            'Investment strategies for {} market',
            'Tax implications of {} decisions',
            'Risk assessment for {} planning',
            'Compliance requirements for {} industry',
            'Financial planning for {} goals'
        ]
    }
    
    questions = base_questions.copy()
    
    # Add variations and fill to target count
    while len(questions) < target_count:
        base_q = random.choice(base_questions)
        
        # Create variations
        variations = [
            f"Updated guide: {base_q}",
            f"Expert advice on {base_q.lower()}",
            f"2024 trends: {base_q}",
            f"Comprehensive review: {base_q}",
            f"Step-by-step guide: {base_q}"
        ]
        
        for variation in variations:
            if len(questions) < target_count:
                questions.append(variation)
            else:
                break
    
    return questions[:target_count]

def create_sample_citations(question, domain_distribution):
    """Create realistic source citations for a question"""
    citations = []
    num_citations = random.randint(2, 6)
    
    # Weighted random selection of domains
    domains = list(domain_distribution.keys())
    weights = list(domain_distribution.values())
    
    selected_domains = random.choices(domains, weights=weights, k=min(num_citations, len(domains)))
    
    for i, domain in enumerate(selected_domains):
        citation = {
            'url': f"https://{domain}/article-{random.randint(1000, 9999)}",
            'title': f"Expert Guide: {question}",
            'snippet': f"Comprehensive analysis and recommendations for {question.lower()}...",
            'position': i + 1
        }
        citations.append(citation)
    
    return citations

def generate_historical_data(industry, domain_distribution, days=30):
    """Generate historical trend data for domain statistics"""
    historical_data = []
    base_date = datetime.utcnow().date() - timedelta(days=days)
    
    for day_offset in range(days):
        current_date = base_date + timedelta(days=day_offset)
        
        # Create some variation in domain percentages over time
        daily_distribution = {}
        total_percentage = 0
        
        for domain, base_percentage in domain_distribution.items():
            if domain == 'other':
                continue
                
            # Add some random variation (±20% of base value)
            variation = random.uniform(0.8, 1.2)
            daily_percentage = base_percentage * variation
            daily_distribution[domain] = round(daily_percentage, 1)
            total_percentage += daily_percentage
        
        # Normalize to ensure total doesn't exceed 100%
        if total_percentage > 95:
            scale_factor = 95 / total_percentage
            for domain in daily_distribution:
                daily_distribution[domain] = round(daily_distribution[domain] * scale_factor, 1)
        
        historical_data.append({
            'date': current_date,
            'distribution': daily_distribution
        })
    
    return historical_data

def seed_industry_data(industry_name, industry_data):
    """Seed database with data for a specific industry"""
    print(f"Seeding data for {industry_name}...")
    
    # Create or get existing analysis record
    today = datetime.utcnow().date()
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
            unique_domains=len(industry_data['domains']),
            status='completed'
        )
        db.session.add(analysis)
        db.session.commit()
    
    # Generate 100 questions
    questions = generate_additional_questions(
        industry_name, 
        industry_data['questions'], 
        target_count=100
    )
    
    # Clear existing data for this analysis (order matters for foreign keys)
    SourceCitations.query.filter_by(source_analysis_id=analysis.id).delete()
    SourceDomainStats.query.filter_by(source_analysis_id=analysis.id).delete()
    IndustryQuestions.query.filter_by(source_analysis_id=analysis.id).delete()
    db.session.commit()
    
    # Add questions and citations
    for rank, question_text in enumerate(questions, 1):
        # Generate hash for deduplication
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
        
        # Add citations for this question
        citations = create_sample_citations(question_text, industry_data['domains'])
        for citation_data in citations:
            citation = SourceCitations(
                source_analysis_id=analysis.id,
                question_id=question.id,
                citation_url=citation_data['url'],
                domain_name=citation_data['url'].split('/')[2],
                citation_text=citation_data['title'],
                context_snippet=citation_data['snippet'],
                position_in_response=citation_data['position']
            )
            db.session.add(citation)
    
    # Add domain statistics
    for domain, percentage in industry_data['domains'].items():
        if domain != 'other':
            domain_stat = SourceDomainStats(
                source_analysis_id=analysis.id,
                domain_name=domain,
                citation_count=int(percentage * 10),  # Rough calculation
                percentage=percentage,
                analysis_date=today
            )
            db.session.add(domain_stat)
    
    # Add historical data for trend charts
    historical_data = generate_historical_data(industry_name, industry_data['domains'])
    
    for day_data in historical_data:
        # Create analysis record for each historical day if it doesn't exist
        historical_analysis = SourceAnalysis.query.filter_by(
            industry=industry_name,
            analysis_date=day_data['date']
        ).first()
        
        if not historical_analysis and day_data['date'] != today:
            historical_analysis = SourceAnalysis(
                industry=industry_name,
                analysis_date=day_data['date'],
                chatbot_engine='gemini',
                total_questions_analyzed=100,
                total_sources_found=random.randint(350, 500),
                unique_domains=len(day_data['distribution']),
                status='completed'
            )
            db.session.add(historical_analysis)
            db.session.commit()
            
            # Add domain stats for historical day
            for domain, percentage in day_data['distribution'].items():
                historical_domain_stat = SourceDomainStats(
                    source_analysis_id=historical_analysis.id,
                    domain_name=domain,
                    citation_count=int(percentage * 10),
                    percentage=percentage,
                    analysis_date=day_data['date']
                )
                db.session.add(historical_domain_stat)
    
    db.session.commit()
    print(f"✓ Completed seeding for {industry_name}")

def main():
    """Main seeding function"""
    print("Starting Source Analysis Database Seeding...")
    print("=" * 50)
    
    with app.app_context():
        # Ensure tables exist
        db.create_all()
        
        # Seed all industries
        for industry_name, industry_data in INDUSTRY_DATA.items():
            try:
                seed_industry_data(industry_name, industry_data)
            except Exception as e:
                print(f"Error seeding {industry_name}: {str(e)}")
                continue
        
        print("=" * 50)
        print("Database seeding completed successfully!")
        print(f"Seeded {len(INDUSTRY_DATA)} industries with comprehensive data")

if __name__ == "__main__":
    main()