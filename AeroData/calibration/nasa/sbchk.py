import re,json,math,numpy as np
def load(f):
    D=[];
    for l in open(f):
        p=l.split()
        if p[0]=='M':D.append([float(p[1]),int(p[2]),[]])
        else:D[-1][2].append([int(x) for x in p])
    for m,p,r in D:
        assert len(r)==7 and len({len(x) for x in r})==1,(f,m)
        assert len(r[0])=={2:9,3:12,4:12,5:13,8:13,10:13}.get(m,8),(f,m,len(r[0]))
    return D
DS=[0,15,25,35,45,55,70,87.2]
if __name__=='__main__':
    t=re.sub(r'[ .,]','',open('addb.txt',encoding='utf8',errors='replace').read())
    for f in('sb_ca.txt','sb_cn.txt','sb_cm.txt'):
        D=load(f);n=0;miss=[]
        for m,p,r in D:
            R=np.array(r[:2]+[[0]*len(r[0])]+r[2:],float);X=np.array(DS)
            for i in range(8):
                for j in range(R.shape[1]):
                    v=int(R[i,j])
                    if v==0:continue
                    n+=1
                    if '%06d'%abs(v) in t:continue
                    # absent from OCR: also judge smoothness in alpha
                    k=[q for q in(j-1,j+1) if 0<=q<R.shape[1]];e=abs(v-R[i,k].mean()) if len(k)==2 else 0
                    miss.append((p,DS[i],j*5-10,v,round(e)))
            for i in range(1,8):
                for j in range(1,R.shape[1]-1):
                    pass
        print(f,n,'cells,',len(miss),'not in OCR; roughest:',sorted(miss,key=lambda x:-x[4])[:14])
