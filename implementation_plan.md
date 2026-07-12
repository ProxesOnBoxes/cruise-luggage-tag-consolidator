# Implementation Plan - Royal Caribbean Luggage Tag Duplicator

I have researched the luggage tag PDF structure and verified the PDF manipulation using PyMuPDF (`fitz`). I am proposing to build a **local Flask web application** that provides a beautiful, modern, responsive interface for uploading luggage tag PDFs, specifying names, configuring tag width/scaling, and downloading the consolidated single-page PDF.

---

## Goal Description
The tool will take a Royal Caribbean luggage tag PDF, extract the actual luggage tag strip, overlay a custom Guest Name in the blank name area, and duplicate it side-by-side on a single US Letter page. It will offer options to adjust the number of tags and width (to fit the most tags), and align them flush side-by-side to minimize the number of cuts needed.

---

## User Review Required

> [!IMPORTANT]
> **Key Design Decisions:**
> 1. **No-stretch vs. Stretch:** When fitting 4 tags at their original width (124.22 pt / 1.73 in), they occupy 496.88 pt of the 612 pt page width. We can center them on the page (leaving 57 pt margins on the left and right) and keep them flush together to require only 3 cuts.
> 2. **Shrinking for 5 Tags:** To fit 5 tags on a single page, the width of each tag must be reduced from 124.22 pt to 122.4 pt (a minor 1.5% shrink in width). The tool will offer a toggle or drop-down to select the number of tags (e.g., 4 or 5) and automatically apply this slight width scaling without vertical distortion.
> 3. **Flask Web Application UI:** Since the user environment contains Flask and PyMuPDF, a Flask-based local web page with a modern UI (dark mode, glassmorphism, drag-and-drop file upload, dynamic previews) is the most intuitive and powerful format.

---

## Open Questions

Please review the following 5 clarifying questions and let me know your preferences:

