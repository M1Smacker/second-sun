import numpy as np
from numba import njit
import math
TAU=2*np.pi

@njit(cache=False)
def xyz_gap(t, pb, t0, pp, tc, q, ap, cosb, cosp, omega, star, radii):
    """Circular, tilted analytic geometry in units of binary separation."""
    kb=TAU*(t-t0)/pb
    kp=TAU*(t-tc)/pp
    mu=q/(1.+q)
    r= -mu if star==0 else 1.-mu
    xs=r*np.sin(kb); ys=r*np.cos(kb)*cosb
    zp=ap*np.cos(kp)*np.sqrt(1.-cosp*cosp)
    zs=r*np.cos(kb)*np.sqrt(1.-cosb*cosb)
    xx=ap*np.sin(kp); yy=ap*np.cos(kp)*cosp
    xp=xx*np.cos(omega)-yy*np.sin(omega)
    yp=xx*np.sin(omega)+yy*np.cos(omega)
    if zp<=zs:
        return 1.0
    return (xp-xs)**2+(yp-ys)**2-radii**2

@njit(cache=False)
def bisect_cross(a,b,fa,pb,t0,pp,tc,q,ap,cosb,cosp,omega,star,rad):
    for _ in range(32):
        c=(a+b)/2.
        fc=xyz_gap(c,pb,t0,pp,tc,q,ap,cosb,cosp,omega,star,rad)
        if (fc>0)==(fa>0):
            a=c;fa=fc
        else:
            b=c
    return (a+b)/2.

@njit(cache=False)
def geometry(pb,t0,pp,tc,q,ap,cosb,cosp,omega,star,rad,half,reso):
    # Dense enough to localize valleys of the binary motion, then solve
    # edges and minima on the original continuous model, not a cadence grid.
    from_t=tc-half
    n=max(18,int(math.ceil(2.*half/(pb/reso))))
    step=2.*half/n
    arr=np.empty(n+1,np.float64)
    for i in range(n+1):
        t=from_t+step*i
        arr[i]=xyz_gap(t,pb,t0,pp,tc,q,ap,cosb,cosp,omega,star,rad)
    contacts=[]
    i=0
    while i<=n:
        if arr[i]<=0:
            a=i
            while i<n and arr[i+1]<=0:
                i+=1
            b=i
            left=from_t+a*step;right=from_t+b*step
            if a:
                left=bisect_cross(left-step,left,arr[a-1],pb,t0,pp,tc,q,ap,cosb,cosp,omega,star,rad)
            if b<n:
                right=bisect_cross(right,right+step,arr[b],pb,t0,pp,tc,q,ap,cosb,cosp,omega,star,rad)
            if right>left:
                contacts.append((left,right))
        elif 0 < i < n and arr[i] <= arr[i-1] and arr[i] <= arr[i+1] and arr[i-1]>0 and arr[i+1]>0:
            # Disjoint observed samples can entirely miss a grazing crossing.
            l=from_t+(i-1)*step; r=from_t+(i+1)*step
            lo,hi=l,r
            for _ in range(24):
                x=(2*lo+hi)/3
                y=(lo+2*hi)/3
                if xyz_gap(x,pb,t0,pp,tc,q,ap,cosb,cosp,omega,star,rad)<xyz_gap(y,pb,t0,pp,tc,q,ap,cosb,cosp,omega,star,rad):
                    hi=y
                else:
                    lo=x
            m=(lo+hi)/2.
            v=xyz_gap(m,pb,t0,pp,tc,q,ap,cosb,cosp,omega,star,rad)
            if v<0:
                a=bisect_cross(l,m,arr[i-1],pb,t0,pp,tc,q,ap,cosb,cosp,omega,star,rad)
                b=bisect_cross(m,r,v,pb,t0,pp,tc,q,ap,cosb,cosp,omega,star,rad)
                if b>a:
                    contacts.append((a,b))
        i+=1
    return contacts

