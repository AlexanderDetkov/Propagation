"""Which real facts make a model follow links instead of looking up a label or date? Memory only.
python3 examples.py deepseek|kimi|hy4|show"""
import json,os,random,sys,time,urllib.request
from collections import defaultdict
from labels import label
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));MODELS={'deepseek':'accounts/fireworks/models/deepseek-v4p1-flash-1214','kimi':'accounts/fireworks/models/kimi-k3','hy4':'accounts/fireworks/models/hy4-flash'}
L=lambda s:[x.strip() for x in s.split(';')];R=random.Random(3);J=[];NUM={1:'one',2:'two',3:'three',4:'four',5:'five'}
def add(con,s,k,q,g,b):
    for o in((g,b),(b,g)):J.append(dict(con=con,set=s,k=k,pair=q+g,gold=g,wrong=b,prompt=f'{q}: {o[0]} or {o[1]}? Reply with only the name.'))
def dist(E,a):
    D={a:0};todo=[a]
    for z in todo:
        for m in E[z]:
            if m not in D:D[m]=D[z]+1;todo.append(m)
    return D
# SAME GROUP: each neighbour is a spouse (now or before), sibling, parent or child
FAM=dict(now="""Marc Anthony;Jennifer Lopez;Ben Affleck;Casey Affleck;Summer Phoenix;Joaquin Phoenix;Rooney Mara;Kate Mara;Jamie Bell;Evan Rachel Wood
John Krasinski;Emily Blunt;Felicity Blunt;Stanley Tucci
Cameron Diaz;Benji Madden;Joel Madden;Nicole Richie;Lionel Richie
Justin Theroux;Jennifer Aniston;Brad Pitt;Angelina Jolie;Jon Voight
Blake Lively;Ryan Reynolds;Scarlett Johansson;Colin Jost
Keith Urban;Nicole Kidman;Tom Cruise;Katie Holmes
Mila Kunis;Ashton Kutcher;Demi Moore;Bruce Willis;Emma Heming
Robin Wright;Sean Penn;Madonna;Guy Ritchie
Billy Ray Cyrus;Miley Cyrus;Liam Hemsworth;Chris Hemsworth;Elsa Pataky
Kate Hudson;Goldie Hawn;Kurt Russell;Wyatt Russell
Maya Hawke;Uma Thurman;Gary Oldman
Solange Knowles;Beyoncé;Jay-Z""",old="""Daniel Day-Lewis;Rebecca Miller;Arthur Miller;Marilyn Monroe;Joe DiMaggio
Danny Elfman;Bridget Fonda;Peter Fonda;Jane Fonda;Roger Vadim;Brigitte Bardot
Mick Fleetwood;Jenny Boyd;Pattie Boyd;Eric Clapton
Paul Simon;Carrie Fisher;Eddie Fisher;Elizabeth Taylor;Richard Burton
Artie Shaw;Ava Gardner;Frank Sinatra;Mia Farrow;André Previn
Geraldine Chaplin;Charlie Chaplin;Oona O'Neill;Eugene O'Neill
Humphrey Bogart;Lauren Bacall;Jason Robards
Janet Jackson;Michael Jackson;Lisa Marie Presley;Elvis Presley;Priscilla Presley
Arnold Schwarzenegger;Maria Shriver;Eunice Kennedy Shriver;John F. Kennedy;Jacqueline Kennedy;Aristotle Onassis
Annette Bening;Warren Beatty;Shirley MacLaine
Ingrid Bergman;Isabella Rossellini;Martin Scorsese
Tippi Hedren;Melanie Griffith;Antonio Banderas""")
for era,t in FAM.items():
    C=[L(c) for c in t.split('\n')]
    for c in C:
        for i,a in enumerate(c):
            for j,g in enumerate(c):
                k=abs(i-j)
                if 0<k<6:
                    for b in R.sample([x for d in C if d is not c for x in d],2):add('same group','families',k,f'Who is linked to {a} through family ties (marriage, past marriage, siblings, parents or children)',g,b)
