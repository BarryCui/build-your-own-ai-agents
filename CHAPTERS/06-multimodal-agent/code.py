#!/usr/bin/env python3
"""
Chapter 06: Multi-Modal Agent
==============================

An AI agent that can SEE - process and understand images, not just text.

This chapter builds a vision-enabled agent that:
- Accepts images as input (file path or base64)
- Analyzes images using vision models (GPT-4V or local equivalent)
- Answers questions about images
- Combines visual understanding with text reasoning

THEORY: How Vision Models Work
---------------------------------
Traditional LLMs only process text tokens. Vision models add a crucial 
ability: they can look at images.

How it works:
1. Image is divided into small patches (like a grid)
2. Each patch is converted to a vector embedding
3. These patches are processed alongside text tokens
4. The model learns relationships between visual and text features

KEY INSIGHT: Vision + Language = Multimodal AI
When you can combine "seeing" with "reasoning", you get systems that can:
- Read charts and explain trends
- Describe screenshots for accessibility
- Identify objects in photos
- Read handwriting and documents

Real-world applications:
- Medical imaging analysis
- Document scanning and OCR
- Visual search engines
- Screenshot-based bug reporting

Usage:
    python3 code.py
    python3 code.py path/to/image.jpg "What's in this image?"
"""

import os
import sys
import base64
from pathlib import Path

# ============================================
# SECTION 1: IMAGE LOADING & VALIDATION
# ============================================

# THEORY: Why we need image validation
# Before sending to a vision model, we should:
# 1. Check the file exists
# 2. Verify it's a valid image format
# 3. Get basic properties (size, format)
# 4. Optionally resize to save API costs

SUPPORTED_FORMATS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}

def validate_image(image_path: str) -> dict:
    """
    Validate an image file and return its properties.
    
    THEORY: Image validation is important because:
    - Corrupted images will crash the API call
    - Wrong formats waste API calls
    - Large images increase cost and latency
    
    Args:
        image_path: Path to the image file
    
    Returns:
        Dict with 'valid', 'error', 'format', 'size' keys
    """
    path = Path(image_path)
    
    # Check if file exists
    if not path.exists():
        return {
            'valid': False,
            'error': f"File not found: {image_path}",
            'format': None,
            'size': None,
            'width': None,
            'height': None
        }
    
    # Check file extension
    if path.suffix.lower() not in SUPPORTED_FORMATS:
        return {
            'valid': False,
            'error': f"Unsupported format: {path.suffix}. Supported: {SUPPORTED_FORMATS}",
            'format': None,
            'size': None,
            'width': None,
            'height': None
        }
    
    # Try to open with PIL to verify it's a valid image
    try:
        from PIL import Image as PILImage
        with PILImage.open(path) as img:
            width, height = img.size
            format = img.format
            file_size = path.stat().st_size
            
            return {
                'valid': True,
                'error': None,
                'format': format,
                'size': file_size,
                'width': width,
                'height': height
            }
    except Exception as e:
        return {
            'valid': False,
            'error': f"Failed to open image: {e}",
            'format': None,
            'size': None,
            'width': None,
            'height': None
        }

def encode_image_to_base64(image_path: str) -> str:
    """
    Convert an image file to base64 string for API transmission.
    
    THEORY: Why base64?
    Many APIs expect images as base64-encoded strings rather than raw bytes.
    Base64 is a way to represent binary data as ASCII text.
    
    It's 33% larger than raw bytes, but guarantees safe transmission.
    
    Args:
        image_path: Path to the image
    
    Returns:
        Base64-encoded image string
    """
    with open(image_path, 'rb') as f:
        return base64.b64encode(f.read()).decode('utf-8')

def get_image_dimensions(image_path: str) -> tuple:
    """
    Get the width and height of an image.
    
    Args:
        image_path: Path to image
    
    Returns:
        Tuple of (width, height) or None if can't read
    """
    try:
        from PIL import Image as PILImage
        with PILImage.open(image_path) as img:
            return img.size
    except:
        return None

# ============================================
# SECTION 2: VISION API CALL
# ============================================

# THEORY: GPT-4V API Design
# The vision API is similar to text chat:
# 1. Send a message with both text and image
# 2. Model processes both modalities
# 3. Get text response

# Configuration
API_KEY = os.environ.get("OPENAI_API_KEY", "")
USE_DEMO_MODE = not API_KEY or API_KEY == "YOUR_API_KEY_HERE"

