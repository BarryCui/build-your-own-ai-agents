# Chapter 6: Multi-Modal Agent

> **Difficulty:** ⭐⭐⭐ Advanced  
> **Status:** ✅ Ready (Bug Fixed)  
> **Time to Complete:** ~45 minutes  

## 🎯 Overview

In this chapter, you'll build a **Multi-Modal Agent** — an AI system that can understand and process images, audio, and text together. While most LLMs work with text alone, multi-modal models like GPT-4V can "see" images, analyze them, and discuss them in natural language.

This opens up powerful applications: AI that can read charts, analyze screenshots, describe photos, read handwritten text, understand diagrams, and even interpret medical images.

## 🧠 What You'll Learn

- How vision models process images (encoding, attention, output)
- How to send images to OpenAI's vision API
- How to build prompts that combine text and images
- Image preprocessing and validation
- Real-world applications of multi-modal AI
- Handling missing/invalid images gracefully

---

## 📚 Theory Section: How Vision Models Work

### What Are Multi-Modal Models?

Traditional LLMs are text-only: they take text tokens as input and produce text tokens as output. Multi-modal models extend this by accepting multiple types of inputs (images, audio, video) and can reason across all of them.

The key breakthrough was training a single model to understand both images and text:

```
Traditional LLM:     Text → Text
Multi-Modal LLM:     Image + Text → Text
```

### How GPT-4V Processes Images

When you send an image to GPT-4V, it goes through several stages:

```
┌─────────────────────────────────────────────────────────────────────┐
│                    GPT-4V Image Processing                           │
│                                                                      │
│  Input Image                                                         │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Stage 1: Image Preprocessing                                    │  │
│  │                                                                  │  │
│  │ 1. Resize image to a standard size (max 2048x2048)             │  │
│  │ 2. Split into smaller patches (e.g., 512x512 tiles)            │  │
│  │ 3. Convert each patch to a tensor of numbers                    │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Stage 2: Vision Encoding                                        │  │
│  │                                                                  │  │
│  │ A vision transformer (ViT) processes each patch:                │  │
│  │                                                                  │  │
│  │  Patch → Linear Projection → Transformer Blocks                 │  │
│  │                                                              │  │
│  │ Each block applies self-attention:                             │  │
│  │ • Which parts of the image relate to each other                │  │
│  │ • Spatial relationships between objects                        │  │
│  │ • Cross-patch dependencies                                     │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Stage 3: Cross-Modal Fusion                                    │  │
│  │                                                                  │  │
│  │ Image features are projected into the LLM's token space:       │  │
│  │                                                                  │  │
│  │  Image Embeddings + Text Embeddings → Unified Representation   │  │
│  │                                                                  │  │
│  │ Now the LLM can reason about BOTH image and text together!     │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  ┌────────────────────────────────────────────────────────────────┐  │
│  │ Stage 4: Text Generation                                       │  │
│  │                                                                  │  │
│  │ The LLM generates text tokens, attending to:                   │  │
│  │ • The user's question / prompt                                  │  │
│  │ • The visual features from the image                           │  │
│  │ • Both simultaneously                                          │  │
│  └────────────────────────────────────────────────────────────────┘  │
│       ↓                                                              │
│  Final Text Response                                                  │
└─────────────────────────────────────────────────────────────────────┘
```

### Vision Encoder: How Images Become Numbers

A Vision Transformer (ViT) converts images to embeddings:

```python
# Simplified concept of how vision encoding works
image = load_image("photo.jpg")
patches = split_into_patches(image, patch_size=16)  # 16x16 pixel patches

for patch in patches:
    # Each patch becomes a vector of numbers
    patch_vector = linear_projection(flatten(patch))  # e.g., 768-dim vector
    
    # Transformer processes patches with self-attention
    # (which patches relate to which other patches)
    processed_patch = transformer_block(patch_vector)
    
    image_embeddings.append(processed_patch)
```

### Why Images Need Special Handling

Unlike text, images:
1. **Are large** — A 1024x1024 image has 1M pixels. You can't send every pixel as a token.
2. **Have spatial structure** — The position of objects matters.
3. **Have varying resolutions** — High-res images contain more detail.
4. **Have lossy formats** — Compression can introduce artifacts.

