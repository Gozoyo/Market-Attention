#!/bin/sh
# Rebuild, validate and render the deck for visual checks.
# Needs: PPTX_SKILL (folder with apply_theme.js and office/validate.py), NODE_PATH (node_modules with pptxgenjs),
# OUT (folder for the rendered PDF and contact sheets), PowerPoint (render.ps1) and pdftoppm.
set -e
cd "$(dirname "$0")"
node build_deck.js "$PPTX_SKILL/apply_theme.js"
python "$PPTX_SKILL/office/validate.py" Math585_F5_Final_Presentation.pptx | tail -1
powershell -File render.ps1 -pptx "$(cygpath -w "$PWD/Math585_F5_Final_Presentation.pptx")" -pdf "$(cygpath -w "$OUT/deck.pdf")"
cd "$OUT" && rm -f s-*.jpg && pdftoppm -jpeg -r 50 deck.pdf s && python -c "
from PIL import Image; import glob
fs=sorted(glob.glob('s-*.jpg')); ims=[Image.open(f) for f in fs]; w,h=ims[0].size
for k in range(0,len(ims),6):
    g=Image.new('RGB',(w*2,h*3),'white')
    for i,im in enumerate(ims[k:k+6]): g.paste(im,((i%2)*w,(i//2)*h))
    g.save('grid%d.jpg'%(k//6))"
