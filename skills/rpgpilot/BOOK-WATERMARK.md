# Optional book provenance
Install optional dependencies in an approved environment: `python -m pip install PyMuPDF Pillow`. Run from the skill directory.

```sh
python book_watermark.py image-stamp original.png marked.png
python book_watermark.py image-verify marked.png
python book_watermark.py pdf-stamp book.pdf marked-book.pdf
python book_watermark.py pdf-verify marked-book.pdf
```
Use marked PNGs in layout without resizing or lossy compression; verify extracted images when possible. Keep visible credit in the book itself. The helper adds PDF invisible text and 2pt gray microtext on each page and metadata; inspect the margins for collisions, especially on full-bleed or rotated pages. PNG red-channel low bits encode the public project URL and version; no personal data. Verify reports presence, not authorship or tamper resistance. Cropping, rewriting, JPEG compression or resizing can remove marks. Originals are never overwritten; use fresh output paths. Do not stamp signed PDFs as signatures may become invalid. If dependencies or suitable layout are unavailable, disclose which marks were not applied.