# ORDER: who taught whom; the wrong person has the same field and was born within 15 years
TAUGHT="""Joseph Haydn>Ludwig van Beethoven>Carl Czerny>Franz Liszt>Hans von Bülow;Franz Liszt>Alexander Siloti>Sergei Rachmaninoff;Camille Saint-Saëns>Gabriel Fauré>Maurice Ravel>Ralph Vaughan Williams;Gabriel Fauré>Nadia Boulanger>Aaron Copland;Nadia Boulanger>Philip Glass;Nadia Boulanger>Astor Piazzolla;Nikolai Rimsky-Korsakov>Igor Stravinsky;Nikolai Rimsky-Korsakov>Ottorino Respighi;Pyotr Ilyich Tchaikovsky>Sergei Taneyev>Alexander Scriabin;Sergei Taneyev>Sergei Rachmaninoff;Arnold Schoenberg>Alban Berg;Arnold Schoenberg>Anton Webern;Arnold Schoenberg>John Cage;Paul Dukas>Olivier Messiaen>Pierre Boulez;Olivier Messiaen>Karlheinz Stockhausen
Felix Klein>Ferdinand von Lindemann>David Hilbert>Hermann Weyl;David Hilbert>Richard Courant;Ferdinand von Lindemann>Arnold Sommerfeld>Werner Heisenberg>Edward Teller>Chen-Ning Yang;Arnold Sommerfeld>Wolfgang Pauli;Arnold Sommerfeld>Hans Bethe;Werner Heisenberg>Felix Bloch;Werner Heisenberg>Rudolf Peierls;J. J. Thomson>Ernest Rutherford>James Chadwick;Ralph Fowler>Paul Dirac>Dennis Sciama>Stephen Hawking;Dennis Sciama>Martin Rees;Max Born>J. Robert Oppenheimer>David Bohm>Yakir Aharonov;J. Robert Oppenheimer>Willis Lamb;John Wheeler>Richard Feynman;John Wheeler>Hugh Everett;John Wheeler>Kip Thorne;Max Planck>Max von Laue>Leo Szilard;Ludwig Boltzmann>Paul Ehrenfest>George Uhlenbeck;Oswald Veblen>Alonzo Church>Alan Turing;Alonzo Church>Stephen Kleene;Enrico Fermi>Tsung-Dao Lee
Franz Brentano>Edmund Husserl>Martin Heidegger>Hannah Arendt;Martin Heidegger>Hans-Georg Gadamer;Martin Heidegger>Herbert Marcuse;Alfred North Whitehead>Bertrand Russell>Ludwig Wittgenstein>Elizabeth Anscombe;Franz Brentano>Sigmund Freud""".split('\n')
BORN=dict(x.rsplit(' ',1) for x in L("Joseph Haydn 1732;Ludwig van Beethoven 1770;Carl Czerny 1791;Franz Liszt 1811;Hans von Bülow 1830;Alexander Siloti 1863;Sergei Rachmaninoff 1873;Camille Saint-Saëns 1835;Gabriel Fauré 1845;Maurice Ravel 1875;Ralph Vaughan Williams 1872;Nadia Boulanger 1887;Aaron Copland 1900;Philip Glass 1937;Astor Piazzolla 1921;Nikolai Rimsky-Korsakov 1844;Igor Stravinsky 1882;Ottorino Respighi 1879;Pyotr Ilyich Tchaikovsky 1840;Sergei Taneyev 1856;Alexander Scriabin 1872;Arnold Schoenberg 1874;Alban Berg 1885;Anton Webern 1883;John Cage 1912;Paul Dukas 1865;Olivier Messiaen 1908;Pierre Boulez 1925;Karlheinz Stockhausen 1928;Felix Klein 1849;Ferdinand von Lindemann 1852;David Hilbert 1862;Hermann Weyl 1885;Richard Courant 1888;Arnold Sommerfeld 1868;Werner Heisenberg 1901;Edward Teller 1908;Chen-Ning Yang 1922;Wolfgang Pauli 1900;Hans Bethe 1906;Felix Bloch 1905;Rudolf Peierls 1907;J. J. Thomson 1856;Ernest Rutherford 1871;James Chadwick 1891;Ralph Fowler 1889;Paul Dirac 1902;Dennis Sciama 1926;Stephen Hawking 1942;Martin Rees 1942;Max Born 1882;J. Robert Oppenheimer 1904;David Bohm 1917;Yakir Aharonov 1932;Willis Lamb 1913;John Wheeler 1911;Richard Feynman 1918;Hugh Everett 1930;Kip Thorne 1940;Max Planck 1858;Max von Laue 1879;Leo Szilard 1898;Ludwig Boltzmann 1844;Paul Ehrenfest 1880;George Uhlenbeck 1900;Oswald Veblen 1880;Alonzo Church 1903;Alan Turing 1912;Stephen Kleene 1909;Enrico Fermi 1901;Tsung-Dao Lee 1926;Franz Brentano 1838;Edmund Husserl 1859;Martin Heidegger 1889;Hannah Arendt 1906;Hans-Georg Gadamer 1900;Herbert Marcuse 1898;Alfred North Whitehead 1861;Bertrand Russell 1872;Ludwig Wittgenstein 1889;Elizabeth Anscombe 1919;Sigmund Freud 1856"))
EXTRA=["Frédéric Chopin 1810;Robert Schumann 1810;Johannes Brahms 1833;Edvard Grieg 1843;Claude Debussy 1862;Béla Bartók 1881;George Gershwin 1898;Benjamin Britten 1913;Jean Sibelius 1865;Gustav Mahler 1860;Franz Schubert 1797;Leonard Bernstein 1918","Albert Einstein 1879;Erwin Schrödinger 1887;Lev Landau 1908;Kurt Gödel 1906;John von Neumann 1903;Marie Curie 1867;Hendrik Lorentz 1853;Roger Penrose 1931;Steven Weinberg 1933;Murray Gell-Mann 1929;Julian Schwinger 1918;Freeman Dyson 1923;Henri Poincaré 1854","Jean-Paul Sartre 1905;Karl Popper 1902;Theodor Adorno 1903;Rudolf Carnap 1891;John Dewey 1859;Henri Bergson 1859;G. E. Moore 1873;Philippa Foot 1920;Friedrich Nietzsche 1844;Simone de Beauvoir 1908"]
for t,x in zip(TAUGHT,EXTRA):
    E,U=defaultdict(set),defaultdict(set);people=set()
    for c in L(t):
        c=c.split('>');people|=set(c)
        for a,b in zip(c,c[1:]):E[a].add(b);U[b].add(a)
    B={**{p:int(BORN[p]) for p in people},**{n:int(y) for n,y in(z.rsplit(' ',1) for z in L(x))}}
    for a in sorted(people):
        for D,q in((dist(E,a),f'Who can be traced back to {a} through a line of teachers and their students'),(dist(U,a),f'Whose line of students, and their students, leads to {a}')):
            for g,k in D.items():
                if k:
                    w=[b for b in sorted(B) if b not in dist(E,a) and b not in dist(U,a) and abs(B[b]-B[g])<=15]
                    for b in R.sample(w,min(3,len(w))):add('order','teachers',k,q,g,b)