The vision API handles this by:
- **Resizing** large images to fit within token limits
- **Splitting** images into patches for high-detail analysis
- **Compressing** image data into efficient representations

### The Base64 Encoding Requirement

The GPT-4V API requires images as base64-encoded strings:

```python
import base64

# Read image as binary
with open("photo.jpg", "rb") as f:
    image_bytes = f.read()

# Convert to base64 string
base64_string = base64.b64encode(image_bytes).decode("utf-8")

# Format: data:image/jpeg;base64,<base64_string>
image_url = f"data:image/jpeg;base64,{base64_string}"
```

The `data:image/jpeg;base64,` prefix tells the API:
- The format (image/jpeg)
- That it's base64 encoded
- The actual image data

### Image Detail Levels

When calling the vision API, you can specify detail level:

| Detail Level | Behavior | Token Cost |
|-------------|---------|-----------|
| `low` | Fast, lower detail | Fewer tokens |
| `high` | Thorough, high detail | More tokens |
| `auto` | Model decides | Varies |

```python
response = client.chat.completions.create(
    model="gpt-4-vision-preview",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "What's in this image?"},
            {"type": "image_url", "image_url": {
                "url": f"data:image/jpeg;base64,{base64_image}",
                "detail": "high"  # or "low" or "auto"
            }}
        ]
    }]
)
```

### Limitations of Vision Models

| Limitation | Description |
|------------|-------------|
| **Image Size** | Keep under 20MB total request size |
| **Fine Text** | Very small text may be unreadable |
| **Context Window** | Images compete with text for tokens |
| **Hallucination** | Model may "see" things that aren't there |
| **Cost** | Vision API is significantly more expensive than text-only |

---

## 📖 The Code Explained (Line-by-Line)

### 1. Dependencies and Setup

```python
# Pillow for image properties
try:
    from PIL import Image as PILImage
except ImportError:
    PILImage = None

from openai import OpenAI

API_KEY = os.environ.get("OPENAI_API_KEY", "YOUR_API_KEY_HERE")

if OPENAI_AVAILABLE and API_KEY != "YOUR_API_KEY_HERE":
    client = OpenAI(api_key=API_KEY)
else:
    client = None
```

**Purpose:**
- `PIL/Pillow` reads image metadata (dimensions, format, mode)
- OpenAI client for API calls
- Graceful degradation if PIL not installed

### 2. Image Validation

```python
SUPPORTED_IMAGE_FORMATS = ["jpeg", "jpg", "png", "gif", "webp"]
MAX_IMAGE_SIZE = 20 * 1024 * 1024  # 20MB

def validate_image(image_path: str) -> dict:
    """
    Validate an image file before processing.
    
    Returns:
        dict with 'valid' (bool) and 'error' (str or None) keys
    """
    path = Path(image_path)
    
    # Check if file exists
    if not path.exists():
        return {"valid": False, "error": f"File not found: {image_path}"}
    
    # Check file extension
    ext = path.suffix.lstrip(".").lower()
    if ext not in SUPPORTED_IMAGE_FORMATS:
        return {
            "valid": False,
            "error": f"Unsupported format: {ext}. Supported: {', '.join(SUPPORTED_IMAGE_FORMATS)}"
        }
    
    # Check file size
    file_size = path.stat().st_size
    if file_size > MAX_IMAGE_SIZE:
        return {
            "valid": False,
            "error": f"Image too large: {file_size / (1024*1024):.1f}MB. Max: {MAX_IMAGE_SIZE / (1024*1024):.0f}MB"
        }
    
    return {"valid": True, "error": None}
```

**Key checks:**
1. File exists (not missing)
2. Extension is supported (not corrupt/wrong type)
3. File size is under 20MB limit

### 3. Base64 Encoding

```python
def encode_image_to_base64(image_path: str) -> str:
    """
    Convert an image file to a base64 string for API transmission.
    
    The GPT-4 Vision API expects images as base64-encoded strings.
    This function reads the file and converts it to the required format.
    """
    with open(image_path, "rb") as image_file:
        # Read binary content and encode to base64
        # decode("utf-8") converts bytes to string for JSON transmission
        return base64.b64encode(image_file.read()).decode("utf-8")
```

