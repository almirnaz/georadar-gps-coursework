from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
data = root / 'program' / 'results'
out = root / 'figures'
out.mkdir(exist_ok=True)
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10})

def rows(name):
    with (data/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

r = rows('gap_36_estimates.csv')
fig, ax = plt.subplots(figsize=(7, 3.2))
ax.plot([float(x['true_x_m']) for x in r],
        [float(x['true_y_m']) for x in r], label='Эталон')
ax.plot([float(x['estimated_x_m']) for x in r],
        [float(x['estimated_y_m']) for x in r], '--', label='Интерполяция')
ax.set(xlabel='x, м', ylabel='y, м')
ax.grid(alpha=.25); ax.legend(ncol=2)
fig.tight_layout(); fig.savefig(out/'trajectory.png', dpi=180); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 3))
ax.plot([float(x['time_s']) for x in r], [float(x['error_m']) for x in r])
ax.axvspan(29,66,color='gray',alpha=.15,label='Интервал без внутренних GPS-точек')
ax.set(xlabel='Время, с', ylabel='Ошибка координат, м')
ax.grid(alpha=.25); ax.legend(fontsize=9)
fig.tight_layout(); fig.savefig(out/'error.png',dpi=180); plt.close(fig)

r=rows('search_summary.csv')
fig,ax=plt.subplots(figsize=(7,3.2))
for method,label in [('own','Собственный поиск'),('bisect','bisect_left')]:
    part=[x for x in r if x['method']==method]
    ax.plot([int(x['size']) for x in part],
            [float(x['median_us']) for x in part],'o-',label=label)
ax.set(xscale='log',xlabel='Число меток времени',ylabel='Медиана, мкс/запрос')
ax.grid(alpha=.25);ax.legend()
fig.tight_layout();fig.savefig(out/'search.png',dpi=180);plt.close(fig)

r=rows('moisture_map.csv')
fig,ax=plt.subplots(figsize=(7,3.2))
sc=ax.scatter([float(x['x_m']) for x in r],[float(x['y_m']) for x in r],
              c=[float(x['predicted_moisture']) for x in r],s=9,cmap='viridis')
marked=[x for x in r if x['position_flag']=='check_position'][::7]
ax.scatter([float(x['x_m']) for x in marked],[float(x['y_m']) for x in marked],
           marker='x',color='black',s=30,label='Проверить привязку')
fig.colorbar(sc,ax=ax,label='Учебная оценка влажности, %')
ax.set(xlabel='x, м',ylabel='y, м');ax.legend(fontsize=9)
fig.tight_layout();fig.savefig(out/'moisture.png',dpi=180);plt.close(fig)
