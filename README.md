# Royal Caribbean Luggage Tag Duplicator & Consolidator

A local, lightweight, and modern Flask web application designed for cruisers to consolidate and duplicate Royal Caribbean luggage tags side-by-side onto a single printed sheet. 

By packing tags flush side-by-side, it minimizes the number of paper cuts needed to separate them, makes them slightly thinner if required, and automatically overlays custom guest names onto the tags in the correct font styling and color.

## Features
- **Consolidation**: Fits up to 6 luggage tags on a single page.
- **Dynamic Sizing**: Option to keep the original width (centering 3 or 4 tags) or squeeze them slightly thinner to fit up to 6 tags.
- **Custom Name Overlays**: Input a guest name which is automatically capitalized, centered, and rendered in navy blue Helvetica-Bold right under the "Guest Name:" section.
- **Flush Edge Optimization**: Tags are placed edge-to-edge to minimize the number of paper cuts.
- **Cut Guidelines**: Toggle light grey dotted divider lines between tags to assist in precise cutting.
- **Live Visual Preview**: Features a real-time web-page preview that re-renders dynamically as you change names, quantities, or options.
- **Fast PDF Compilation**: Powered by PyMuPDF (`fitz`), preserving 100% of vector graphics, barcodes, colors, and text quality without rasterizing.

## Installation & Setup

1. Make sure Python 3.11+ is installed.
2. Clone this repository and navigate to the project directory:
   ```bash
   git clone <your-repository-url>
   cd RoyalCaribbeanLuggageTagDuplicator
   ```
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Web Application

To launch the local web server, run:
```bash
python app.py
```

Then, open your browser and navigate to:
[http://127.0.0.1:5000](http://127.0.0.1:5000)

## Running Automated Tests

To run the test suite and verify PDF layout mathematics:
```bash
python -m unittest tests/test_pdf_processing.py
```