# backups for ORDER: paths and ranks without dates
PATH=dict(blood=("On its way through the heart and lungs to the body, which does blood reach first","right atrium;tricuspid valve;right ventricle;pulmonary valve;pulmonary artery;pulmonary veins;left atrium;mitral valve;left ventricle;aortic valve;aorta"),food=("Which does food reach first","mouth;esophagus;stomach;duodenum;jejunum;ileum;cecum;ascending colon;transverse colon;descending colon;sigmoid colon;rectum"),ranks=("Which US Army rank is lower","private;corporal;sergeant;staff sergeant;master sergeant;second lieutenant;first lieutenant;captain;major;lieutenant colonel;colonel;brigadier general;major general;lieutenant general"),bible=("Which book comes first in the Bible","Ezra;Nehemiah;Esther;Job;Psalms;Proverbs;Ecclesiastes;Song of Solomon;Isaiah;Jeremiah;Lamentations;Ezekiel;Daniel;Hosea;Joel;Amos;Obadiah;Jonah;Micah;Nahum;Habakkuk;Zephaniah;Haggai;Zechariah;Malachi"))
for s,(q,t) in PATH.items():
    t=L(t)
    for k in NUM:
        for i in range(len(t)-k):add('order',s,k,q+' '*0,t[i],t[i+k]);J[-1]['pair']=J[-2]['pair']=f'{q}{i}'
