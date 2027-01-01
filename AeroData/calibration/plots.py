# plots.py folder : the README's figures of the tables above 50 deg and of the elevons, flap and ailerons, from nasa/*.csv
import csv,sys,os,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':['Segoe UI','DejaVu Sans'],'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#b5b4ae','axes.linewidth':1,
 'xtick.color':'#666666','ytick.color':'#666666','axes.labelcolor':'#666666','text.color':'#191919','axes.grid':True,'grid.color':'#e6e5e0','grid.linewidth':.8,'axes.axisbelow':True})
COL=['#257de0','#f47230','#00b894'];o=sys.argv[1]
def rd(f):return [{k:float(v) for k,v in q.items()} for q in csv.DictReader(open('nasa/%s.csv'%f))]
def line(ax,x,y,c,lab=None,ls='-'):ax.plot(x,y,linestyle=ls,color=c,lw=2,label=lab,solid_capstyle='round')
V=rd('orbiter_vehicle')
fig,X=plt.subplots(1,3,figsize=(12,4.3))
for ax,k,t in zip(X,('cl','cd','cm'),('Lift coefficient','Drag coefficient','Pitching moment coefficient, nose up')):
    for c,(m,end) in zip(COL,((10,50),(3,45))):
        q=[r for r in V if r['mach']==m];lo=[r for r in q if r['alpha']<=end];hi=[r for r in q if r['alpha']>=end]
        line(ax,[r['alpha'] for r in lo],[r[k] for r in lo],c,'Mach %g, NASA data book'%m);line(ax,[r['alpha'] for r in hi],[r[k] for r in hi],c,'Mach %g, estimate'%m,(0,(3,1.6)))
    ax.set_title(t,loc='left',fontweight='bold',fontsize=12);ax.set_xlabel('Angle of attack, degrees');ax.set_xlim(-10,90);ax.set_xticks(range(-10,91,20));ax.axhline(0,color='#b5b4ae',lw=1,zorder=1)
h,l=X[0].get_legend_handles_labels();fig.legend(h,l,loc='upper left',ncol=4,frameon=False,bbox_to_anchor=(.035,1));fig.tight_layout(rect=(0,0,1,.93));fig.savefig(o+'/high_angle.png',dpi=130);plt.close(fig)
fig,X=plt.subplots(1,3,figsize=(12,4.5));CASE=((10,40,'Entry: Mach 10 at 40°'),(1.5,10,'Mach 1.5 at 10°'),(.25,10,'Landing: Mach 0.25 at 10°'))
for ax,f,k,x,t,xl in zip(X,('elevon','flap','aileron'),('cm','cm','cl_per_deg'),('deflection','deflection','elevon'),('Pitching moment from elevons','Pitching moment from body flap','Roll per degree of aileron'),('Elevons, degrees (trailing edge down +)','Body flap, degrees (trailing edge down +)','Mean elevon position, degrees')):
    T=rd(f)
    for c,(m,a,lab) in zip(COL,CASE):
        q=[r for r in T if r['mach']==m and r['alpha']==a];line(ax,[r[x] for r in q],[r[k] for r in q],c,lab);ax.plot([r[x] for r in q],[r[k] for r in q],'o',color=c,ms=7,mec='white',mew=1.5)
    ax.set_title(t,loc='left',fontweight='bold',fontsize=12);ax.set_xlabel(xl);ax.axhline(0,color='#b5b4ae',lw=1,zorder=1)
h,l=X[0].get_legend_handles_labels();fig.legend(h,l,loc='upper left',ncol=3,frameon=False,bbox_to_anchor=(.035,1));fig.tight_layout(rect=(0,0,1,.93));fig.savefig(o+'/control_surfaces.png',dpi=130)