**Note:** The API accepts images up to 20MB total request size. For very large images, resize before encoding.

### 4. MIME Type Detection

```python
def get_mime_type(image_path: str) -> str:
    """Get the MIME type for an image based on its extension."""
    ext = Path(image_path).suffix.lstrip(".").lower()
    
    mime_types = {
        "jpeg": "image/jpeg",
        "jpg": "image/jpeg",
        "png": "image/png",
        "gif": "image/gif",
        "webp": "image/webp"
    }
    
    return mime_types.get(ext, "image/jpeg")
```

**Purpose:** The API needs to know the image format to properly decode the base64 data.

### 5. Image Analysis

```python
def analyze_image(image_path: str, question: str) -> str:
    """
    Send an image to GPT-4 Vision and get a response.
    """
    # Validate the image first
    validation = validate_image(image_path)
    if not validation["valid"]:
        return f"Error: {validation['error']}"
    
    # Use demo response if no API key
    if not client:
        return get_demo_response(question, image_path)
    
    try:
        # Encode the image
        base64_image = encode_image_to_base64(image_path)
        mime_type = get_mime_type(image_path)
        
        # Create the vision API request
        response = client.chat.completions.create(
            model="gpt-4-vision-preview",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": question},
                    {"type": "image_url", "image_url": {
                        "url": f"data:{mime_type};base64,{base64_image}",
                        "detail": "high"
                    }}
                ]
            }],
            max_tokens=500,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        return f"Error analyzing image: {str(e)}"
```

### 6. Vision Agent (Main Function)

```python
def vision_agent(image_path: str, question: str = "Describe this image.") -> str:
    """
    Multi-Modal Agent - processes images and returns description.
    Uses PIL to get image properties, then analyzes with GPT-4V.
    """
    print(f"🖼️  Processing image: {image_path}", flush=True)
    
    # Validate the image
    validation = validate_image(image_path)
    if not validation['valid']:
        return f"❌ Invalid image: {validation['error']}"
    
    # Get image properties using PIL
    if PILImage:
        try:
            with PILImage.open(image_path) as img:
                properties = f"""✅ Image Properties:
- Format: {img.format}
- Size: {img.width}x{img.height} pixels
- Mode: {img.mode}
- File size: {Path(image_path).stat().st_size:,} bytes
"""
        except Exception as e:
            properties = f"✅ Image Properties: (detailed properties unavailable: {e})\n\n"
    else:
        properties = "✅ Image Properties: (PIL not installed, detailed properties unavailable)\n\n"
    
    # Analyze the image
    analysis = analyze_image(image_path, question)
    
    return properties + analysis
```

---

## 🔧 Key Concepts

### When to Use Low vs. High Detail

```python
# Low detail: Quick overview, low cost
{
    "type": "image_url",
    "image_url": {
        "url": f"data:image/jpeg;base64,{base64_image}",
        "detail": "low"  # Faster, cheaper, less detail
    }
}

# High detail: Full analysis, higher cost
{
    "type": "image_url",
    "image_url": {
        "url": f"data:image/jpeg;base64,{base64_image}",
        "detail": "high"  # Slower, more expensive, more detail
    }
}
```

**Use `low` for:**
- "What is this image of?" (basic description)
- Counting objects
- Large, simple images

**Use `high` for:**
- Reading text in images
- Analyzing charts or diagrams
- Detecting fine details

### Image Preprocessing Best Practices

```python
from PIL import Image
import io

def preprocess_image(image_path: str, max_size: tuple = (1024, 1024)) -> bytes:
    """
    Resize and compress an image for efficient API transmission.
    """
    with Image.open(image_path) as img:
        # Convert to RGB (required for JPEG)
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        
        # Resize if too large
        if img.size[0] > max_size[0] or img.size[1] > max_size[1]:
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        # Save to bytes with compression
        buffer = io.BytesIO()
        img.save(buffer, format='JPEG', quality=85, optimize=True)
        return buffer.getvalue()
```

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install openai python-dotenv Pillow
```

### 2. Set Your API Key

```bash
export OPENAI_API_KEY=sk-your-key-here
```

### 3. Run the Agent

```bash
python code.py
```

### 4. Try It Out

```
🖼️  Processing image: photo.jpg

