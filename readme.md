
📄 Printed Text Scanner - GUI OCR Application
<div align="center">
https://img.shields.io/badge/python-3.9%252B-blue
https://img.shields.io/badge/platform-windows%2520%257C%2520macos%2520%257C%2520linux-lightgrey
https://img.shields.io/badge/license-MIT-green
https://img.shields.io/badge/opencv-4.9-orange
https://img.shields.io/badge/tesseract--ocr-5.3-yellow
https://img.shields.io/badge/GUI-Tkinter%2520%257C%2520Streamlit-ff69b4

A professional desktop application for extracting printed text from images and live camera feeds using Optical Character Recognition (OCR)

</div>
✨ Features
📸 Image Input Methods
File Upload: Load images in multiple formats (JPG, PNG, BMP, TIFF, GIF)

Live Camera: Real-time webcam feed with capture functionality

Direct Capture: Instant snapshots from camera

🔍 Advanced OCR Capabilities
Multi-language Support: English, Spanish, French, German, Japanese, Chinese

ROI Selection: Focus OCR on specific regions of interest with interactive drawing

Text Detection Overlay: Visual bounding boxes around detected text

Image Preprocessing: Automatic enhancement for optimal OCR accuracy

Confidence Filtering: Display only high-confidence text detections

🎯 User Interface
Modern GUI: Clean, intuitive Tkinter-based desktop application

Real-time Preview: Live display of images and OCR results

Statistics Panel: Character, word, and line counts

Status Updates: Real-time progress indicators

Responsive Design: Adapts to window resizing

💾 Export & Save Options
Text Export: Save extracted text as TXT or Markdown files

Image Export: Save processed images with bounding boxes

Clipboard Integration: Copy text to system clipboard

Batch Processing: Process multiple images sequentially

⚙️ Technical Features
Thread-Safe OCR: Non-blocking GUI during processing

Error Handling: Comprehensive error messages and recovery

Configurable Settings: Adjustable OCR parameters

Cross-Platform: Works on Windows, macOS, and Linux

🚀 Quick Installation
Prerequisites
Python 3.9+ and Anaconda/Miniconda

Tesseract OCR Engine (installation instructions below)

Step-by-Step Setup
bash
# 1. Clone or download the project
git clone https://github.com/yourusername/text-scanner.git
cd text-scanner

# 2. Create conda environment (Recommended)
conda env create -f environment.yml
conda activate text_scanner

# 3. Install Tesseract (see OS-specific instructions below)
# 4. Run the application
python main.py
📦 System Requirements
Python Dependencies
PyTesseract 0.3.10 - Python wrapper for Tesseract OCR

OpenCV 4.9 - Computer vision and image processing

Pillow 10.1 - Image manipulation library

NumPy 1.26 - Numerical computing

Tkinter - GUI framework (included with Python)

Tesseract OCR Installation
Windows
Download installer from UB Mannheim Tesseract

Run installer (default: C:\Program Files\Tesseract-OCR)

The application will auto-detect or you can set path in settings

macOS
bash
# Using Homebrew
brew install tesseract

# Using Conda
conda install -c conda-forge tesseract
Linux (Ubuntu/Debian)
bash
sudo apt-get update
sudo apt-get install tesseract-ocr
sudo apt-get install libtesseract-dev
🖥️ How to Use
Basic Workflow
Launch: Run python main.py

Load Image: Use "Load Image" button or "Start Camera"

Select Area: Draw ROI (Region of Interest) if needed

Configure: Choose language and settings

Process: Click "RUN OCR"

Export: Save results or copy to clipboard

Detailed Features
1. Image Loading
text
Methods:
- File Browser: Supports JPG, PNG, BMP, TIFF
- Camera Feed: Real-time webcam view
- Drag & Drop: Coming soon
2. ROI Selection
Click "Select ROI" button

Click and drag on image to define area

Only selected region will be processed

Clear with "Clear ROI" button

3. OCR Configuration
python
# Supported Languages:
# eng - English (default)
# spa - Spanish
# fra - French
# deu - German
# jpn - Japanese
# chi_sim - Chinese Simplified
4. Results Management
Text displayed in scrollable panel

Statistics automatically calculated

Export options for text and images