1. **Tag Scaling & Backing (Plastic Sleeves vs. Paper Folds)**
   The original PDF is designed to be folded in half/thirds vertically so that the paper layers reinforce the tag when stapled. If we place multiple tags side-by-side on a page, they will not have the full original page-width backing to fold over. Are you planning to use **plastic vinyl luggage tag holders** (meaning we only need to print the printed center tag, which is ~1.73" wide), or do you want each tag to include some blank fold-over backing paper?
2. **Tag Quantity & Width Presets**
   Would you prefer the tool to let the user select a specific number of tags (e.g., between 1 and 6) and automatically calculate the necessary width, or should we offer specific presets (e.g., "4 Tags - Full Width (No Shrink)", "5 Tags - Slightly Thinner (1.5% Shrink)", "6 Tags - Compact (18% Shrink)")?
3. **Guest Name Text Formatting**
   The "Guest Name:" label on the tag is in dark navy blue (#061456) and has a blank gap underneath it. Our prototype prints the custom name in bold navy Helvetica. Should we make the name uppercase automatically? Do you want to allow font size adjustment or custom font choice for the name?
4. **Cutting Guides & Folds**
   To minimize cuts, we align the tags flush together. Should we draw light grey dotted guidelines along their shared boundaries to make cutting easier, or keep them completely borderless? Also, should we preserve the horizontal "Staple Here" or "Fold" lines in the duplicated tags?
5. **Multi-page/Multi-Cabin PDFs**
   Should the tool support multi-page PDFs (e.g., if you upload a PDF containing different tags for multiple cabins/passengers, and want to duplicate each tag on its own page, or combine different tags onto a single page)?

---

## Proposed Changes

We will organize the code in the workspace as follows:

```mermaid
graph TD
    A[app.py - Flask Server] --> B[templates/index.html - Web UI]
    A --> C[static/style.css - Premium CSS]
    A --> D[static/app.js - Frontend Logic]
    A --> E[PDF Processing engine - fitz]
```

### [NEW] app.py
This file contains the Flask server and the PDF generation API. It uses PyMuPDF (`fitz`) to crop the tag, insert text, and stitch them.

```python
import os
import fitz
from flask import Flask, request, render_template, send_file, jsonify

app = Flask(__name__, template_folder='templates', static_folder='static')

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/generate', methods=['POST'])
def generate_pdf():
    # Process PDF file, guest name, and tags count
    file = request.files.get('pdf')
    guest_name = request.form.get('guest_name', '').strip()
    num_tags = int(request.form.get('num_tags', 4))
    thinner_option = request.form.get('thinner', 'false') == 'true'
    show_cut_lines = request.form.get('cut_lines', 'true') == 'true'
    
    # 1. Save uploaded PDF
    pdf_path = os.path.join(UPLOAD_FOLDER, 'input.pdf')
    file.save(pdf_path)
    
    # 2. Open source
    doc = fitz.open(pdf_path)
    page = doc[0]
    
    # 3. Add Guest Name to source page
    if guest_name:
        font_size = 11
        text_width = fitz.get_text_length(guest_name, fontname="hebo", fontsize=font_size)
        # Center of the tag is x = 300.66
        x_pos = 300.66 - (text_width / 2)
        y_pos = 418.0
        page.insert_text(
            fitz.Point(x_pos, y_pos),
            guest_name,
            fontsize=font_size,
            fontname="hebo",
            color=(6/255, 20/255, 86/255)
        )
        
    # 4. Create new PDF page
    out_doc = fitz.open()
    out_page = out_doc.new_page(width=612, height=792)
    
    # Original tag bounds:
    rect_src = fitz.Rect(238.55, 0, 362.77, 792)
    orig_width = rect_src.width # 124.22
    
    # Calculate layouts:
    # Page width is 612.0
    if thinner_option or num_tags >= 5:
        # Fit N tags across the page
        tag_width = 612.0 / num_tags
        start_x = 0
    else:
        # Keep original width and center the group of tags
        tag_width = orig_width
        total_width = tag_width * num_tags
        start_x = (612.0 - total_width) / 2
        
    for i in range(num_tags):
        x0 = start_x + (i * tag_width)
        x1 = x0 + tag_width
        rect_dest = fitz.Rect(x0, 0, x1, 792)
        
        # Draw cropped tag onto destination
        out_page.show_pdf_page(rect_dest, doc, 0, clip=rect_src, keep_proportion=False)
        
        # Add cutting guides
        if show_cut_lines and i < num_tags - 1:
            out_page.draw_line(
                fitz.Point(x1, 0),
                fitz.Point(x1, 792),
                color=(0.7, 0.7, 0.7),
                width=0.5,
                dashes="[3 3] 0"
            )
            
    output_path = os.path.join(UPLOAD_FOLDER, 'output.pdf')
    out_doc.save(output_path)
    out_doc.close()
    doc.close()
    
    return send_file(output_path, as_attachment=True, download_name="duplicated_tags.pdf")

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
```

### [NEW] templates/index.html
A beautiful single-page dashboard containing a file drag-and-drop zone, text controls for Guest Name, sliders for tag settings, a live-updating interactive canvas preview, and smooth download animations.

### [NEW] static/style.css
Modern, responsive style sheet using:
- Sleek dark theme with gradients and glassmorphism.
- Custom fonts (Inter/Outfit) via Google Fonts.
- Interactive hover transitions, pulse animations for drops, and progress spinners.

### [NEW] static/app.js
Frontend control script handling:
- Drag-and-drop and file selection events.
- Form submissions asynchronously.
- Direct PDF-rendering in the browser (if desired, or a mock layout preview using HTML5 Canvas).

---

## Verification Plan

### Automated Tests
We will write a python script `tests/test_pdf_processing.py` to assert that:
- The PDF contains the correct page dimensions.
- The Guest Name text is drawn at the correct coordinates.
- The tags are placed flush and do not overlap.
- Dotted cut lines are drawn correctly between tags.

### Manual Verification
1. Run `python app.py` to start the local Flask server.
2. Open `http://127.0.0.1:5000` in the browser.
3. Upload `14142.pdf`, enter the name "JOHN SMITH", choose "5 tags (Slightly Thinner)", and click "Generate".
4. Open the downloaded PDF in a viewer and verify:
   - Exactly 5 tags are printed on a single sheet.
   - The name "JOHN SMITH" is rendered in navy blue on all 5 tags.
   - There are light grey dotted cut guidelines between the tags.
   - The tags span flush to each other with no gaps.
