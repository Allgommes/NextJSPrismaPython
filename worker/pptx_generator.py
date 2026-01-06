"""
PowerPoint Generation Service
Handles the creation of PPTX files using python-pptx library
"""

from pptx import Presentation as PPTXPresentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from datetime import datetime
import os
from pathlib import Path


class PPTXGenerator:
    """Service for generating PPTX presentations"""
    
    def __init__(self, output_dir: str = "./presentations"):
        """Initialize PPTX Generator"""
        self.output_dir = output_dir
        Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    def generate(self, presentation_id: int, title: str, slides_data: list) -> str:
        """
        Generate a PPTX presentation
        
        Args:
            presentation_id: ID of the presentation
            title: Title of the presentation
            slides_data: List of slide data dicts with 'header' and 'body_text'
        
        Returns:
            Path to the generated PPTX file
        """
        # Create presentation object
        prs = PPTXPresentation()
        prs.slide_width = Inches(10)
        prs.slide_height = Inches(7.5)
        
        # Add title slide
        self._add_title_slide(prs, title)
        
        # Add content slides
        for slide_data in slides_data:
            self._add_content_slide(prs, slide_data.get('header', ''), slide_data.get('body_text', ''))
        
        # Save presentation
        filename = f"presentation_{presentation_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pptx"
        filepath = os.path.join(self.output_dir, filename)
        prs.save(filepath)
        
        return filepath
    
    def _add_title_slide(self, prs: PPTXPresentation, title: str):
        """Add a title slide to the presentation"""
        slide_layout = prs.slide_layouts[0]  # Title Slide layout
        slide = prs.slides.add_slide(slide_layout)
        
        title_shape = slide.shapes.title
        subtitle_shape = slide.placeholders[1]
        
        title_shape.text = title
        subtitle_shape.text = f"Generated on {datetime.now().strftime('%Y-%m-%d')}"
    
    def _add_content_slide(self, prs: PPTXPresentation, header: str, body_text: str):
        """Add a content slide to the presentation"""
        slide_layout = prs.slide_layouts[1]  # Title and Content layout
        slide = prs.slides.add_slide(slide_layout)
        
        # Set title
        title_shape = slide.shapes.title
        title_shape.text = header
        
        # Set body content
        body_shape = slide.placeholders[1]
        text_frame = body_shape.text_frame
        text_frame.clear()
        text_frame.word_wrap = True
        
        # Add paragraphs
        p = text_frame.paragraphs[0]
        p.text = body_text
        p.font.size = Pt(14)
        p.level = 0