Overlay toggle for visual verification

🗂️ Project Structure
text
text-scanner/
├── main.py                    # Main Tkinter application
├── streamlit_app.py           # Alternative web interface
├── environment.yml            # Conda environment specification
├── requirements.txt           # PIP dependencies
├── setup.py                   # Package installation
├── install_windows.bat        # Windows setup script
├── LICENSE                    # MIT License
└── README.md                  # This documentation

utils/                         # Utility modules
├── __init__.py
├── image_processing.py        # Image enhancement functions
├── ocr_utils.py              # OCR helper functions
└── camera_handler.py         # Camera management

tests/                        # Test suite
├── test_ocr.py
├── test_image_processing.py
└── test_gui.py

examples/                     # Sample images
├── sample_document.jpg
├── multi_language.png
└── camera_capture.jpg
🧪 Testing & Verification
Quick Test
python
# Verify installation
python -c "import pytesseract; print(f'Tesseract version: {pytesseract.get_tesseract_version()}')"
Run Tests
bash
# Basic functionality test
python -m pytest tests/

# Specific module tests
python tests/test_ocr.py
python tests/test_image_processing.py
🐛 Troubleshooting
Common Issues & Solutions
Issue	Solution
Tesseract not found	Set path: pytesseract.pytesseract.tesseract_cmd = '/usr/bin/tesseract'
Camera not working	Check permissions, try index 0 or 1 in cv2.VideoCapture()
GUI freezes during OCR	Application uses threading; ensure no other heavy processes
Poor OCR accuracy	Use ROI selection, ensure good lighting, try image preprocessing
Missing languages	Install additional Tesseract language packs
Error Messages
"No image loaded": Load an image first

"Camera not accessible": Check camera permissions

"Tesseract not installed": Install Tesseract OCR

"OCR failed": Check image quality and language settings

📊 Performance Tips
For Best OCR Results:

Use high-contrast images

Select specific ROI instead of whole image

Choose correct language setting

Enable text overlay for verification

Optimization:

Process smaller images for faster results

Use ROI to exclude irrelevant areas

Adjust confidence threshold if needed

Memory Management:

Clear ROI after processing

Close camera when not in use

Restart application if processing many large images

🔄 Alternative: Web Interface
For a web-based experience, use the Streamlit version:

bash
# Install additional dependency
pip install streamlit

# Run web app
streamlit run streamlit_app.py
Web Features:

Browser-based interface

Mobile responsive

Real-time camera feed

Instant OCR results

No installation required (server-based)

📈 Roadmap & Future Features
Planned Enhancements
Batch Processing: Multiple images at once

PDF Support: Direct PDF to text conversion

Cloud OCR: Google Vision API integration

Translation: Integrated text translation

Text-to-Speech: Audio output of extracted text

Formatting Preservation: Maintain original text layout

Custom Training: Train on specific fonts/styles

Plugin System: Extensible architecture

Current Version: 1.0.0
✅ Basic OCR functionality

✅ GUI interface with Tkinter

✅ Camera integration

✅ ROI selection

✅ Multi-language support

✅ Export capabilities

🤝 Contributing
Contributions are welcome! Please follow these steps:

Fork the repository

Create a feature branch (git checkout -b feature/AmazingFeature)

Commit changes (git commit -m 'Add AmazingFeature')

Push to branch (git push origin feature/AmazingFeature)

Open a Pull Request

Development Setup
bash
# Clone with development dependencies
git clone https://github.com/yourusername/text-scanner.git
cd text-scanner

# Create development environment
conda env create -f environment-dev.yml

# Install pre-commit hooks
pre-commit install
📄 License
This project is licensed under the MIT License - see the LICENSE file for details.

🙏 Acknowledgments
Tesseract OCR by Google for the powerful OCR engine

OpenCV community for computer vision libraries

Python community for extensive library support

Contributors who help improve this project

📞 Support
For issues, questions, or suggestions:

📧 Email: your.email@example.com

🐛 GitHub Issues: Report a Bug

💬 Discussions: Join Discussion

<div align="center">
Made with ❤️ using Python, OpenCV, and Tesseract

If you find this project useful, please consider giving it a ⭐ on GitHub!

</div>