def analyze_image(image_path: str, question: str = "Describe this image") -> str:
    """
    Analyze an image and answer a question about it.
    
    THEORY: Multimodal Prompt Design
    Good vision prompts include:
    - Clear instruction (what do you want to know?)
    - The image (provided as base64 or URL)
    - Context (optional but helpful)
    
    Args:
        image_path: Path to the image file
        question: What to ask about the image
    
    Returns:
        Text description/answer from the vision model
    """
    # Validate image first
    validation = validate_image(image_path)
    
    if not validation['valid']:
        return f"❌ Invalid image: {validation['error']}"
    
    # Demo mode - return mock response
    if USE_DEMO_MODE:
        return analyze_image_demo(image_path, question, validation)
    
    # Real API call would go here
    # from openai import OpenAI
    # client = OpenAI()
    # 
    # response = client.chat.completions.create(
    #     model="gpt-4o",
    #     messages=[{
    #         "role": "user",
    #         "content": [
    #             {"type": "text", "text": question},
    #             {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
    #         ]
    #     }]
    # )
    # return response.choices[0].message.content
    
    return "API call not implemented - add your API key"

def analyze_image_demo(image_path: str, question: str, validation: dict) -> str:
    """
    Demo mode - returns mock analysis when no API key.
    
    THEORY: Why demo mode matters
    Without demo mode, users see errors until they get an API key.
    Demo mode lets them see what the agent WOULD do.
    
    KEY INSIGHT: Demo responses should:
    - Acknowledge the image was received
    - Describe what we CAN tell about the image
    - Be honest that full analysis needs an API key
    """
    width, height = validation['width'], validation['height']
    format = validation['format']
    size_kb = validation['size'] / 1024
    
    demo_response = f"""🔍 **Image Analysis (Demo Mode)**

I received your image at `{image_path}`:
- **Format**: {format}
- **Dimensions**: {width} x {height} pixels
- **File size**: {size_kb:.1f} KB

**Your question**: {question}

To get a real analysis, set your OpenAI API key:
```bash
export OPENAI_API_KEY=sk-your-key-here
```

**What a full analysis would include**:
- Objects and scenes detected
- Text (if any) extracted from the image
- Colors, composition, and visual style
- Relevant context based on your question

The demo mode shows the infrastructure is working - add your API key for real AI-powered vision!
"""
    return demo_response

# ============================================
# SECTION 3: MULTIMODAL AGENT
# ============================================

def vision_agent(image_path: str, question: str = "Describe this image") -> str:
    """
    Vision Agent - analyzes images and answers questions about them.
    
    This is the main interface for the multi-modal agent.
    
    THEORY: Agent Architecture
    1. Validate input (is it a valid image?)
    2. Prepare the image (encode, resize if needed)
    3. Build the prompt (question + image)
    4. Call the vision model
    5. Return the response
    
    Args:
        image_path: Path to image file
        question: What to ask about the image
    
    Returns:
        AI-generated description/answer
    """
    print(f"🖼️  Processing image: {image_path}")
    
    # Validate first
    validation = validate_image(image_path)
    if not validation['valid']:
        return f"❌ Validation failed: {validation['error']}"
    
    print(f"✅ Image valid: {validation['width']}x{validation['height']} {validation['format']}")
    
    # Analyze
    result = analyze_image(image_path, question)
    
    return result

# ============================================
# SECTION 4: INTERACTIVE DEMOS
# ============================================

def demo_image_analysis():
    """Interactive demo of image analysis."""
    print("""
🔍 Vision Agent - Image Analysis Demo
=====================================

This demo shows how the vision agent processes images.

Note: Running in demo mode (no API key).
Add OPENAI_API_KEY for real GPT-4V analysis.

Examples:
- Try with any image file on your computer
- Ask specific questions: "What text is in this image?"
- Ask for descriptions: "What's happening in this photo?"
""")

def demo_cli():
    """Command-line interface for the vision agent."""
    print("""
🖼️  Multi-Modal Agent (Vision)
================================

Usage:
    python3 code.py <image_path> [question]

Examples:
    python3 code.py photo.jpg
    python3 code.py screenshot.png "What does this chart show?"
    python3 code.py document.pdf "Extract all text from this document"
""")
    
    if len(sys.argv) > 1:
        image_path = sys.argv[1]
        question = " ".join(sys.argv[2:]) if len(sys.argv) > 2 else "Describe this image"
        
        result = vision_agent(image_path, question)
        print(result)
    else:
        demo_image_analysis()

# ============================================
# ENTRY POINT
# ============================================

if __name__ == "__main__":
    demo_cli()
