from PIL import Image, ImageDraw, ImageFont
import sys
def font(sz,wght=900,wdth=120):
    F=ImageFont.truetype('fonts/Archivo-var.ttf',sz); F.set_variation_by_axes([wght,wdth]); return F
def make(out,l1,l2,m1,m2):
    W,H=1200,630; F=font(150)
    top=Image.new('RGB',(W,H),'#f9f5ef'); bot=Image.new('RGB',(W,H),'#f92d64')
    for im,col in ((top,'#2e71ff'),(bot,'#000000')):
        d=ImageDraw.Draw(im)
        for t,y in ((l1,96),(l2,96+129)):
            tw=d.textlength(t,font=F); d.text(((W-tw)/2,y),t,font=F,fill=col)
    top.paste(bot.crop((0,H//2,W,H)),(0,H//2)); d=ImageDraw.Draw(top)
    for t,f,y in ((m1,font(30,600,100),H-96),(m2,font(24,500,100),H-54)):
        tw=d.textlength(t,font=f); d.text(((W-tw)/2,y),t,font=f,fill='#000')
    top.save(out,optimize=True)
make('media/og.png',"IT'S ONLY","A MYTH","Unicorn Factory Lisboa · a redesign proposal","Incubation from €90/month · no equity · six hubs · 500 startups")
make("media/og-pt.png","É SÓ","UM MITO","Unicorn Factory Lisboa · proposta de reformulação","Incubação desde 90 €/mês · 0% do capital · seis hubs · 500 startups")
