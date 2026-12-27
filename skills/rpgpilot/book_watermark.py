"""Optional offline provenance stamps. Not DRM or proof of authorship."""
import argparse
import json
from pathlib import Path

URL = 'https://github.com/lavalava45/RPGPilot'
MARK = 'RPGPilot 4.2 | ' + URL


def distinct(src, dst):
    if Path(src).resolve() == Path(dst).resolve() or Path(dst).exists():
        raise ValueError('Use a new output path; original files are never overwritten')


def pdf_stamp(src, dst):
    import pymupdf as fitz
    distinct(src, dst)
    with fitz.open(src) as doc:
        if not doc.is_pdf or doc.needs_pass or not len(doc):
            raise ValueError('Expected a nonempty unlocked PDF')
        meta = doc.metadata
        for key in ('creator', 'keywords'):
            if MARK not in (meta.get(key) or ''):
                meta[key] = ' | '.join(filter(None, [meta.get(key), MARK]))
        doc.set_metadata(meta)
        for page in doc:
            # Unrotated page coordinates. Invisible PDF text rendering mode 3.
            r = page.rect * page.derotation_matrix
            if r.width < 100 or r.height < 30:
                raise ValueError('Page too small for safe stamp')
            page.insert_text((r.x0+5, r.y0+10), MARK, fontsize=3, render_mode=3)
            # Microtext at the bottom edge; neutral gray, no opaque background.
            page.insert_text((r.x0+5, r.y1-3), MARK, fontsize=2, color=(.65,.65,.65))
        doc.save(dst)
    result = pdf_verify(dst)
    if not result['ok']:
        raise ValueError('PDF stamp verification failed')
    return result


def pdf_verify(src):
    import pymupdf as fitz
    with fitz.open(src) as doc:
        pages = []
        for page in doc:
            traces = page.get_texttrace()
            def found(mode):
                return any(MARK in ''.join(chr(c[0]) for c in t['chars']) for t in traces if t['type']==mode)
            pages.append({'page':page.number+1,'invisible':found(3),'microtext':found(0)})
        meta = all(MARK in (doc.metadata.get(k) or '') for k in ('creator','keywords'))
        return {'ok':bool(pages) and meta and all(p['invisible'] and p['microtext'] for p in pages),'metadata':meta,'pages':pages}


def image_stamp(src, dst):
    from PIL import Image, PngImagePlugin
    distinct(src,dst)
    if Path(dst).suffix.lower() != '.png':
        raise ValueError('Lossless PNG output required')
    with Image.open(src) as original:
        if getattr(original,'n_frames',1)!=1:
            raise ValueError('Animated images are unsupported')
        im=original.convert('RGBA')
        payload=(MARK+'\0').encode('ascii')
        bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
        if im.width*im.height < len(bits):
            raise ValueError('Image too small')
        for n,bit in enumerate(bits):
            xy=(n%im.width,n//im.width);r,g,b,a=im.getpixel(xy)
            im.putpixel(xy,((r&254)|bit,g,b,a))
        info=PngImagePlugin.PngInfo();info.add_text('RPGPilot',MARK)
        im.save(dst,pnginfo=info,icc_profile=original.info.get('icc_profile'))
    result=image_verify(dst)
    if not result['ok']:
        raise ValueError('Image stamp verification failed')
    return result


def image_verify(src):
    from PIL import Image
    expected=(MARK+'\0').encode('ascii')
    with Image.open(src) as original:
        im=original.convert('RGBA');n=len(expected)*8
        if im.width*im.height<n:
            return {'ok':False,'pixel_mark':False}
        data=bytearray()
        for start in range(0,n,8):
            value=0
            for i in range(start,start+8):
                value=(value<<1)|(im.getpixel((i%im.width,i//im.width))[0]&1)
            data.append(value)
        pixel=bytes(data)==expected
        return {'ok':pixel,'pixel_mark':pixel,'metadata':original.info.get('RPGPilot')==MARK}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['pdf-stamp','pdf-verify','image-stamp','image-verify'])
    p.add_argument('source');p.add_argument('output',nargs='?');a=p.parse_args()
    fn={'pdf-stamp':pdf_stamp,'pdf-verify':pdf_verify,'image-stamp':image_stamp,'image-verify':image_verify}[a.action]
    if a.action.endswith('stamp') != bool(a.output):
        p.error('Stamp requires output; verify takes source only')
    result=fn(a.source,a.output) if a.output else fn(a.source)
    print(json.dumps(result));return 0 if result['ok'] else 1


if __name__=='__main__':
    raise SystemExit(main())
