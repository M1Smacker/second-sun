"""Render a fixed six-item producer preview, with no truth or tier access."""
from pathlib import Path
import os,json
ROOT=Path(__file__).resolve().parents[3]; OUT=ROOT/'data/astra/046d'
os.environ['MPLCONFIGDIR']=str(OUT/'matplotlib-cache')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
def main():
    fig,axes=plt.subplots(6,2,figsize=(13,17))
    for j,part in enumerate(('practice','scored')):
        deck=json.loads((OUT/f'deck-{part}.json').read_text(encoding='utf-8'))
        for k,item in enumerate(deck['items'][:3]):
            row=j*3+k
            for ax,key,lo,hi in ((axes[row,0],'p1',0,28),(axes[row,1],'p2',item['t_lo'],item['t_hi'])):
                y=np.array([np.nan if x is None else x/item['sigma'] for x in item[key]])
                x=lo+(np.arange(len(y))+.5)*(hi-lo)/len(y)
                ax.plot(x,y,color='#242b35',linewidth=.8)
                for a,b in item['ecl']:ax.axvspan(a,b,color='#b7c4d9',alpha=.3)
                ax.axvline(item['tc'],color='#bd6945',linewidth=.8)
                ax.set_xlim(lo,hi);ax.set_ylabel('Display noise units');ax.set_xlabel('Shifted days')
            axes[row,0].set_title(part+' sample '+str(k+1)+'; period '+str(round(item['binary_period'],2))+' days')
            axes[row,1].set_title('Close-up')
    fig.tight_layout();fig.savefig(OUT/'preview.png',dpi=110);plt.close(fig)
    print('Rendered six fixed items, no truth or tier read')
if __name__=='__main__':main()
