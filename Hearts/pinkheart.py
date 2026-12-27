import tkinter as tk
import tkinter.font as tkfont
import math
import random
import time

WORDS = 'Seni seviyorum|I love you|Je t’aime|Te amo|Ti amo|Ich liebe dich|Eu te amo|Ik hou van jou|Jag älskar dig|Kocham cię|Σ’ αγαπώ|Я тебя люблю|Я тебе кохаю|我爱你|愛してる|사랑해|Anh yêu em|ฉันรักคุณ|Aku cinta kamu|मैं तुमसे प्यार करता हूँ'.split('|')
root = tk.Tk()
root.title('For you')
root.configure(bg='black')
root.geometry('1100x800')
canvas = tk.Canvas(root, bg='black', highlightthickness=0)
canvas.pack(fill='both', expand=True)
font = tkfont.Font(family='Segoe UI', size=12, weight='bold')
colors = ['#ff1744','#ff3055','#ff477e','#ff6090','#ff2868','#ff789e']
points = [(16*math.sin(t)**3, -(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in [i*math.tau/720 for i in range(720)]]
items = []
start = time.monotonic()
full = False

def spans(y):
    xs=[]
    for (a,b),(c,d) in zip(points,points[1:]+points[:1]):
        if (b<=y<d) or (d<=y<b):
            xs.append(a+(y-b)*(c-a)/(d-b))
    xs.sort()
    return list(zip(xs[::2],xs[1::2]))

def build(event=None):
    global start, items
    canvas.delete('all')
    items=[]
    w,h=canvas.winfo_width(),canvas.winfo_height()
    if w<100 or h<100: return
    scale=min(w/37,h/36)
    font.configure(size=-max(9,round(scale*.49)))
    row=font.metrics('linespace')+2
    rng=random.Random(27)
    words=WORDS[:]; rng.shuffle(words)
    edge=[]; inside=[]; index=0
    gap=max(3,round(scale*.15))
    halfheight=font.metrics('linespace')/2
    for py in range(round(min(y for x,y in points)*scale+halfheight),round(17*scale-halfheight),row):
        sections=spans(py/scale)
        for yy in (py-halfheight,py+halfheight):
            sections=[(max(a,c),min(b,d)) for a,b in sections for c,d in spans(yy/scale) if max(a,c)<min(b,d)]
        for left,right in sections:
            width=(right-left)*scale-2
            if width<1: continue
            line=[]; used=0
            while True:
                remaining=width-used-(gap if line else 0)
                choices=[word for word in words if font.measure(word)<=remaining]
                if not choices: break
                word=words[index%len(words)]
                if word not in choices: word=rng.choice(choices)
                size=font.measure(word)
                line.append((word,size)); used+=size+(gap if len(line)>1 else 0); index+=1
            if not line: continue
            x=left*scale+1
            spacing=(width-sum(size for _,size in line))/(len(line)-1) if len(line)>1 else 0
            if len(line)==1: x=(left+right)*scale/2-line[0][1]/2
            for j,(word,size) in enumerate(line):
                item=(x+size/2,py,word,rng.choice(colors))
                (edge if j==0 or j==len(line)-1 else inside).append(item)
                x+=size+spacing
    edge.sort(key=lambda p: (math.atan2(p[0],-p[1])+math.tau)%math.tau)
    rng.shuffle(inside)
    for x,y,word,color in edge+inside:
        ident=canvas.create_text(w/2+x,h*.46+y,text=word,font=font,fill=color,state='hidden')
        items.append((ident,x,y,color))
    start=time.monotonic()

def tick():
    elapsed=time.monotonic()-start
    w,h=canvas.winfo_width(),canvas.winfo_height()
    interval=12/max(1,len(items))
    drop=canvas.winfo_fpixels('0.5c')
    duration=0.24
    pulse=1 if elapsed<12+duration else 1+.025*math.sin((elapsed-12-duration)*math.tau/1.4)**2
    for i,(ident,x,y,color) in enumerate(items):
        age=elapsed-i*interval
        if age<0:
            canvas.itemconfigure(ident,state='hidden')
            continue
        progress=min(1,age/duration)
        offset=drop*(1-progress)**3
        flash_age=age-interval
        flash=max(0,1-flash_age/0.22) if i<len(items)-1 and flash_age>=0 else 0
        rgb=[int(color[j:j+2],16) for j in (1,3,5)]
        fill='#'+''.join(f'{round(c+(255-c)*flash):02x}' for c in rgb)
        canvas.itemconfigure(ident,state='normal',fill=fill)
        canvas.coords(ident,w/2+x*pulse,h*.46+y*pulse-offset)
    if elapsed>13 and not canvas.find_withtag('message'):
        canvas.create_text(w/2,h*.94,text=MESSAGE,fill='#ff8da4',font=('Segoe UI',max(12,round(w/65)),'italic'),tags='message')
    root.after(16,tick)

def fullscreen(event=None):
    global full
    full=not full
    root.attributes('-fullscreen',full)

root.bind('<F11>',fullscreen)
root.bind('<Escape>',lambda e: root.destroy())
root.bind('<space>',build)
canvas.bind('<Configure>',build)
root.after(100,build)
root.after(120,tick)
root.mainloop()
