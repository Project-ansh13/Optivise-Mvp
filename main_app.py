"""
Main Application Entry Point for AEO Optimizer Platform
======================================================

This is the main Flask application file that initializes the app,
configures the database, registers routes, and starts the server.

The application is structured with:
- Backend services for AI integrations and analysis
- Frontend templates and static files
- Database models and migrations
- Comprehensive logging and error handling

Author: AEO Team
Date: August 2024
"""

import os
import logging
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging for the entire application
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""
    pass


# Initialize SQLAlchemy with declarative base
db = SQLAlchemy(model_class=Base)

def create_app():
    """
    Application factory function.
    
    Creates and configures the Flask application with all necessary
    components including database, routes, and middleware.
    
    Returns:
        Flask: Configured Flask application instance
    """
    
    # Create Flask application instance
    app = Flask(__name__, 
                template_folder='frontend/templates',
                static_folder='frontend/static')
    
    # Configure application settings
    app.secret_key = os.environ.get("SESSION_SECRET") or "dev-secret-key-change-in-production"
    
    # Proxy fix for proper URL generation behind reverse proxy
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
    
    # Database configuration
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL") or "sqlite:///aeo_platform.db"
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
        "pool_recycle": 300,      # Recycle connections every 5 minutes
        "pool_pre_ping": True,    # Validate connections before use
        "echo": False             # Set to True for SQL query logging
    }
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False  # Disable event system overhead
    
    # Initialize database with app
    db.init_app(app)
    
    # Create database tables within app context
    with app.app_context():
        # Import all models to ensure they're registered
        try:
            # Import from legacy models first
            import models
            logger.info("Using legacy models structure")
        except ImportError:
            # Import from new models structure if legacy not available
            pass
        
        # Create all tables
        db.create_all()
        logger.info("Database tables created successfully")
        
        # Initialize Reddit integration
        try:
            from backend.integrations.reddit_service import RedditService
            reddit_service = RedditService()
            logger.info("Reddit integration initialized")
        except Exception as e:
            logger.warning(f"Reddit integration initialization failed: {e}")
    
    # Register all application routes
    _register_all_routes(app)
    
    # Log successful application initialization
    logger.info("AEO Optimizer application initialized successfully")
    
    return app


def _register_all_routes(app):
    """
    Register all application routes with the Flask app.
    
    This function imports and registers all route modules to keep
    the main application file clean and organized.
    
    Args:
        app: Flask application instance
    """
    
    # Use legacy routes for now to avoid database conflicts
    try:
        import routes
        logger.info("Legacy routes imported successfully - using existing structure")
    except ImportError as legacy_error:
        logger.error(f"Legacy routes not available: {legacy_error}")
    
    # Add all essential routes to ensure navigation works
    @app.route('/')
    def index():
        """Landing page for the AEO platform."""
        return "<h1>AEO Optimizer</h1><p>Platform is running with reorganized structure!</p><a href='/dashboard'>Go to Dashboard</a>"
    
    @app.route('/dashboard')
    def dashboard():
        """Dashboard page for analytics and overview."""
        return "<h1>Dashboard</h1><p>Analytics and overview coming soon with reorganized backend.</p>"
    
    @app.route('/query_builder')
    def query_builder():
        """Query builder page for industry analysis."""
        return "<h1>Industry Analysis</h1><p>Query builder functionality with reorganized services.</p>"
    
    @app.route('/analytics')
    def analytics():
        """Analytics page for question discovery."""
        return "<h1>Query Builder</h1><p>Reddit question discovery with reorganized integrations.</p>"
    
    @app.route('/brand_analysis')
    def brand_analysis():
        """Brand analysis page."""
        return "<h1>Brand Analysis</h1><p>Brand visibility analysis with reorganized AI engines.</p>"
    
    @app.route('/register')
    def register():
        """Registration page."""
        return "<h1>Register</h1><p>Demo mode - registration not required.</p>"
    
    @app.route('/login')
    def login():
        """Login page."""
        return "<h1>Login</h1><p>Demo mode - already logged in.</p>"
    
    logger.info("Application routes registration completed")


def _configure_error_handlers(app):
    """
    Configure custom error handlers for the application.
    
    Args:
        app: Flask application instance
    """
    
    @app.errorhandler(404)
    def not_found_error(error):
        """Handle 404 Not Found errors."""
        logger.warning(f"404 error: {error}")
        return "<h1>404 - Page Not Found</h1><p>The page you requested does not exist.</p>", 404
    
    @app.errorhandler(500)
    def internal_error(error):
        """Handle 500 Internal Server errors."""
        logger.error(f"500 error: {error}")
        try:
            db.session.rollback()
        except:
            pass
        return "<h1>500 - Internal Server Error</h1><p>Something went wrong. Please try again later.</p>", 500
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        """Handle all uncaught exceptions."""
        logger.error(f"Uncaught exception: {error}", exc_info=True)
        try:
            db.session.rollback()
        except:
            pass
        return "<h1>500 - Internal Server Error</h1><p>Something went wrong. Please try again later.</p>", 500


# Create the Flask application instance
app = create_app()

# Configure error handlers
_configure_error_handlers(app)


if __name__ == '__main__':
    """
    Development server entry point.
    
    This runs the application in development mode with debug enabled.
    In production, use a WSGI server like Gunicorn instead.
    """
    
    # Development server configuration
    HOST = '0.0.0.0'  # Listen on all interfaces for Replit compatibility
    PORT = int(os.environ.get('PORT', 5000))
    DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    logger.info(f"Starting AEO Optimizer development server on {HOST}:{PORT}")
    logger.info(f"Debug mode: {DEBUG}")
    
    # Start the development server
    app.run(
        host=HOST,
        port=PORT,
        debug=DEBUG,
        threaded=True  # Enable threading for background query processing
    )