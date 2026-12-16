"""Stage only reusable evidence, styles and plotting components. Never write into the source research tree."""
from roots import *
import shutil
def copy(src,names,dst=None):
    loc=P/(dst or src)
    loc.mkdir(parents=True,exist_ok=True)
    for name in names.split():
        for f in (U/src).glob(name):
            path=loc/f.name
            if path.exists(): continue
            assert path.is_relative_to(P) and f.is_file(),path
            shutil.copyfile(f,path)
copy('_work/template','artifact.md universal-template.docx style.json numbering.xml examples.json')
copy('_work/scripts','compose.py preview_pairs.py finish_pdf.py export_word.py')
copy('03_References','references.bib verified_references.json 检索记录.csv 文献核验记录.csv Crossref检索候选.csv')
copy('02_Figures','requirements.txt')
copy('02_Figures/code','style.py curves.py vector_pdf.py check_figures.py supp1_bounds.py fig4_components.py supp3_numerics.py supp4_order.py')
copy('02_Figures/data','F1_ports.csv F1_stack.json F3_ablation.csv F3_shortS* F5_Base.json.gz F5_V.json.gz F5_Z8204.json.gz F5_Z1778.json.gz F5_O2.json.gz F4_angle.csv F4_transition.csv F4_fullwave_file.csv F4_pairs.csv F4_mode.csv F3_F5_*_r610.csv F3_F5_Z1778_r9.csv F3_F5_Z1778_r341.csv F3_F5_*_r741.json')
copy('04_Supplementary/Geometry','curve_metrics.py certificate_audit.py check_bounds.py bound_audit.json endpoint_map.csv direct_pairs_V2.csv Z8204_extrema.csv reduced_certificate.json library_inputs.csv ablation_pairs.csv turn_controls.csv intermediate_counts.csv geometry_verification.log')
copy('04_Supplementary/Data','O2_scenario_rank.csv order_witnesses.csv order_screen.csv v3_shared_stress.csv reversal_summary.csv reversal_by_route.csv.gz reversal_counts.csv reversal_inputs.json.gz paired_reversal.py')
copy('04_Supplementary/Optics/data','grid_components.csv whole_route_checks.csv components_checks.json native_checks.json grid_counts.csv matched_turns.csv height_counts.csv vertical_R15.csv crossing_nodes.csv crossing_fullwave_file.csv native_grid_settings.csv xt_scope.csv profiles_22.csv unconverged_uses.csv v2_pair.csv la_missing_planar_keys.csv')
copy('04_Supplementary/Optics','source_map.csv')
copy('04_Supplementary/Write_order','O0_projected_crossings.csv O0_segments.csv verify_order.py')
copy('04_Supplementary/Matched_v2','matched_inputs.json.gz matched_sources.csv pairs.csv sensitivity.csv tie_check.csv trial_scope.csv replay.py')
copy('05_Research_Audit','逐板端口与几何身份.csv 端口版本比对.csv')
for n in ['FIGS','data','code','PDF','PNG','SVG']:
    if n!='FIGS':(Y/n).mkdir(exist_ok=True)
for n in ['Dossier','checks']:(Q/n).mkdir(exist_ok=True)
print('Staged',sum(f.is_file() for f in P.rglob('*')),'files inclusive of checks')

