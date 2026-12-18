"""The other editions of the Mahābhārata, laid beside our text to tell a misprint of the e-book from a reading of its own.
Never a source of the text: a reading of another edition is not taken (reconciliation.md).

  D  the Calcutta text as printed with M. N. Dutt's English (the `itihasa` corpus): closest to Gita Press, sometimes sharing its slips
  K  the Kumbakonam edition (SARIT, CC BY-SA)      B  the critical edition, consulted only

    python3 witness.py fetch            the editions, into ~/.cache/scriptures-witness/mahabharata (outside the repository)
    python3 witness.py match            the nearest line of each edition to every line of ours (about 3 minutes; needs rapidfuzz)
    python3 witness.py show ID ...      a verse, the Hindi, our English, and each edition's line
    python3 witness.py test FILE        a file of proposed corrections (id, printed, correct, reason, English): each `printed` stands once
"""
import re,json,glob,gzip,collections,pickle,os,subprocess,sys
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(HERE)+'/'; W=os.path.expanduser('~/.cache/scriptures-witness/mahabharata/')
REPOS={'SARIT-corpus':'https://github.com/sarit/SARIT-corpus.git','sloka-texts':'https://github.com/dilipreddy9880-svg/sloka-texts.git','mahabharatam':'https://github.com/suhasm/mahabharatam.git'}
def fetch():
    os.makedirs(W,exist_ok=True)
    for n,u in REPOS.items():
        if os.path.isdir(W+n): continue
        big=n=='SARIT-corpus'
        subprocess.run(['git','clone','-q','--depth','1']+(['--filter=blob:none','--no-checkout'] if big else [])+[u,W+n],check=True)
        if big: subprocess.run(['git','-C',W+n,'checkout','HEAD','--','mahabharata-devanagari.xml'],check=True)
def N(s):
    """A line without what editions write each in their own way: spaces, marks, the class nasal, doubled letters."""
    s=re.sub(r'[^\u0900-\u0963\u0970-\u097f]','',s).replace('ऽ','').replace('\u0901','\u0902').replace('ळ','ल').replace('ॐ','').replace('।','').replace('॥','')
    s=re.sub(r'[ङञणनम]्(?=[क-भ])','ं',s)
    s=re.sub('म्(?=[यरलवशषसहक-म])','ं',s); s=re.sub('म्$','ं',s)
    s=re.sub('[नञ]्(?=[शचछ])','ं',s); s=s.replace('त्श','च्छ').replace('ंछ','ंश').replace('त्त्र','त्र').replace('त्त्व','त्व'); s=re.sub('त्(?=[गघदधबभयरवनमह])','द्',s)
    s=s.replace('ह्ल','ह्र').replace('फाल्गुन','फल्गुन').replace('पांचाल','पंचाल').replace('लोम','रोम').replace('ऋष्य','ऋश्य').replace('श्श','ःश').replace('ष्ष','ःष').replace('स्स','ःस')
    s=re.sub('र्([क-ह])्\\1','र्\\1',s); s=re.sub('र्([चछजझटडतदबप])्([छझठढथधभफ])',r'र्\2',s)
    return s
def ours():
    out={};k=None
    for l in open(R+'text.txt'):
        if l.startswith('[take '): k=None
        elif l.startswith('['): k=l[1:].split(' ')[0].rstrip(']\n'); out[k]=[]
        elif l.startswith('@') or l.startswith('#'): k=None if l.startswith('@') else k
        elif k: out[k].append(l.rstrip('\n'))
    return out
def lines(w):
    if w=='D':
        for f in ('train','dev','test'):
            for l in gzip.open(W+f'sloka-texts/sources/itihasa/{f}.sn.gz','rt'):
                for x in re.split('[।॥|]+',l):
                    if len(x)>15: yield x
    if w=='K':
        t=open(W+'SARIT-corpus/mahabharata-devanagari.xml').read()
        for x in re.findall(r'<(?:l|p|seg)\b[^>]*>(.*?)</(?:l|p)>',t,re.S):
            x=re.sub('<note.*?</note>','',x,flags=re.S); x=re.sub('<[^>]+>','',x)
            for y in re.split('[।॥]+',x):
                if len(y)>15: yield re.sub(r'\s+',' ',y).strip()
    if w=='B':
        for f in sorted(glob.glob(W+'mahabharatam/mahabharatam*.json')):
            for x in json.load(open(f))['data']:
                for y in re.split('[।॥]+',x.get('v') or ''):
                    if len(y)>15: yield y.strip()
G=7
def build(w):
    LS=list(dict.fromkeys(lines(w))); NL=[N(x) for x in LS]; ix=collections.defaultdict(list)
    for i,s in enumerate(NL):
        for j in range(0,len(s)-G+1): ix[s[j:j+G]].append(i)
    return LS,NL,ix
def best(s,NL,ix):
    """nearest witness line to our normalised line: (distance, index)"""
    c=collections.Counter()
    for j in range(0,len(s)-G+1):
        p=ix.get(s[j:j+G])
        if p and len(p)<400:
            for i in p: c[i]+=1
    b=None
    for i,n in c.most_common(6):
        if n<3: break
        d=DIST(s,NL[i])
        if b is None or d<b[0]: b=(d,i)
    return b
def match():
    global DIST
    from rapidfuzz.distance import Levenshtein; DIST=Levenshtein.distance
    O=ours(); res={}
    for w in 'DKB':
        LS,NL,ix=build(w); r={}
        for k,v in O.items():
            if k.endswith('iti'): continue
            for a,l in enumerate(v):
                if len(l)<14 or re.search('(उवाच|ऊचुः|ऊचतुः)$',l.strip()): continue
                s=N(l); b=best(s,NL,ix)
                if b and b[0]<=max(3,0.3*len(s)): r[k,a]=(b[0],LS[b[1]])
        res[w]=r; print(w,len(r),'lines found,',sum(x[0]==0 for x in r.values()),'the same')
    pickle.dump(res,open(W+'lines.pkl','wb'))
def show(ids):
    O=ours(); res=pickle.load(open(W+'lines.pkl','rb')); h=json.load(open(R+'meanings/hi/gitapress.json'))['m']; e=json.load(open(R+'meanings/en/scriptures.json'))['m']; ks=list(O)
    for k in ids:
        print('#',k)
        for i,l in enumerate(O[k]):
            print('  ',l)
            for w in 'DKB':
                if (k,i) in res[w]: print('     ',w,res[w][k,i][1])
        j=ks.index(k); hk=next((x for x in ks[j:j+12] if x in h),None); print('  HI',hk,(h.get(hk) or '')[:900]); print('  EN',e.get(k))
def test(f):
    O=ours(); n=bad=0
    for l in open(f):
        if not l.strip(): continue
        x=l.rstrip('\n').split('\t'); n+=1
        if len(x)!=5: print(len(x),'fields:',l[:80]); bad+=1; continue
        if x[2] in '=?': continue
        c=sum(y.count(x[1]) for y in O.get(x[0],[]))
        if c!=1 or x[1]==x[2]: print('found',c,'times:',x[0],x[1]); bad+=1
    print(n,'lines',bad,'failures')
if __name__=='__main__':
    a=sys.argv[1:]
    if a[:1]==['fetch']: fetch()
    elif a[:1]==['match']: match()
    elif a[:1]==['show']: show(a[1:])
    elif a[:1]==['test']: test(a[1])
    else: print(__doc__)
