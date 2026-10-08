"""Desenho tecnico da interpretacao; nao e simulacao optica."""
import json, math
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Rectangle
ROOT=Path(__file__).resolve().parents[1]
p=json.loads((Path(__file__).with_name('parametros_v2.json')).read_text(encoding='utf-8'))
s=p['linha']; a=math.radians(s['angulo']); h=s['altura_face_ativa']; x=s['x']; hit=x-h*math.tan(a)
fig,axes=plt.subplots(2,1,figsize=(13,8),gridspec_kw={'height_ratios':[1,1.15]})
fig.patch.set_facecolor('#f3f5f6')
for ax in axes: ax.set_facecolor('#f3f5f6'); ax.set_aspect('equal'); ax.set_xlim(-150,150); ax.grid(alpha=.14)
ax=axes[0]; ax.set_ylim(-9,88); ax.axhline(0,color='#222',lw=2); ax.text(0,-7,'CHAO • Z = 0 mm',ha='center',size=9)
ax.add_patch(Rectangle((-103,58),206,4,fc='#d2dbe0',ec='#647580'))
ax.text(0,65,'CHASSIS / CENTRO DO ROBO',ha='center',color='#52616b')
for sign,label in [(1,'FRENTE +X'),(-1,'TRASEIRA -X')]:
    cx=sign*x; end=sign*hit; dx=9*math.cos(a); dz=9*math.sin(a)
    ax.plot([cx-dx,cx+dx],[h+sign*dz,h-sign*dz],lw=6,color='#00878b')
    ax.annotate('',(end,0),(cx,h),arrowprops={'arrowstyle':'-|>','lw':2.3,'color':'#e77929'})
    ax.scatter([cx],[h],s=70,facecolors='white',edgecolors='#152d3d',zorder=5)
    ax.text(cx,40,label,ha='center',weight='bold',fontsize=10)
    ax.text(cx,32,'eixo Y (transversal)',ha='center',fontsize=9)
    ax.plot([cx,cx],[0,h+9],ls=':',color='#86969c')
    ax.plot([end-5,end+5],[0,0],lw=5,color='#e77929')
    ax.text(sign*76,20,'45°',ha='center',color='#e77929',weight='bold')
    ax.text(sign*63,7,'zona observada',ha='center',fontsize=9)
ax.set_ylabel('Altura Z (mm)'); ax.set_title('VISTA LATERAL • inclinacao longitudinal, nao rotacao em planta',loc='left',weight='bold')
ax.text(0,36,f'Face ativa: {h:g} mm do chao\nPercurso central: h/cos(45°) = {h/math.cos(a):.2f} mm\nIntersecao central no chao: X = ±{hit:.1f} mm',ha='center',size=10)
ax=axes[1]; ax.set_ylim(-62,62); ax.add_patch(Rectangle((-103,-52),206,104,fill=False,ls='--',ec='#98a7ad'))
for sign,label in [(1,'FRENTE'),(-1,'TRASEIRA')]:
    ax.add_patch(Rectangle((sign*x-6.36,-39),12.72,78,fc='#00878b',alpha=.7))
    ax.plot([sign*x,sign*x],[-49,49],color='#152d3d',ls='-.',lw=1)
    for yy in [-32,-16,0,16,32]:
        ax.annotate('',(sign*hit,yy),(sign*x,yy),arrowprops={'arrowstyle':'->','color':'#e77929'})
        ax.scatter([sign*hit],[yy],s=20,c='#e77929')
    ax.text(sign*x,54,label,ha='center',weight='bold')
ax.text(0,27,'Laranja: normais da face ativa\nseguem para baixo e para dentro',ha='center',color='#b95e1c')
ax.text(0,-22,'Eixos de inclinacao paralelos a Y\n5 pontos nominais por sensor (passo 16 mm)\nFeixe e campo real NAO caracterizados',ha='center',fontsize=10)
ax.set_xlabel('Longitudinal X (mm)'); ax.set_ylabel('Transversal Y (mm)'); ax.set_title('VISTA SUPERIOR • placas transversais, montagem simetrica',loc='left',weight='bold')
fig.suptitle('ROBOTFACTORY PICO / V2 • INTERPRETACAO DOS DOIS SENSORES',fontsize=15,weight='bold')
fig.text(.5,.02,'Geometria nominal provisoria. Regular altura ±4 mm e calibrar a leitura em pista antes de validar os suportes.',ha='center',color='#ad4d21')
fig.tight_layout(rect=(0,.045,1,.95))
out=ROOT/'04_Visualizacao'
fig.savefig(out/'01_Interpretacao_Sensores_45.png',dpi=170)
fig.savefig(out/'01_Interpretacao_Sensores_45.svg')
print('Diagrama criado: '+str(out))
