"""Analytic edge-on foreground orbit aliases, with 045-style two-anchor phase roots."""
import math
from dataclasses import dataclass
from scipy.optimize import brentq

TAU = 2 * math.pi
P_MIN, P_MAX = 4., 10.
Q_MIN, Q_MAX = .35, 1.
ROOT_EPS = 2.e-11

@dataclass(frozen=True)
class Alias:
    period: float
    phase: float
    primary_anchor: int
    second_anchor: int
    cycle: int

def coefficients(t, q):
    if not Q_MIN <= q <= Q_MAX:
        raise ValueError("q outside supported monotonic-derivative envelope")
    u = q / (1 + q)
    v = math.cos(TAU * math.remainder(t, 1.))
    return (-u * v, (1 - u) * v)

def alpha(c, x):
    return math.acos(c*x)/TAU

def phase_difference(x, span, a, b):
    return span * x**1.5 - alpha(b,x) + alpha(a,x)

def derivative(x, span, a, b):
    return 1.5*span*math.sqrt(x) + (b/math.sqrt(1-(b*x)**2)-a/math.sqrt(1-(a*x)**2))/TAU

def split_points(span, a, b, p_min=P_MIN, p_max=P_MAX):
    # On this domain |c*x|<1/sqrt(7). The derivative in x of
    # c/sqrt(x*(1-c^2*x^2)), differentiated in c, has sign of
    # (7*c^2*x^2-1). Thus derivative(x)/sqrt(x) is monotonic, with
    # its direction determined by a versus b. At most one extremum.
    lo,hi=p_max**(-2/3),p_min**(-2/3)
    if max(abs(a),abs(b))*hi>=1/math.sqrt(7):
        raise ValueError("unproved alias domain")
    dl,dh=derivative(lo,span,a,b),derivative(hi,span,a,b)
    pts=[lo,hi]
    if dl*dh<0:
        pts.insert(1, brentq(derivative,lo,hi,args=(span,a,b),xtol=1e-14))
    return pts

def branch_roots(span, a, b, p_min=P_MIN, p_max=P_MAX):
    result=[]
    f=lambda x:phase_difference(x,span,a,b)
    pts=split_points(span,a,b,p_min,p_max)
    for lo,hi in zip(pts,pts[1:]):
        fl,fh=f(lo),f(hi)
        for k in range(math.ceil(min(fl,fh)-ROOT_EPS),math.floor(max(fl,fh)+ROOT_EPS)+1):
            if abs(fl-k)<=ROOT_EPS: x=lo
            elif abs(fh-k)<=ROOT_EPS: x=hi
            elif (fl-k)*(fh-k)>=0: continue
            else: x=brentq(lambda y:f(y)-k,lo,hi,xtol=1e-14)
            p=x**(-1.5)
            if not any(k==j and abs(p-w)<=1e-8 for j,w in result): result.append((k,p))
    return sorted(result)

def solve(a, b, q):
    if not (math.isfinite(a) and math.isfinite(b) and b>a):
        raise ValueError("distinct finite chronological anchors required")
    records=[]
    for i,ca in enumerate(coefficients(a,q)):
        for j,cb in enumerate(coefficients(b,q)):
            for k,p in branch_roots(b-a,ca,cb):
                phase=(alpha(ca,p**(-2/3))-a/p)%1.
                records.append(Alias(p,phase,i,j,k))
    return sorted(records,key=lambda r:(r.period,r.primary_anchor,r.second_anchor,r.cycle))

def projected_residual(t,q,alias,component):
    return alias.period**(2/3)*math.cos(TAU*math.remainder(t/alias.period+alias.phase,1.)) - coefficients(t,q)[component]

def in_foreground(t,alias):
    # p^(2/3)*sin(acos(x/a)) > maximum binary line-of-sight
    # amplitude on this domain, and the positive branch was used.
    return math.sin(TAU*math.remainder(t/alias.period+alias.phase,1.))>0
