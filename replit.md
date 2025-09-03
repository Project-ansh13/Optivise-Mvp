# AEO Optimizer

## Overview

AEO Optimizer is a comprehensive web application designed to monitor and optimize brand visibility across multiple AI engines (Answer Engine Optimization). The platform allows users to track how their brands are mentioned in responses from 6 major AI engines: OpenAI GPT-4, Anthropic Claude, Google Gemini, Grok, Mistral, and Llama 3. 

Key Features:
- **Brand Visibility Analysis**: Input your brand and query terms to analyze visibility across AI chatbots
- **Competitive Benchmarking**: Compare your brand mentions against competitors 
- **AI Engine Performance**: Track which AI platforms favor your brand
- **Optimization Suggestions**: Get actionable insights to improve chatbot visibility
- **Real-time Analytics**: Monitor brand performance trends and metrics

The platform operates without authentication for easy demonstration and immediate access to all features.

## User Preferences

Preferred communication style: Simple, everyday language.

**Chart Visualization Standards:**
- All brand analysis charts must use multi-brand trend format
- Primary brand (focus brand) displayed with thicker lines (3px) in blue (#0d6efd)
- Competitor brands with thinner lines (2px) in distinct colors (Nike: red, Puma: orange, etc.)
- Interactive legend allowing brand visibility toggle
- Hover tooltips showing exact percentages for each brand
- Standard format applies to: Adidas Analysis, Brand Analysis, and all future brand comparison features

## System Architecture

### Web Framework Architecture
The application is built on Flask (Python) using a traditional MVC pattern with server-side rendering. Templates use Jinja2 for dynamic content generation, while static assets handle CSS styling and JavaScript functionality. The architecture follows Flask best practices with blueprints for route organization and proper separation of concerns between models, views, and business logic.

### Database Design
The system uses SQLAlchemy ORM with SQLite for local development and PostgreSQL for production. The data model centers around Users who create Queries that generate Responses with associated Analytics. User data includes brand lists, competitor lists, and API keys stored as JSON fields. The Query model tracks search terms and selected engines, while Response and Analytics models store results and metrics.

### Authentication & Session Management
User authentication is handled through Flask-Login with session-based authentication. Passwords are hashed using Werkzeug's security utilities. The system supports user registration, login, logout, and session persistence across requests. User sessions maintain authentication state and provide access control for protected routes.

### Multi-LLM Integration Layer
The application integrates with multiple AI engines through their respective APIs. Each engine (OpenAI, Anthropic, Gemini, Grok, Mistral, Llama) has dedicated client initialization and query functions. API keys are stored securely in user profiles and environment variables. The system handles different API response formats and provides unified error handling across all integrations.

### Analysis Engine
The core analysis functionality includes brand mention detection, citation extraction, and visibility score calculation. Text analysis uses regex patterns and string matching to identify brand names and competitor mentions in AI responses. The system extracts URLs, citations, and reference patterns to provide comprehensive analysis of response quality and source attribution.

### Brand Analysis System
New competitive analysis feature allows users to input their brand name, search queries, and competitor list for comprehensive benchmarking. The system processes queries across selected AI engines, counts brand and competitor mentions, calculates visibility rates, and generates actionable improvement suggestions. Results include engine-specific performance metrics and strategic recommendations for improving AI chatbot visibility.

### Query Builder with Reddit Question Discovery
The Analytics page has been completely revamped as "Query Builder" with a fresh, focused design for discovering what questions people are asking about specific topics on Reddit. The new system requires four key inputs: Root Query, Industry, Country, and optional Custom Subreddit. It then analyzes Reddit conversations to extract the top 10 questions people are asking, automatically categorizes them by intent (Research, Consideration, Purchase), and provides comprehensive engagement metrics. The question discovery engine searches across industry-relevant subreddits, extracts questions from titles, content, and comments, deduplicates similar questions, and ranks them by engagement score.

### Frontend Architecture
The frontend uses Bootstrap with a dark theme optimized for Replit's environment. JavaScript handles dynamic interactions, form validation, chart rendering with Chart.js, and real-time updates. The UI is responsive and provides interactive dashboards, query builders, analytics visualizations, and settings management interfaces.

### Background Processing
Query processing is handled through threading to manage multiple API calls simultaneously. The system tracks query status (pending, processing, completed, failed) and provides real-time updates on query progress. Background tasks handle the coordination of multiple LLM requests and result aggregation.

## External Dependencies

### AI Engine APIs
- **OpenAI API**: GPT-4o model for query processing and response generation
- **Anthropic API**: Claude model integration for competitive analysis
- **Google Gemini API**: Google's AI model for diverse response perspectives
- **Grok API**: X.AI's model accessed through OpenAI-compatible interface
- **Mistral API**: European AI model for additional coverage
- **Llama API**: Meta's open-source model integration

### Cloud Services
- **AWS S3**: Scalable file storage for screenshots, reports, and analysis artifacts
- **MongoDB Atlas**: Optional NoSQL database for flexible data storage and analytics

### Frontend Libraries
- **Bootstrap 5**: UI framework with dark theme support optimized for Replit
- **Font Awesome**: Icon library for consistent visual elements
- **Chart.js**: Interactive charting library for analytics visualizations

### Python Dependencies
- **Flask**: Core web framework for application structure
- **SQLAlchemy**: ORM for database operations and model management
- **Flask-Login**: User authentication and session management
- **Requests**: HTTP client for external API communications
- **PRAW**: Python Reddit API Wrapper for comprehensive Reddit data access
- **Werkzeug**: Security utilities for password hashing and request handling
- **Boto3**: AWS SDK for S3 integration and file storage operations

### Development Tools
- **Python-dotenv**: Environment variable management for configuration
- **Pillow**: Image processing library for screenshot and media handling
- **PyMongo**: MongoDB driver for NoSQL database operations