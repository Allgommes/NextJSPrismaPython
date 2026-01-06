"""
Flask application for PowerPoint generation
Main entry point for the worker service
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
import os
import logging
import threading
from typing import Dict, Any

from database import SessionLocal, init_db, Presentation, SlideContent, User
from pptx_generator import PPTXGenerator
from schemas import GenerateRequestSchema, GenerateResponseSchema

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
logger.info("Flask application initialized")
# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Configuration
app.config['JSON_SORT_KEYS'] = False
PPTX_OUTPUT_DIR = os.getenv('PPTX_OUTPUT_DIR', './presentations')

# Initialize database on startup
try:
    init_db()
    logger.info("Database initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize database: {e}")

# Initialize PPTX generator
pptx_gen = PPTXGenerator(output_dir=PPTX_OUTPUT_DIR)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'pptx-generator-api',
        'version': '1.0.0'
    }), 200


@app.route('/generate', methods=['POST'])
def generate_presentation():
    """
    Generate a PowerPoint presentation
    
    Request body:
    {
        "presentation_id": int
    }
    
    Response:
    {
        "presentation_id": int,
        "status": "COMPLETED" | "FAILED",
        "message": str,
        "file_url": str (optional),
        "error_message": str (optional)
    }
    """
    db = SessionLocal()
    
    try:
        # Validate request
        data = request.get_json()
        if not data or 'presentation_id' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing presentation_id in request body'
            }), 400
        
        presentation_id = data['presentation_id']
        
        # Fetch presentation from database
        presentation = db.query(Presentation).filter(
            Presentation.id == presentation_id
        ).first()
        
        if not presentation:
            return jsonify({
                'status': 'error',
                'message': f'Presentation {presentation_id} not found'
            }), 404
        
        # Update status to PROCESSING
        presentation.status = 'PROCESSING'
        db.commit()
        
        # Fetch slide contents
        slides = db.query(SlideContent).filter(
            SlideContent.presentation_id == presentation_id
        ).order_by(SlideContent.slide_number).all()
        
        # Convert slides to list of dicts
        slides_data = [
            {
                'header': slide.header,
                'body_text': slide.body_text
            }
            for slide in slides
        ]
        
        # Generate PPTX in background thread
        thread = threading.Thread(
            target=_generate_pptx_async,
            args=(presentation_id, presentation.title, slides_data, db)
        )
        thread.start()
        
        return jsonify({
            'presentation_id': presentation_id,
            'status': 'PROCESSING',
            'message': 'Presentation generation started. Please check status later.'
        }), 202
        
    except Exception as e:
        logger.error(f"Error in /generate endpoint: {e}", exc_info=True)
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500
    finally:
        db.close()


@app.route('/presentations/<int:presentation_id>/status', methods=['GET'])
def get_presentation_status(presentation_id: int):
    """Get the status of a presentation"""
    db = SessionLocal()
    
    try:
        presentation = db.query(Presentation).filter(
            Presentation.id == presentation_id
        ).first()
        
        if not presentation:
            return jsonify({
                'status': 'error',
                'message': f'Presentation {presentation_id} not found'
            }), 404
        
        return jsonify({
            'presentation_id': presentation.id,
            'status': presentation.status,
            'file_url': presentation.file_url,
            'error_message': presentation.error_message,
            'created_at': presentation.created_at.isoformat(),
            'updated_at': presentation.updated_at.isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Error in /presentations/<id>/status endpoint: {e}", exc_info=True)
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500
    finally:
        db.close()


@app.route('/presentations', methods=['POST'])
def create_presentation():
    """
    Create a new presentation
    
    Request body:
    {
        "user_id": int,
        "title": str
    }
    """
    db = SessionLocal()
    
    try:
        data = request.get_json()
        if not data or 'user_id' not in data or 'title' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing required fields: user_id, title'
            }), 400
        
        # Check if user exists
        user = db.query(User).filter(User.id == data['user_id']).first()
        if not user:
            return jsonify({
                'status': 'error',
                'message': f'User {data["user_id"]} not found'
            }), 404
        
        # Create presentation
        presentation = Presentation(
            user_id=data['user_id'],
            title=data['title'],
            status='PENDING'
        )
        db.add(presentation)
        db.commit()
        db.refresh(presentation)
        
        return jsonify({
            'id': presentation.id,
            'user_id': presentation.user_id,
            'title': presentation.title,
            'status': presentation.status,
            'created_at': presentation.created_at.isoformat()
        }), 201
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error in /presentations POST endpoint: {e}", exc_info=True)
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500
    finally:
        db.close()


@app.route('/presentations/<int:presentation_id>/slides', methods=['POST'])
def add_slide_content(presentation_id: int):
    """
    Add slide content to a presentation
    
    Request body:
    {
        "slide_number": int,
        "header": str,
        "body_text": str
    }
    """
    db = SessionLocal()
    
    try:
        data = request.get_json()
        if not data or 'slide_number' not in data or 'header' not in data or 'body_text' not in data:
            return jsonify({
                'status': 'error',
                'message': 'Missing required fields: slide_number, header, body_text'
            }), 400
        
        # Check if presentation exists
        presentation = db.query(Presentation).filter(
            Presentation.id == presentation_id
        ).first()
        if not presentation:
            return jsonify({
                'status': 'error',
                'message': f'Presentation {presentation_id} not found'
            }), 404
        
        # Create slide content
        slide = SlideContent(
            presentation_id=presentation_id,
            slide_number=data['slide_number'],
            header=data['header'],
            body_text=data['body_text']
        )
        db.add(slide)
        db.commit()
        db.refresh(slide)
        
        return jsonify({
            'id': slide.id,
            'presentation_id': slide.presentation_id,
            'slide_number': slide.slide_number,
            'header': slide.header,
            'body_text': slide.body_text,
            'created_at': slide.created_at.isoformat()
        }), 201
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error in /presentations/<id>/slides POST endpoint: {e}", exc_info=True)
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500
    finally:
        db.close()


def _generate_pptx_async(presentation_id: int, title: str, slides_data: list, db_session=None):
    """
    Generate PPTX in a separate thread
    
    Args:
        presentation_id: ID of the presentation
        title: Title of the presentation
        slides_data: List of slide data
        db_session: Database session (optional, creates new one if not provided)
    """
    db = db_session or SessionLocal()
    
    try:
        # Generate PPTX file
        file_path = pptx_gen.generate(presentation_id, title, slides_data)
        
        # Update presentation with file URL
        presentation = db.query(Presentation).filter(
            Presentation.id == presentation_id
        ).first()
        
        if presentation:
            presentation.status = 'COMPLETED'
            presentation.file_url = file_path
            presentation.error_message = None
            db.commit()
            logger.info(f"Presentation {presentation_id} generated successfully: {file_path}")
        
    except Exception as e:
        logger.error(f"Error generating PPTX for presentation {presentation_id}: {e}", exc_info=True)
        
        # Update presentation with error
        presentation = db.query(Presentation).filter(
            Presentation.id == presentation_id
        ).first()
        
        if presentation:
            presentation.status = 'FAILED'
            presentation.error_message = str(e)
            db.commit()
    
    finally:
        if db_session is None:
            db.close()


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        'status': 'error',
        'message': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {error}", exc_info=True)
    return jsonify({
        'status': 'error',
        'message': 'Internal server error'
    }), 500


if __name__ == '__main__':
    logger.info("Starting PPTX Generator API server...")
    app.run(host='0.0.0.0', port=5000, debug=os.getenv('FLASK_DEBUG', 'False') == 'True')
