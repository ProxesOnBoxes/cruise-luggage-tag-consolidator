import unittest
import os
import sys
import fitz

# Add project root to sys.path to import app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app import process_pdf_logic

class TestPDFProcessing(unittest.TestCase):
    def setUp(self):
        self.input_pdf = os.path.abspath(os.path.join(os.path.dirname(__file__), '../14142.pdf'))
        self.output_pdf = os.path.abspath(os.path.join(os.path.dirname(__file__), '../uploads/output.pdf'))
        self.guest_name = "TEST USER"

    def test_sample_pdf_exists(self):
        self.assertTrue(os.path.exists(self.input_pdf), f"Sample PDF not found at {self.input_pdf}")

    def test_pdf_generation_4_tags(self):
        # Test generation with 4 tags (no thinner)
        with open(self.input_pdf, 'rb') as f:
            # We mock the Flask file object wrapper by mimicking its interface
            class MockFile:
                def __init__(self, fp):
                    self.fp = fp
                def seek(self, offset, whence=0):
                    self.fp.seek(offset, whence)
                def save(self, dst):
                    self.fp.seek(0)
                    with open(dst, 'wb') as out:
                        out.write(self.fp.read())
            
            mock_file = MockFile(f)
            
            # Execute processing logic
            out_path = process_pdf_logic(
                pdf_file=mock_file,
                guest_name=self.guest_name,
                num_tags=4,
                thinner_option=False,
                show_cut_lines=True,
                for_preview=False
            )
            
            # Verify output file exists
            self.assertTrue(os.path.exists(out_path))
            
            # Verify PDF properties
            doc = fitz.open(out_path)
            self.assertEqual(len(doc), 1) # should be 1 page
            page = doc[0]
            
            # Dimension check (612.0 x 792.0 pt)
            self.assertEqual(page.rect.width, 612.0)
            self.assertEqual(page.rect.height, 792.0)
            
            # Text check (Should contain TEST USER)
            text_instances = page.search_for(self.guest_name)
            self.assertGreater(len(text_instances), 0, "Guest Name was not inserted in the PDF")
            
            doc.close()

    def test_pdf_preview_generation_5_tags(self):
        # Test preview base64 rendering with 5 tags (thinner option = True)
        with open(self.input_pdf, 'rb') as f:
            class MockFile:
                def __init__(self, fp):
                    self.fp = fp
                def seek(self, offset, whence=0):
                    self.fp.seek(offset, whence)
                def save(self, dst):
                    self.fp.seek(0)
                    with open(dst, 'wb') as out:
                        out.write(self.fp.read())
            
            mock_file = MockFile(f)
            
            # Execute processing logic for preview
            base64_data = process_pdf_logic(
                pdf_file=mock_file,
                guest_name="ALICE",
                num_tags=5,
                thinner_option=True,
                show_cut_lines=True,
                for_preview=True
            )
            
            # Verify base64 string
            self.assertIsInstance(base64_data, str)
            self.assertGreater(len(base64_data), 0)
            
            # Check prefix-less base64 (must be valid base64)
            import base64
            decoded = base64.b64decode(base64_data)
            self.assertGreater(len(decoded), 0)
            # Verify it's a PNG image
            self.assertEqual(decoded[:8], b'\x89PNG\r\n\x1a\n')

if __name__ == '__main__':
    unittest.main()
