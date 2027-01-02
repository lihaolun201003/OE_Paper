import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const { Workbook, SpreadsheetFile, FileBlob } = await import('@oai/artifact-tool').catch(()=>import(pathToFileURL(createRequire(process.execPath).resolve('@oai/artifact-tool')).href));
import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import assert from 'node:assert/strict';
const here=path.dirname(fileURLToPath(import.meta.url));
const root=path.resolve(here,'../..'),source=path.join(root,'09_Origin_Data');
const out=path.join(root,'outputs','01a2d64d-f27e-7181-b428-20ade277d71b');
const target=path.join(out,'Fig5b.xlsx');
const read=async name=>JSON.parse(await fs.readFile(path.join(source,name+'.json'),'utf8'));
const [data,valid,modules,structures,stages,history]=await Promise.all(['Fig5b','Validation_Summary','Module_Switches','Structure_Counts','Stage_Times','Convergence_History'].map(read));
const wb=Workbook.create({defaultFont:'Helvetica Neue'});
const font={name:'Helvetica Neue',size:10,color:'#20364A'};
const heading={...font,bold:true,color:'#153B55'};
const cols='ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const main=wb.worksheets.add('Fig5b');
const tables=[];
const summary=data.map(t=>[t.group+'  '+t.method,t.layer_optimization,t.geometric_optimization,t.crossing_free_routing,t.routed_channels,t.crossings,t.transitions??'n.a.',t.length_m??'n.a.',t.runtime_s]);
const h1=['Method','Layer optimization','Geometric optimization','Crossing-free routing','Routed channels','Crossings','Transitions','Length (m)','Runtime (s)'];
main.showGridLines=false;
function cell(s,a,v){s.getRange(a).values=[[v]];}
function band(addr){let r=main.getRange(addr);r.format.fill='#E1EEF0';r.format.font=heading;r.format.borders={preset:'outside',color:'#CDDCE2',style:'thin'};}
function titles(r){r.format.fill='#F2F2F2';r.format.font=heading;r.format.wrapText=true;r.format.horizontalAlignment='center';r.format.verticalAlignment='center';r.format.rowHeight=32;}
function mark(n){cell(main,'A'+n,'x');main.getRange('A'+n).format.font={...font,color:'#B5C5D1'};}
let scope=main.getRange('A1:J33');
scope.format.font=font;scope.format.rowHeight=18;scope.format.verticalAlignment='center';
[2,38,16,17,18,15,14,15,18,15].forEach((w,i)=>main.getCell(0,i).format.columnWidth=w);
cell(main,'B2','Fig. 5(b)   全板高度搜索消融实验');
main.getRange('B2').format.font={...heading,size:14};main.getRange('B2:J2').format.rowHeight=26;
main.getRange('B2:J2').format.borders={bottom:{style:'thin',color:'#9ABBC8'}};
cell(main,'B3','Fig5b');
cell(main,'C3','四组均未全通。首表交叉数只统计验收子集，全板交叉数见第 22 至 25 行。使用 Fig. 5(a) 的 weave 框架，种子 11，单线程，迭代编号上限 760，总时限 3,600 秒。');
main.getRange('C3:J3').format.font={...font,italic:true,color:'#426271'};
main.getRange('B5:J9').values=[h1,...summary];mark(5);
titles(main.getRange('B5:J5'));
main.getRange('C6:E9').format.horizontalAlignment='center';
main.getRange('F6:J9').format.horizontalAlignment='right';
main.getRange('F6:H9').setNumberFormat('#,##0');
main.getRange('I6:I9').setNumberFormat('0.000000000');
main.getRange('J6:J9').setNumberFormat('0.000');
main.getRange('B6:J9').format.rowHeight=22;
main.getRange('F6:F9').format.font=heading;
main.getRange('F6:F9').conditionalFormats.add('cellIs',{operator:'lessThan',formula:1024,format:{fill:'#FFF2CA',font:{bold:true,color:'#674403'}}});
cell(main,'B11','无冲突子集与整板验收结果');mark(11);band('B11:J11');
main.getRange('B12:J12').format.rowHeight=6;
main.getRange('B13:J13').values=[['组别','未布通','布通率','唯一交叉路对','几何违规','未决','子集或整板合格','整板通过','DP 调用']];
titles(main.getRange('B13:J13'));
main.getRange('B14:J17').values=data.map(x=>[x.group,null,null,x.unique_pairs,x.geometry_violations,x.unresolved,x.independent_geometry_pass?'是':'否',x.board_pass?'是':'否',x.dp_calls]);
main.getRange('C14:D17').formulas=data.map((x,i)=>['=IF(COUNT(F'+(6+i)+')=1,1024-F'+(6+i)+',"n.a.")','=IF(COUNT(F'+(6+i)+')=1,F'+(6+i)+'/1024,"n.a.")']);
main.getRange('C14:J17').format.horizontalAlignment='right';
main.getRange('C14:C17').setNumberFormat('#,##0');main.getRange('D14:D17').setNumberFormat('0.00%');main.getRange('J14:J17').setNumberFormat('#,##0');
main.getRange('B14:J17').format.rowHeight=20;
main.getRange('I14:I17').conditionalFormats.addCustom('=I14="否"',{fill:'#FCE8E4',font:{color:'#872E24',bold:true}});
cell(main,'B19','终点全部 1,024 条线路的独立检查');mark(19);band('B19:J19');
main.getRange('B20:J20').format.rowHeight=6;
main.getRange('B21:J21').values=[['组别','终点迭代编号','待解冲突路对','真实交叉事件','唯一交叉路对','几何违规','未决项','候选评估次数','首次全通 (s)']];
titles(main.getRange('B21:J21'));
const raw=data.map(x=>[x.group,x.native_final_iteration,x.native_pending_pairs,x.terminal_all_crossings,x.terminal_all_unique_pairs,x.terminal_all_violations,x.terminal_all_unresolved,x.candidate_evaluations,x.first_full_s??'n.a.']);
main.getRange('B22:J25').values=raw;
main.getRange('C22:I25').setNumberFormat('#,##0');main.getRange('J22:J25').setNumberFormat('#,##0.000');
main.getRange('C22:J25').format.horizontalAlignment='right';main.getRange('B22:J25').format.rowHeight=20;
cell(main,'B27','读表说明');mark(27);band('B27:J27');
main.getRange('B28:J28').format.rowHeight=6;
for(const [i,s]of [
 '上表统计未涉及终点占用冲突的线路。若未全通，剔除每对待解冲突涉及的双方，再独立检查剩余子集。',
 '下表保留全部线路并重新计算真实同层交叉。求解器的占用冲突还包括潜在间距问题，两项计数含义不同。',
 'n.a. 表示没有可用的整板指标。“验证”页的 subset 和 full_attempt 均不可用于合格整板的性能比较。',
 '求解时间含端口读入、分层、候选、全板搜索和实际触发的优化，独立几何验收另计。',
 '每组从原始端口启动。同一初始投影库内按分层开关配对。单种子结果只描述本次运行。'
].entries())cell(main,'B'+(29+i),s);
const num='#,##0',sec='0.000',pct='0.00%',len='0.000000000';
function addTable(name,id,items,fields) {
  const sheet=wb.worksheets.add(name);
  const n=fields.length,m=items.length;
  const rows=items.map(item=>fields.map(([key])=>typeof item[key]==='boolean'?(item[key]?'是':'否'):item[key]??null));
  const scope=sheet.getRangeByIndexes(0,0,m+1,n);
  scope.values=[fields.map(f=>f[1]),...rows];
  const t=sheet.tables.add('A1:'+cols[n-1]+(m+1),true,id);
  t.style='TableStyleLight1';t.showFilterButton=true;t.showBandedRows=false;
  scope.format.font=font;scope.format.rowHeight=18;scope.format.verticalAlignment='center';
  fields.forEach(([,label,w,fmt],j)=>{
    const r=sheet.getRangeByIndexes(1,j,m,1);
    r.format.columnWidth=w;
    if (fmt) {r.setNumberFormat(fmt);r.format.horizontalAlignment='right';}
    else r.format.horizontalAlignment='left';
  });
  titles(sheet.getRangeByIndexes(0,0,1,n));
  sheet.freezePanes.freezeRows(1);
  sheet.freezePanes.freezeColumns(1);
  tables.push({name,rows});
}
const group=['group','组别',12];
addTable('验证','VerifiedGeometry',valid,[
 group,['stage','解的阶段',20],['scope','统计范围',16],['routed','检查通道数',15,num],['unrouted','未纳入',13,num],['crossings','同层交叉',14,num],['unique_pairs','唯一路对',13,num],['transitions','范围内升降次数',17,num],['length_m','范围内长度 (m)',19,len],['max_transitions','单路最多升降',18,num],['vertical_mm','垂向行程 (mm)',19,'#,##0.000'],['min_3d_radius_mm','最小半径 (mm)',19,'0.000000'],['min_3d_clearance_um','最小间距 (μm)',18,'0.000'],['max_step_um','最大单次升降 (μm)',21,num],['levels_used','实际高度数',16,num],['ports_checked','核验端口',15,num],['violations','违规数',12,num],['unresolved','未决数',12,num],['geometry_valid','导出几何合格',18],['board_pass','整板通过',14],['validation_s','验收耗时 (s)',17,sec]
]);
addTable('模块','SwitchSettings',modules,[
 group,['layer_optimization','分层优化',16],['geometric_optimization','特殊几何',16],['crossing_free_routing','零交叉算法',16],['seed','种子',12,num],['threads','线程',12,num],['wall_cap_s','总时限 (s)',15,num],['round_limit','迭代编号上限',19,num],['phase1_pass','优化一轮数上限',19,num],['phase2_pass','优化二轮数上限',19,num],['sa_steps','退火步数',16,num],['initial_mode','初始搜索模式',18,num],['labels_in_first_sweep','首轮保留标签',19,num],['all_plans_retained','终点全部保留标签',22,num],['retained','保留初始层标签数',22,num],['retention_denominator','标签比较线路数',21,num],['retention_fraction','标签保留率',17,pct],['pre_routed','预布数量',16,num],['diagonal','允许斜切',16],['optical','损耗参与搜索',18]
]);
addTable('结构','Candidates',structures,[
 group,['structure','候选类型',22],['unit','结构单元',25],['generated_candidates','生成候选数',17,num],['generated_components','生成结构数',17,num],['candidate_channels','生成涉及通道',18,num],['candidate_evaluations','候选评估',18,num],['dp_evaluations','星形 DP 次数',17,num],['distinct_evaluated_candidates','去重评估候选',21,num],['evaluated_channels','涉及通道数',18,num],['selected_channels_1024','全板选用通道数',21,num],['selected_components_1024','全板选用结构数',21,num],['adopted_components','验收范围结构数',21,num],['adopted_channels','验收范围通道数',21,num]
]);
addTable('耗时','ExecutionTimes',stages,[
 group,['input_s','输入 (s)',16,sec],['layer_s','标签准备 (s)',17,sec],['catalogue_s','候选生成 (s)',18,sec],['native_load_s','建图与加载 (s)',17,sec],['construct_s','全板搜索 (s)',17,sec],['polish_s','优化与收尾 (s)',19,sec],['runtime_s','求解终点 (s)',17,sec],['exit_s','含进程退出 (s)',20,'0.000000'],['first_full_s','首次全通 (s)',18,sec],['construction_dp','构造 DP',17,num],['optimization_dp','后续 DP',17,num],['generated','生成候选',17,num],['candidate_evaluations','评估候选',17,num],['height_reroutes','累计重新布线',19,num],['iteration','终点迭代编号',18,num],['stop_reason','停止条件',18]
]);
addTable('收敛','Convergence',history,[
 group,['stage','阶段',16],['iteration','轮次',13,num],['elapsed_s','累计时间 (s)',18,sec],['dp_calls','累计 DP 调用',17,num],['routed_zero','未涉占用冲突',20,num],['unrouted','未布通',14,num],['native_conflict_pairs','占用冲突路对',18,num],['native_conflict_cells','冲突单元对',18,num],['candidate_evaluations','候选评估',18,num],['removed_this_interval','本轮移除数',17,num],['cumulative_removed','累计移除数',17,num],['rerouted_interval','本轮重布数',17,num],['cumulative_rerouted','累计重布数',17,num],['first_full_s','首次全通 (s)',18,sec],['best_transitions','整板最少升降',19,num],['best_length_m','对应长度 (m)',20,len]
]);
wb.recalculate();
await fs.mkdir(out,{recursive:true});
await (await SpreadsheetFile.exportXlsx(wb)).save(target);
const saved=await SpreadsheetFile.importXlsx(await FileBlob.load(target));
const actual=saved.worksheets.getItemAt(0);
assert.equal(actual.name,'Fig5b');
function sameValues(r,s) {
  assert.equal(r.length,s.length);
  for(let i=0;i<r.length;i++)for(let j=0;j<r[i].length;j++) {
    const v=r[i][j],w=s[i][j];
    if(typeof w==='number')assert.ok(typeof v==='number'&&Math.abs(v-w)<1e-7);
    else assert.equal(v??null,w??null);
  }
}
sameValues(actual.getRange('B6:J9').values,summary);
sameValues(actual.getRange('B22:J25').values,raw);
for (const {name,rows} of tables) {
  const s=saved.worksheets.getItem(name);
  sameValues(s.getRangeByIndexes(1,0,rows.length,rows[0].length).values,rows);
}
for(let i=0;i<4;i++){
 const r=actual.getRange('C'+(14+i)+':D'+(14+i));
 assert(r.formulas[0].every(v=>v?.includes('F'+(i+6))));
 sameValues(r.values,[[data[i].unrouted,data[i].routed_channels/1024]]);
}
console.log((await saved.inspect({kind:'table',range:'Fig5b!B5:J9',include:'values,formulas',tableMaxRows:5,tableMaxCols:9})).ndjson);
console.log((await saved.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:20}})).ndjson);
const preview=await saved.render({sheetName:'Fig5b',range:'A1:J33',scale:1,format:'png'});
await fs.writeFile(path.join(here,'summary_check.png'),new Uint8Array(await preview.arrayBuffer()));
actual.getRange('F6').values=[[0]];saved.recalculate();
sameValues(actual.getRange('C14:D14').values,[[1024,0]]);
actual.getRange('F6').clear({applyTo:'contents'});saved.recalculate();
sameValues(actual.getRange('C14:D14').values,[['n.a.','n.a.']]);
console.log('Reopened and checked sheet data, formulas, zero and missing-input behavior.',target);