✅ Image Properties:
- Format: JPEG
- Size: 1920x1080 pixels
- Mode: RGB
- File size: 245,678 bytes

🤖: This image shows a sunset over a beach with palm trees...
```

---

## 🎯 Exercises

### Exercise 1: Build a Receipt Scanner (Easy)
**Goal:** Extract total amount from a receipt image.

```python
def extract_receipt_total(image_path: str) -> str:
    """Use vision API to read the total from a receipt."""
    response = analyze_image(
        image_path,
        "What is the total amount on this receipt? Reply with only the total."
    )
    return response
```

### Exercise 2: Build a Chart Analyzer (Medium)
**Goal:** Analyze a chart and describe the key insights.

```python
def analyze_chart(image_path: str) -> Dict:
    """Analyze a chart and extract key data points."""
    response = analyze_image(
        image_path,
        "Describe this chart in detail. What are the axes? What is the main trend or insight?"
    )
    return {"analysis": response}
```

### Exercise 3: Build a Screenshot Described (Medium)
**Goal:** Describe what's happening in a UI screenshot.

```python
def describe_screenshot(image_path: str) -> str:
    """Describe a screenshot as if explaining it to someone who can't see it."""
    return analyze_image(
        image_path,
        "Describe this screenshot in detail. What app or website is this? What actions might a user take?"
    )
```

### Exercise 4: Build a License Plate Reader (Hard)
**Goal:** Read a license plate from a car image.

```python
def read_license_plate(image_path: str) -> str:
    """Extract license plate number from a car image."""
    response = analyze_image(
        image_path,
        "Read the license plate number from this image. If you can't read it clearly, say so."
    )
    return response
```

### Exercise 5: Build a Medical Image Analyzer (Hard)
**Goal:** Analyze an X-ray or scan with medical context.

```python
def analyze_medical_image(image_path: str, image_type: str) -> str:
    """Analyze a medical image (X-ray, MRI, CT scan) and identify notable findings."""
    context = f"This is a {image_type}. Look for any notable findings or abnormalities."
    response = analyze_image(image_path, context)
    return response
```

---

## 🔧 Troubleshooting Guide

### Problem: "Error: File not found"

**Cause:** The image path is incorrect or the file doesn't exist.

**Fixes:**
1. Verify the path is correct: `ls -la /path/to/image.jpg`
2. Use an absolute path instead of relative: `os.path.abspath()`
3. Check file permissions: `ls -l /path/to/image.jpg`

### Problem: "Unsupported format"

**Cause:** The file extension doesn't match supported formats.

**Fixes:**
1. Convert the image: `PIL.Image.open("image.heic").save("image.jpg")`
2. Supported formats: JPEG, PNG, GIF, WebP

### Problem: "Image too large"

**Cause:** Image exceeds 20MB API limit or is too high resolution.

**Fixes:**
```python
from PIL import Image

# Resize to max 1024x1024
with Image.open("large.jpg") as img:
    img.thumbnail((1024, 1024))
    img.save("small.jpg", quality=85)
```

### Problem: API returns "Invalid image"

**Cause:** The image file might be corrupt or not actually an image.

**Fixes:**
1. Verify it's a valid image: `file image.jpg`
2. Try re-saving the image in an image editor
3. Check if the file was downloaded correctly

### Problem: "Context length exceeded"

**Cause:** Too many tokens (large image + long prompt).

**Fixes:**
1. Use `detail: "low"` for less detailed processing
2. Resize the image to a smaller size
3. Shorten your question/prompt

### Problem: Model doesn't see fine text

**Cause:** Text is too small in the image.

**Fixes:**
1. Crop the image to just the text area
2. Use `detail: "high"` for maximum resolution
3. Provide context: "This image has small text in the center"

---

## 💡 Extension Ideas

### 1. Multi-Image Comparison
Send multiple images for comparison:

```python
def compare_images(image_paths: List[str], question: str) -> str:
    """Compare multiple images in one request."""
    content = [{"type": "text", "text": question}]
    
    for path in image_paths:
        base64 = encode_image_to_base64(path)
        mime = get_mime_type(path)
        content.append({
            "type": "image_url",
            "image_url": {"url": f"data:{mime};base64,{base64}"}
        })
    
    response = client.chat.completions.create(
        model="gpt-4-vision-preview",
        messages=[{"role": "user", "content": content}]
    )
    return response.choices[0].message.content
