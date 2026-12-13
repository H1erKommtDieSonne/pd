from PIL import Image, ImageOps, ImageDraw
from pathlib import Path
files=sorted(Path('tmp/pdfs').glob('page-*.png'))
canvas=Image.new('RGB',(1500,((len(files)+4)//5)*440),'#cccccc')
for i,f in enumerate(files):
 im=Image.open(f).convert('RGB'); im.thumbnail((290,410)); x=(i%5)*300;y=(i//5)*440
 canvas.paste(im,(x,y)); ImageDraw.Draw(canvas).text((x+5,y+415),f.stem,fill='black')
canvas.save('tmp/pdfs/contact.png')
