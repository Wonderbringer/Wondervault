import os,random,urllib.parse as u
os.chdir(os.path.dirname(os.path.abspath(__file__)))
random.seed(7)
def blob(x,y,r):
    n=random.randint(5,8);p=[]
    import math
    for i in range(n):
        a=i/n*6.283;q=r*random.uniform(.5,1.25);p.append(f'{x+q*math.cos(a)*random.uniform(1,1.9):.1f} {y+q*math.sin(a):.1f}')
    return 'M'+'L'.join(p)+'Z'
enc=lambda s:'url("data:image/svg+xml,'+u.quote(s,safe="/:=' ,.-()")+'")'
def bar(col):
    s=''.join(blob(random.uniform(0,900),random.choice([0,0,8,8,random.uniform(1,7)]),random.uniform(.5,2.2)) for _ in range(95))
    return enc(f"<svg xmlns='http://www.w3.org/2000/svg' width='900' height='8'><mask id='m'><path d='M0 0H900V8H0Z' fill='white'/><path d='{s}' fill='black'/></mask><path d='M0 0H900V8H0Z' fill='{col}' mask='url(%23m)'/></svg>".replace('%23','#'))
def box(col,fill):
    s=''.join(blob(*random.choice([(random.uniform(8,82),random.uniform(1,4)),(random.uniform(8,82),random.uniform(86,89)),(random.uniform(1,4),random.uniform(8,82)),(random.uniform(86,89),random.uniform(8,82))]),random.uniform(.4,1.5)) for _ in range(34))
    return enc(f"<svg xmlns='http://www.w3.org/2000/svg' width='90' height='90'><path d='M9 2H81L88 9V81L81 88H9L2 81V9Z' fill='{fill}' stroke='{col}' stroke-width='3.4'/><path d='{s}' fill='{fill}'/></svg>")
def sq():
    s=''.join(blob(random.choice([random.uniform(0,3),random.uniform(37,40)]) if i%2 else random.uniform(0,40),random.uniform(0,40) if i%2 else random.choice([random.uniform(0,2),random.uniform(38,40)]),random.uniform(.6,2)) for i in range(20))
    return enc(f"<svg xmlns='http://www.w3.org/2000/svg' width='40' height='40'><path d='M1 2L38 0 40 37 3 40Z' fill='#231f20'/><path d='{s}' fill='white'/></svg>")
css=open('style.css').read().replace('@BAR@',bar('#231f20')).replace('@BARW@',bar('white')).replace('@BOX@',box('#231f20','white')).replace('@SQ@',sq())
h=open('shell.html').read().replace('/*CSS*/',css);open('../index.html','w').write(h);print(len(h))
