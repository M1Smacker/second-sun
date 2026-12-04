from itertools import combinations
import json

def union(rows, lo, hi):
    out=[]
    for a,b in sorted((max(a,lo),min(b,hi)) for a,b in rows):
        if b<=a:continue
        if out and a<=out[-1][1]:out[-1]=(out[-1][0],max(b,out[-1][1]))
        else:out.append((a,b))
    return out

def shared(a,b,window_a,window_b):
    x=union(a,*window_a);y=union(b,*window_b)
    i=j=count=0
    while i<len(x) and j<len(y):
        l,h=x[i]; L,H=y[j]
        count+=max(0,min(h,H)-max(l,L))
        if h<=H:i+=1
        if H<=h:j+=1
    return count

def worst_bound(A,B,G,mA,mB):
    return max(0,G-mA-mB)

def exercise():
    a=list(range(0,10)); b=list(range(5,15))
    A=(0,10);B=(5,15)
    as_=[[(i,i+1) for i in a if i not in gone] for gone in combinations(a,2)]
    bs_=[[(i,i+1) for i in b if i not in gone] for gone in combinations(b,2)]
    low=min(shared(x,y,A,B) for x in as_ for y in bs_)
    high=max(shared(x,y,A,B) for x in as_ for y in bs_)
    assert low==worst_bound(10,10,5,2,2)==1 and high==5
    assert shared([(0,3),(1,4)],[(1,2)],(0,2),(0,2))==1 # clip and dedup
    assert shared([(0,2)],[(2,3)],(0,4),(0,4))==0  # touching endpoints
    assert shared([(0,10)],[(5,15)],A,B)==5 # perfect observed
    assert shared([(0,2),(8,10)],[(2,8)],A,B)==0 # footprints overlap but no coobserved time
    # Numerically finite 10-minute bins can contain only sparse good exposures.
    x=[(0,2),(4,6),(10,12),(14,16),(20,22),(24,26),(30,32),(34,36)]
    y=[(2,4),(6,8),(12,14),(16,18),(22,24),(26,28),(32,34),(36,38)]
    assert all(sum(t<=l<t+10 for l,h in x)==2 and sum(t<=l<t+10 for l,h in y)==2 for t in range(0,40,10))
    assert shared(x,y,(0,40),(0,40))==0
    print(json.dumps(dict(pairs=len(as_)*len(bs_),worst_common_support=low,
       best_common_support=high,window_width=10,geometric_overlap=5,positive_measure_proven=False,
       sparse_fully_finite_bins_counterexample=True)))

if __name__=='__main__':exercise()