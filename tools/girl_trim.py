import re
PASSAGE=('An old village tale goes:@"Offer eight flowers and an@eternally shining stone, and@eternal love is promised."'
 ':The "eight flowers" are Charm Bell,@Mist Moon, Magic Red,@Moon Drop, Toy Flower,@Trick Blue, Fragrance Herb, and Cool Cocktail,'
 ':and the "eternally shining stone"@is a diamond.'
 ':Offer them at the church altar@for the best wedding with your@fiancee. Come to the church once@you have everything!'
 ':The whole village will@celebrate you both.').replace('fiancee','fiancée')
def trim(m, level=0):
    out={}
    for k,v in m.items():
        if 11<=k<=20 or 0<=k<=6:
            nv=[]
            for i,x in v:
                if 'This village has had@' in x:
                    a=x.index('This village has had@'); b=x.index('celebrate you both.')+len('celebrate you both.')
                    x=x[:a]+PASSAGE+x[b:]
                x=re.sub(r' +:',':',x)
                if x.startswith('(Spare)'): x='(Spare)'
                if level>=1:
                    x=re.sub(r'(?<![Nn]ot )(?<=[a-z] )really ','',x)
                    x=re.sub(r'(?<=[a-z] )very (?!much|well)','',x)
                    x=re.sub(r' just (?=[a-z])',' ',x)
                    x=x.replace('a little','a bit')
                if level>=2:
                    x=re.sub(r'!!+','!',x); x=re.sub(r'\.{4,}','...',x)
                if level>=3:
                    x=x.replace('Well, ',''); x=re.sub(r'(^|[:@])Oh, (\w)',lambda mo: mo.group(1)+mo.group(2).upper(),x); x=re.sub(r'(?<!What)(?<!what)(?<! a)(?<!any)(?<!this)(?<!that)(?<!every)(?<!of) kind of ',' ',x)
                nv.append((i,x))
            out[k]=nv
        else: out[k]=v
    return out
