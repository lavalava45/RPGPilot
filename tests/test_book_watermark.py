import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skills/rpgpilot"))
import book_watermark as w

class WatermarkTests(unittest.TestCase):
    @unittest.skipUnless(importlib.util.find_spec("pymupdf"),"optional PyMuPDF")
    def test_pdf(self):
        import pymupdf as f
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/"a.pdf",Path(tmp)/"b.pdf"
            with f.open() as d:
                for rotation in (0,90):
                    p=d.new_page();p.insert_text((50,50),"Original story");p.set_rotation(rotation)
                d.save(a)
            original=a.read_bytes()
            self.assertFalse(w.pdf_verify(a)["ok"])
            self.assertTrue(w.pdf_stamp(a,b)["ok"])
            self.assertEqual(a.read_bytes(),original)
            with f.open(a) as x,f.open(b) as y:
                for p,q in zip(x,y):
                    self.assertIn("Original story",q.get_text())
                    clip=f.Rect(40,30,200,70) if p.rotation==0 else f.Rect(p.rect.width-70,40,p.rect.width-30,200)
                    self.assertEqual(p.get_pixmap(clip=clip).samples,q.get_pixmap(clip=clip).samples)
            with self.assertRaises(ValueError):w.pdf_stamp(a,b)
    @unittest.skipUnless(importlib.util.find_spec("PIL"),"optional Pillow")
    def test_image(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/"a.png",Path(tmp)/"b.png"
            Image.new("RGBA",(100,100),(127,20,30,255)).save(a)
            self.assertFalse(w.image_verify(a)["ok"])
            self.assertTrue(w.image_stamp(a,b)["ok"])
            with Image.open(a) as x,Image.open(b) as y:
                self.assertTrue(all(abs(p[0]-q[0])<=1 and p[1:]==q[1:] for p,q in zip(x.getdata(),y.getdata())))
