from pathlib import Path
L=Path(__file__).resolve().parent
R=L.parents[1]/'03_References'
p=L/'report_3.md';s=p.read_text('utf8')
if '传播与交叉' not in s:
 s=s.replace('**O1 与 O2 的选择取决于目标。**',"""**传播与交叉的单价若不确定，结论会变吗？** 还可以用同一表做一个不重新布线的代数检查。固定各板的平面弯曲、普通升降和空间件分项之和 B，取共同传播系数 α（dB/cm），令 X 为 V 的每通道平均交叉分量（dB）。以 V 为参照，零同层交点板 Z 的预测均值差为

**D = B(Z) − B(V) + α [ℓ(Z) − ℓ(V)] − X**，

其中 ℓ 为每通道平均长度，按整板总长（m）乘 100 再除 1024 换算为 cm。D 小于零表示 Z 的预测均值较低。

| 相对 V | B 的差 (dB) | ℓ 的差 (cm) | 取名义 α = 0.05、X = 0.077967 时的 D (dB) |
|---|---:|---:|---:|
| Z8204 | +0.347095 | +0.234674 | +0.280862 |
| O0 | −0.016300 | −2.831796 | −0.235857 |
| O2 | −0.025404 | −2.821543 | −0.244448 |

在上述固定分项和可加预算内，O0 与 O2 的前两项都非正，且 B 的差严格为负。因此对任意共同 α ≥ 0、X ≥ 0，二者的平均预测损耗都低于 V。Z8204 则须满足 X > 0.347095 + 0.234674α 才能优于 V。表中值由未舍入记录计算后显示六位小数。这一判断只针对三份固定布局的均值及上述两项变化，无法排除工艺同时改变弯曲、模型误差或串扰而使排序改变。可用[离线核验脚本](verify_references.py)随项目复算。

**O1 与 O2 的选择取决于目标。**""")
 p.write_text(s,'utf8')
p=R/'verify_references.py';s=p.read_text('utf8')
if 'nominal_effects' not in s:
 s=s.replace('    print("PASS  Paired arc', '''    nominal_effects={"Z8204":(0.347095,0.234674,0.280862),
                     "O0":(-0.016300,-2.831796,-0.235857),
                     "O2":(-0.025404,-2.821543,-0.244448)}
    for name,(target_b,target_l,target_delta) in nominal_effects.items():
        row=table[name]
        b=sum(delta(v,row,k) for k in ("planar_bend_db","vertical_transition_db","spatial_db"))
        length=delta(v,row,"total_m")*100/1024
        x=float(v["crossing_db"])
        require(x>=0 and float(row["crossing_db"])==0,name+" crossing costs")
        near(b,target_b)
        near(length,target_l)
        near(b+0.05*length-x,target_delta)
        near(b+0.05*length-x,delta(v,row,"mean_db"))
        require((b<0 and length<0)==(name!="Z8204"),name+" sign test")
        print(f"{name} minus V, in dB: D = {b:+.9f} {length:+.9f} alpha - X")
    print("PASS  Paired arc''')
 p.write_text(s,'utf8')
p=L/'report_4.md';s=p.read_text('utf8')
if 'python verify_references.py' not in s:
 s=s.replace('### 有差异的元数据如何处理',"""### 离线核验

在本目录运行 \`python verify_references.py\`，会比对 BibTeX、JSON、中文核验表和阅读索引。原项目完整保留时，运行 \`python verify_references.py --project\` 还会检查本地 PDF 的哈希、缓存的 DOI 注册目标、项目内链接，以及上文主消融、交叉分解与 v3 预算的算术。仅使用 Python 3.10 或更新版本的标准库，不启动网络请求或光学仿真。

### 有差异的元数据如何处理""")
 p.write_text(s,'utf8')
import render_report

