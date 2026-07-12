import os
import fitz
import base64
from flask import Flask, request, render_template, send_file, jsonify

app = Flask(__name__, template_folder='templates', static_folder='static')

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

def process_pdf_logic(pdf_file, guest_name, num_tags, thinner_option, show_cut_lines, for_preview=False):
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    suffix = "_preview" if for_preview else ""
    pdf_path = os.path.join(UPLOAD_FOLDER, f'input{suffix}.pdf')
    
    # Save the file
    pdf_file.seek(0)
    pdf_file.save(pdf_path)
    
    # Open document
    doc = fitz.open(pdf_path)
    if len(doc) == 0:
        raise ValueError("The uploaded PDF is empty.")
        
    page = doc[0]
    
    # Draw custom Guest Name
    if guest_name:
        guest_name_upper = guest_name.upper()
        font_size = 11
        text_width = fitz.get_text_length(guest_name_upper, fontname="hebo", fontsize=font_size)
        # Center of the tag is x = 300.66
        x_pos = 300.66 - (text_width / 2)
        y_pos = 418.0
        page.insert_text(
            fitz.Point(x_pos, y_pos),
            guest_name_upper,
            fontsize=font_size,
            fontname="hebo",
            color=(6/255, 20/255, 86/255)
        )
        
    # Create output document
    out_doc = fitz.open()
    out_page = out_doc.new_page(width=612, height=792)
    
    # Original tag bounds
    rect_src = fitz.Rect(238.55, 0, 362.77, 792)
    orig_width = rect_src.width # 124.22
    
    # Determine layout spacing
    if thinner_option or num_tags >= 5:
        tag_width = 612.0 / num_tags
        start_x = 0
    else:
        tag_width = orig_width
        total_width = tag_width * num_tags
        start_x = (612.0 - total_width) / 2
        
    # Duplicate tags
    for i in range(num_tags):
        x0 = start_x + (i * tag_width)
        x1 = x0 + tag_width
        rect_dest = fitz.Rect(x0, 0, x1, 792)
        
        # Place cropped tag onto destination
        out_page.show_pdf_page(rect_dest, doc, 0, clip=rect_src, keep_proportion=False)
        
        # Draw cutting line
        if show_cut_lines and i < num_tags - 1:
            out_page.draw_line(
                fitz.Point(x1, 0),
                fitz.Point(x1, 792),
                color=(0.7, 0.7, 0.7),
                width=0.75,
                dashes="[3 3] 0"
            )
            
    if for_preview:
        # Render first page to PNG pixmap
        pix = out_page.get_pixmap(dpi=120)
        img_data = pix.tobytes("png")
        base64_data = base64.b64encode(img_data).decode('utf-8')
        out_doc.close()
        doc.close()
        return base64_data
    else:
        output_path = os.path.join(UPLOAD_FOLDER, 'output.pdf')
        out_doc.save(output_path)
        out_doc.close()
        doc.close()
        return output_path

@app.route('/api/generate', methods=['POST'])
def generate_pdf():
    file = request.files.get('pdf')
    if not file or file.filename == '':
        return jsonify({'error': 'No file selected. Please upload a PDF.'}), 400
        
    guest_name = request.form.get('guest_name', '').strip()
    num_tags = int(request.form.get('num_tags', 4))
    thinner_option = request.form.get('thinner', 'false') == 'true'
    show_cut_lines = request.form.get('cut_lines', 'true') == 'true'
    
    try:
        output_path = process_pdf_logic(file, guest_name, num_tags, thinner_option, show_cut_lines, for_preview=False)
        return send_file(output_path, as_attachment=True, download_name="duplicated_luggage_tags.pdf")
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/preview', methods=['POST'])
def preview_pdf():
    file = request.files.get('pdf')
    if not file or file.filename == '':
        return jsonify({'error': 'No file selected.'}), 400
        
    guest_name = request.form.get('guest_name', '').strip()
    num_tags = int(request.form.get('num_tags', 4))
    thinner_option = request.form.get('thinner', 'false') == 'true'
    show_cut_lines = request.form.get('cut_lines', 'true') == 'true'
    
    try:
        base64_img = process_pdf_logic(file, guest_name, num_tags, thinner_option, show_cut_lines, for_preview=True)
        return jsonify({'image': base64_img})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