# COUNTING: lists without well known numbers
LIST=dict(presidents=("Which US president came {} place{} after {}","William McKinley;Theodore Roosevelt;William Howard Taft;Woodrow Wilson;Warren G. Harding;Calvin Coolidge;Herbert Hoover;Franklin D. Roosevelt;Harry S. Truman;Dwight D. Eisenhower;John F. Kennedy;Lyndon B. Johnson;Richard Nixon;Gerald Ford;Jimmy Carter;Ronald Reagan;George H. W. Bush;Bill Clinton;George W. Bush;Barack Obama"),
 bible=("Which book comes {} place{} after {} in the Bible",PATH['bible'][1]),
 vicepresidents=("Which US vice president came {} place{} after {}","Henry A. Wallace;Harry S. Truman;Alben Barkley;Richard Nixon;Lyndon B. Johnson;Hubert Humphrey;Spiro Agnew;Gerald Ford;Nelson Rockefeller;Walter Mondale;George H. W. Bush;Dan Quayle;Al Gore;Dick Cheney;Joe Biden;Mike Pence;Kamala Harris;JD Vance"),
 primeministers=("Which British prime minister came {} place{} after {}","James Callaghan;Margaret Thatcher;John Major;Tony Blair;Gordon Brown;David Cameron;Theresa May;Boris Johnson;Liz Truss;Rishi Sunak;Keir Starmer"),
 popes=("Which pope came {} place{} after {}","Leo XIII;Pius X;Benedict XV;Pius XI;Pius XII;John XXIII;Paul VI;John Paul I;John Paul II;Benedict XVI;Francis;Leo XIV"),
 greek=("Which Greek letter comes {} place{} after {}","alpha;beta;gamma;delta;epsilon;zeta;eta;theta;iota;kappa;lambda;mu;nu;xi;omicron;pi;rho;sigma;tau;upsilon;phi;chi;psi;omega"),
 periods=("Which geological period came {} place{} after the {}","Cambrian;Ordovician;Silurian;Devonian;Carboniferous;Permian;Triassic;Jurassic;Cretaceous;Paleogene;Neogene;Quaternary"))
for s,(q,t) in LIST.items():
    t=L(t)
    for k in NUM:
        for i in range(len(t)-k):
            for off in((1,) if k==1 else (1,-1)):
                if i+k+off<len(t):add('counting',s,k,q.format(NUM[k],'s'*(k>1),t[i]),t[i+k],t[i+k+off])
def ask(x):
    b=dict(model=MODELS[sys.argv[1]],messages=[dict(role='user',content=x['prompt'])],temperature=0,reasoning_effort='none',max_tokens=24,response_format=dict(type='grammar',grammar='root ::= '+' | '.join(json.dumps(o,ensure_ascii=False) for o in sorted((x['gold'],x['wrong'])))))
    for n in range(6):
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request('https://api.fireworks.ai/inference/v1/chat/completions',data=json.dumps(b).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['FIREWORKS_API_KEY'],'User-Agent':'python'}),timeout=20));return dict(x,ok=r['choices'][0]['message']['content'].strip()==x['gold'],tok=r['usage']['prompt_tokens'])
        except Exception:time.sleep(1.5**n)
    return dict(x,ok=None,tok=0)
if sys.argv[1]=='show':
    A={m:json.load(open(f'{H}/examples-{m}.json')) for m in MODELS}
    for con,s in dict.fromkeys((x['con'],x['set']) for x in J):
        n=[len({x['pair'] for x in J if (x['con'],x['set'],x['k'])==(con,s,k)}) for k in NUM];print(f'{label(con):12} {s:15} questions at 1-5 facts {n}')
        for m in A:print(f'      {m:9}',' '.join('%4.0f'%(100*sum(v)/len(v)) if v else '   -' for k in NUM for v in [[x['ok'] for x in A[m] if (x['con'],x['set'],x['k'])==(con,s,k)]]))
else:
    t=time.time()
    f=f'{H}/examples-{sys.argv[1]}.json';old=json.load(open(f)) if os.path.exists(f) else J   # asks again only what is missing
    with ThreadPoolExecutor(40 if old is not J else 90) as p:out=list(p.map(lambda x:x if x.get('ok') is not None else ask(x),old))
    json.dump(out,open(f'{H}/examples-{sys.argv[1]}.json','w'),ensure_ascii=False);print(sys.argv[1],len(out),'failed',sum(x['ok'] is None for x in out),round(time.time()-t),'s, tokens',sum(x['tok'] for x in out))