```

### 2. Document Scanner with OCR
Combine vision with text extraction:

```python
def scan_document(image_path: str) -> Dict:
    """Extract text and layout from a document image."""
    response = analyze_image(
        image_path,
        """Extract all text from this document.
        Preserve the structure: headings, paragraphs, lists.
        Format as markdown."""
    )
    return {"markdown": response}
```

### 3. Product Recognition
Identify products from images:

```python
def identify_product(image_path: str) -> Dict:
    """Identify a product and find its details."""
    response = analyze_image(
        image_path,
        "What product is in this image? Provide the brand, model if visible, and description."
    )
    return {"product_info": response}
```

### 4. Food/Nutrition Analyzer
Analyze food images for nutrition:

```python
def analyze_food(image_path: str) -> Dict:
    """Estimate nutritional content of food in an image."""
    response = analyze_image(
        image_path,
        "What foods are in this image? Estimate the portion sizes and nutritional content."
    )
    return {"nutrition": response}
```

### 5. Design Feedback
Get AI feedback on UI/UX designs:

```python
def critique_design(image_path: str) -> str:
    """Get feedback on a UI/UX design."""
    return analyze_image(
        image_path,
        "Provide constructive feedback on this design. Consider: layout, color, typography, usability, and accessibility."
    )
```

---

## 🌍 Real-World Use Cases

### 1. Accessibility
- **Seeing AI** (Microsoft): Describes scenes, reads text, identifies products for blind users
- **Be My Eyes**: Connects blind users with sighted volunteers for real-time visual assistance

### 2. Healthcare
- Medical image analysis: X-rays, MRIs, CT scans
- Pathology: Cancer detection in tissue samples
- Dermatology: Skin condition identification
- Ophthalmology: Diabetic retinopathy screening

### 3. Document Processing
- Invoice/receipt scanning and data extraction
- ID document verification (KYC)
- Form processing and data entry automation
- Archive digitization

### 4. E-Commerce
- Product search by image (Google Lens, Amazon visual search)
- Automatic product tagging and categorization
- Visual similarity recommendations
- Counterfeit detection

### 5. Manufacturing & Quality Control
- Defect detection on production lines
- Parts identification and matching
- Assembly verification
- Safety compliance monitoring

---

## 📚 Further Reading

- [OpenAI Vision Guide](https://platform.openai.com/docs/guides/vision) — Official vision API docs
- [GPT-4V System Card](https://cdn.openai.com/papers/GPTV_System_Card.pdf) — Safety and capabilities
- [Vision Transformer (ViT)](https://arxiv.org/abs/2010.11929) — Original ViT paper
- [BLIP-2](https://arxiv.org/abs/2301.12597) — Another vision-language model
- [LLaVA](https://llava-vl.github.io/) — Open-source vision-language model
- [Pillow Documentation](https://pillow.readthedocs.io/) — Image processing in Python

---

## 🚢 Next Steps

Now that your agent can see, consider adding:

1. **Memory** — Remember previous image analyses (Ch07)
2. **Browser automation** — Take screenshots and analyze them (Ch03)
3. **Code execution** — Process data extracted from images (Ch04)
4. **Research** — Find information about objects/places in images (Ch05)
5. **Tool integration** — Combine vision with calculators, search, etc. (Ch02)

---

**[← Back to Main README](../README.md) | [Chapter 7: Memory-Augmented Agent →](../07-memory-agent/)**

**[← Previous Chapter](../05-research-agent/README.md) | [Next Chapter →](../07-memory-agent/README.md)**
