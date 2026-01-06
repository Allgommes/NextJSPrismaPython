"""
Schemas for request/response validation (simplified without Pydantic)
"""

from typing import Optional, List, Dict, Any
from datetime import datetime


def validate_slide_content(data: Dict[str, Any]) -> bool:
    """Validate slide content"""
    required = ['slide_number', 'header', 'body_text']
    return all(key in data for key in required)


def validate_presentation_create(data: Dict[str, Any]) -> bool:
    """Validate presentation creation"""
    required = ['user_id', 'title']
    return all(key in data for key in required)


def validate_presentation_response(data: Dict[str, Any]) -> bool:
    """Validate presentation response"""
    required = ['id', 'user_id', 'title']
    return all(key in data for key in required)


def validate_generate_request(data: Dict[str, Any]) -> bool:
    """Validate generate request"""
    required = ['presentation_id']
    return all(key in data for key in required)


class GenerateRequestSchema:
    """Generate request schema"""
    @staticmethod
    def validate(data):
        return validate_generate_request(data)


class GenerateResponseSchema:
    """Generate response schema"""
    @staticmethod
    def create(presentation_id: int, status: str):
        return {
            "presentation_id": presentation_id,
            "status": status,
            "message": "Presentation generation started"
        }
