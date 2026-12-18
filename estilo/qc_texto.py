"""Control de texto de etiquetas: lee con OCR el envase en la pieza final y lo compara
con el texto que tiene que decir (de la foto real del producto). Si falta o cambia
cualquier palabra clave, la pieza se rechaza."""
import sys, json, re, difflib
from rapidocr_onnxruntime import RapidOCR
from PIL import Image
ocr = RapidOCR()
def _run(im, up):
    im = im.resize((im.width*up, im.height*up), Image.LANCZOS); im.save('/tmp/_qc.png')
    res, _ = ocr('/tmp/_qc.png')
    return [r[1] for r in (res or [])]
def leer(path, box=None):
    """Lee varias veces (escala completa + franjas superpuestas) y junta todo,
    porque el OCR a veces saltea renglones chicos o inclinados."""
    im = Image.open(path).convert('RGB')
    if box: im = im.crop(box)
    out = _run(im, 2) + _run(im, 3)
    h = max(40, im.height // 6)
    for y in range(0, im.height - h // 3, h // 3):
        for x0, x1 in ((0, im.width), (im.width//6, im.width*5//6)):
            out += _run(im.crop((x0, y, x1, min(im.height, y + h))), 3)
    return out
def norm(s): return re.sub(r'[^a-z0-9]', '', s.lower())
def chequear(path, box, esperado):
    leido = leer(path, box); todo = norm(' '.join(leido)); malos = []
    for w in esperado:
        n = norm(w)
        ok = n in todo or max((difflib.SequenceMatcher(None, n, todo[i:i+len(n)]).ratio() for i in range(max(1, len(todo)-len(n)+1))), default=0) >= 0.9
        if not ok: malos.append(w)
    return {'ok': not malos, 'faltan_o_deformadas': malos, 'leido': leido}
if __name__ == '__main__':
    p, box, esp = sys.argv[1], json.loads(sys.argv[2]), json.loads(sys.argv[3])
    r = chequear(p, box, esp); print(json.dumps(r, ensure_ascii=False, indent=1)); sys.exit(0 if r['ok'] else 1)
