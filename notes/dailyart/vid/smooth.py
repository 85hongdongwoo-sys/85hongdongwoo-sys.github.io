import sys,json,numpy as np,cv2
sys.path.insert(0,'/home/claude/pbnm2'); import gen
def smooth(lbl,K,sig=3.0,minA=250):
    acc=np.stack([cv2.GaussianBlur((lbl==k).astype(np.float32),(0,0),sig) for k in range(K)])
    out=acc.argmax(0).astype(np.uint8)
    for _ in range(3):
        for k in range(K):
            n,comp,st,_=cv2.connectedComponentsWithStats((out==k).astype(np.uint8),connectivity=4)
            for ci in np.where(st[1:,cv2.CC_STAT_AREA]<minA)[0]+1:
                m=comp==ci; ring=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8)).astype(bool)&~m
                nb=out[ring]; nb=nb[nb!=k]
                if len(nb): out[m]=np.bincount(nb).argmax()
    return out
if __name__=='__main__':
    pv=sys.argv[1]; sig=float(sys.argv[2])
    d=json.load(open(pv+'.json')); lbl=np.load(pv+'_lbl.npy'); K=len(d['paints'])
    s=smooth(lbl,K,sig)
    P=[{'parts':p['parts'],'rgb':p['rgb']} for p in d['paints']]
    pk=gen.pack(s,P); d['marks']=pk['marks']
    np.save(pv+'_lbl.npy',s); json.dump(d,open(pv+'.json','w'))
    print(pv,'changed',round((s!=lbl).mean()*100,1),'% marks',len(d['marks']))
