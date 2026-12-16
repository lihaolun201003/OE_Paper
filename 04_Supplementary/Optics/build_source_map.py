"""Produce the audit table for the two internal supplements from the recorded files."""
from optical_sources import *

def main():
    entries=[]
    def add(key,topic,source,locator,script,output,qualification):
        name=rel(source)
        check((HERE/script).is_file() and (OUTPUT/output).is_file(),key+' file locator')
        entries.append(dict(evidence_id=key,claim_or_method=topic,original_file=name,locator=locator,
                    original_sha256=record(source),audit_script=script,derived_record='data/'+output,
                    interpretation=qualification,author_verification='Pending'))
    # Section A is the budget audit. Section N covers the field and grid checks.
    h='verify_legacy.py'
    add('A01','Historical v1 means',V1/'board_results/scheme_comparison.csv','geometry / events / loss statistics',h,'v1_v2_frozen.csv','Historical receiver and model')
    add('A02','Historical v2 board replay',V2/'11_board_evaluation/route_budgets.csv.gz','scheme / route_id / scope=fund',h,'v1_v2_frozen.csv','Five frozen geometries')
    add('A03','Historical model snapshot',OLD/'01_optical_model/source_snapshot.zip','compare named model files against local v1 and v2',h,'legacy_checks.json','Historical commit a1577233')
    add('A04','Interface between the early search and optical costs',OLD/'study.py','intrinsic / historical imports',h,'legacy_sources.csv','The later v3 path selector is separate')
    add('A05','Historical v2 angle functions',V2/'09_curve_fitting/engineering_model.json','segments / fundamental / primary_in_solver',h,'legacy_checks.json','Candidate hybrid with a jump at 40 degrees')
    add('A06','Legacy planar envelope',V1/'optical_database/planar_bending_loss.csv','radius_mm / max_abs_computed_db_per_cm',h,'v2_pair.csv','Not the v3 planar response')
    add('A07','Historical biarc table',V1/'optical_database/s_bend_loss_final.csv','height_um / bend_fund / straight_fund',h,'v2_pair.csv','15 mm radius')
    for i,(b,folder) in enumerate([('VR',OLD/'00_baseline_audit/variable_radius'),('LA',OLD/'08_best_solutions')]):
        add(f'A{8+2*i:02d}',b+' historical geometry',folder/'routes_l3d.json','routes / parts / primitives',h,'v2_pair.csv','Recomputed path length and transition charges')
        add(f'A{9+2*i:02d}',b+' directed event costs',folder/'crossing_events.csv','event_id / route_a / route_b / angle_deg',h,'v2_angle_bands.csv','Two charges per physical event')
    add('A12','Attenuation and splice sensitivity',OLD/'06_sensitivity_analysis/propagation_bridge.csv','nominal and bridged response',h,'v2_bridge.csv','Matched model changes')
    add('A13','Additional angle-only sensitivity',CROSS/'file_mode/node_validation.csv','scope=fund / angle_deg / through_db / width_db',h,'angle_only_diagnostic.csv','Reanalysis of angle lists only')
    c='verify_domain.py'
    add('A14','Historical route normalization',V3/'scripts/legacy.py','archive / planar_groups',c,'vr_la_registry_by_route.csv','VR positive control matches all recipe hashes')
    add('A15','LA coverage of exact component keys',DB/'library.csv','kind=planar_block / sequence_mm',c,'la_missing_planar_keys.csv','No imputation or extrapolation')
    add('A16','LA frozen crossing support',DB/'frozen_crossings.csv','board / route_id / route_hash / events',c,'vr_la_registry_coverage.csv','LA board environment absent')
    b='verify_budgets.py'
    add('A17','Optical assumptions and release identity',DB/'release.json','parameters / sha256 / release_id / sources',b,'budgets_checks.json','Finite catalogue revision 3.0')
    add('A18','Complete path terms',V3/'01_geometry_extraction/route_recipes.csv.gz','board / route_id / index / planar_ids / vertical_ids / special',b,'v3_route_totals.csv','12 frozen boards and 9427 variants')
    add('A19','Directed crossing costs',CROSS/'event_charges.csv.gz','board / event / source / neighbor / charge_angle_deg',b,'budgets_checks.json','Straight proxy with interpolated angles')
    add('A20','Frozen board metrics',V3/'board_comparison.csv','board / scope / component means and quantiles',b,'v3_boards.csv','Repeated geometry labels are retained')
    add('A21','Archive sequencing',V3/'09_board_evaluation/optical_gate.json','release / utc / sha256',b,'budgets_checks.json','Optical check before construction of cost table')
    add('A22','Cost matrix basis',MILP/'basis.json','gate_utc / after_gate_utc / recipe and cost digests',b,'budgets_checks.json','Historical timing recorded in metadata')
    add('A23','Cost computation in original code',V3/'scripts/board.py','charges / budget / shared_cost_difference',b,'v3_contrasts.csv','Independent audit uses direct summation')
    add('A24','Mapping from variant to objective',V3/'scripts/opt_problem.py','candidate_costs / mean_cost_ndb / guarded_blocks',b,'budgets_checks.json','Recomputed from released nominal prices')
    add('A25','Selection mapping',MILP/'selection_map.csv.gz','board / route_id / index / route_hash',b,'v3_boards.csv','73 selections before R4')
    add('A26','Selected board metrics',MILP/'all_statistics.csv','board / scope / mean_db / mean_through_power / quantiles',b,'v3_boards.csv','Arithmetic dB mean and linear power kept separate')
    add('A27','Historical mean contrasts',V3/'09_board_evaluation/mean_contrasts.csv','board minus reference / shared_lo_db / shared_hi_db',b,'v3_contrasts.csv','Additional contrasts recomputed from the same recipes')
    add('A28','Net price exposures',MILP/'shared_pressure.csv','left minus right / different_hashes / n_better / n_worse',b,'v3_contrasts.csv','One price per common catalogue entry')
    t='verify_certificates.py'
    add('A29','Finite domains and conflicts',ZERO/'proof.json','domains / rounds[0].witnesses / selected_indices',t,'certificates_checks.json','The geometry audit verifies witness validity')
    add('A30','Integer objective',MILP/'candidate_costs.csv','route_id / variant / mean_cost_ndb / lifts',t,'route610.csv','One nanodecibel per integer unit')
    add('A31','Clique inequalities',MILP/'cliques.json.gz','each set of incompatible candidate columns',t,'integer_certificates.csv','All 62871 conflict pairs represented')
    for i,tag in enumerate(('O1','O2','O3','E2')):
        add(f'A{32+i}',tag+' lower certificate',MILP/tag/'bound.json.gz','price_scale / cg / tree',t,'integer_certificates.csv','Exact integer proof conditional on the frozen finite model')
    z='verify_sensitivity.py'
    add('A36','Channel 610 mechanism',MILP/'O2/routes_ramp.json','routes[609] / parts / transitions',z,'peak_route_610.csv','Verified against original O0 and O1 route geometry')
    add('A37','Lift redistribution',MILP/'per_route_loss.csv','scope=fund / board=O0 or O2 / lifts',z,'lift_changes.csv','Same 1778 total with a changed allocation')
    add('A38','Alternative costs',MILP/'ceilings/profile_costs.csv.gz','index / 22 profile cost columns',b,'profiles_22.csv','A deterministic set of optical scenarios')
    add('A39','R3 and R4 selected upper values',MILP/'robust32/scenarios.csv','scenario / mean gains / peak gains',z,'robust_profiles_32.csv','R4 lower proofs checked by digest only in this supplement')
    add('A40','R4 interval',MILP/'robust32/shared.csv','left=R4 / right=O0 / scope=fund',b,'v3_contrasts.csv','Separate from the 32 scenario set')
    n='verify_native.py'
    raw=doc(V1/'figures/data/original_sources.json')['fundamental_mode_field.csv'][0]
    add('N01','Straight-guide axial Poynting field',PROJECT/'仿真'/raw['original'].removeprefix('experiments/'),'out_sz.m00 / original x-major 193 by 193 samples',n,'native_checks.json','Native vector mode')
    add('N02','Plotted mode sample values',V1/'figures/data/fundamental_mode_field.csv','x_um / y_um / sz_native',n,'native_checks.json','97 by 97 crop before peak normalization')
    add('N03','Straight-guide eigenstates',V1/'optical_database/mode_properties.csv','g0.25_p24 / full_vector / guided_vs_cladding',n,'native_checks.json','Six vector states are distinct from scalar receiver count')
    add('N04','Reference-matched moving-frame monitors',LOCAL/'beam_pairs.csv','path / ref_path / ref_row / monitor_sha256',n,'native_endpoints.csv','Individual monitor hashes in native_sources.csv')
    add('N05','Cartesian transition monitors',LOCAL/'vertical_laboratory.csv','height_um / folder / ref_folder / dx_um / dz_um',n,'native_endpoints.csv','Companion straight guide matched to length')
    add('N06','Straight-crossing monitors',CROSS/'file_mode/bpm_native.csv','angle_deg / tier / local_dir / ref_row',n,'native_endpoints.csv','Same station on straight reference')
    g='verify_components.py'
    add('N07','Excitation diagnostic',GRID/'excitation_tests.csv','standard / odd / gauss / cmd / cmd_odd',g,'components_checks.json','Global file input versus local launch block')
    add('N08','Moving-frame physical assumptions',V3/'02_native_rsoft_models/README.md','frame equation / monitor conventions',g,'grid_components.csv','Scalar approximation with transported core')
    add('N09','Grid procedure and thresholds',GRID/'README.md','level definitions and grade rules',g,'grid_counts.csv','Grid pass is conditional on the tested cases')
    add('N10','Component grades',V3/'numerical_convergence.csv','id / scope / adopted_tier / status',g,'grid_components.csv','199 structures and two scopes')
    add('N11','Stepwise and cross-solver checks',V3/'numerical_convergence.csv','MF_abs_db / FU_abs_db / fft_cross_difference_db',g,'grid_differences.csv','Different types of numerical tests')
    add('N12','Ordinary biarc reconciliation',GRID/'vertical_reconciliation.csv','id / scope / lab_db / frame_db / status',g,'vertical_R15.csv','Boundary-sensitive V450')
    add('N13','Planar sample coverage',GRID/'planar_checks.csv','family / scalar_F_db / scalar_M_db / status',g,'planar_by_family.csv','Independent scalar F or guarded M')
    add('N14','Anchor bends',GRID/'planar_checks.csv','anchor=True / BPM_U_isolated_db',g,'planar_R15_anchors.csv','Five sampled planar anchors')
    add('N15','Historical crossing mesh study',V2/'04_mesh_convergence/p0_native_observables.csv','P2 / 10 um / relative_candidate or invalid_incident',h,'v2_fullwave_mesh.csv','Relative result at accepted spacings only')
    add('N16','Released angle grid and holdouts',CROSS/'file_mode/node_validation.csv','scope / bucket / M_db / F_db / U_db',g,'crossing_grid.csv','Alternating-node interpolation')
    add('N17','Curved versus tangent example',CROSS/'curvature_panel/native/response.csv','jG4_29a / dx=0.25',g,'components_checks.json','Selected geometry only')
    add('N18','Crossing interactions',CROSS/'actual_positions/clusters/summary.csv','source / finest / adopted_db',g,'components_checks.json','Selected neighboring events')
    add('N19','Matched inclined turns',V3/'14_tables/local_pairs.csv','grid=observed / route_id / compared_tier',g,'matched_turns.csv','Eleven paired local structures')
    a='verify_controls.py'
    add('N20','ADI solver alias control',GRID/'solver_selection/solver_gate.json','actual_symbol / label_remapping',a,'native_grid_settings.csv','Verified deck settings')
    add('N21','Compact FullWAVE time traces',CROSS/'fullwave_file/compact_runs.csv','raw / tmn_sha256 / n_rows',a,'fullwave_time_checks.csv','20 transient files')
    add('N22','File-launch FDTD controls',CROSS/'fullwave_file/fullwave_through.csv','P2 / TM-like launch / fund_pair',g,'crossing_fullwave_file.csv','Matched straight reference')
    add('N23','Primary full-route simulations',V3/'06_physical_mechanism/whole/native_whole.csv','raw / straight / monitor / native_with_propagation_db',a,'whole_and_late_native.csv','Eleven primary grid cases')
    add('N24','Later complete-route simulations',LOCAL/'supplement/whole_routes.csv','board / route_id / tier / scope / BP_minus_sum_db',b,'whole_route_checks.csv','Four later grid cases')
    add('N25','Post-freeze observations',LOCAL/'supplement/late_grids.csv','id / late_grid / difference_frame_db',a,'postfreeze_grids.csv','Diagnostics excluded from nominal costs')
    add('N26','Unconverged occurrences',DB/'library.csv','id / fund_status / guided_status',b,'unconverged_uses.csv','Repeated components count individually')
    add('N27','Process response support',V3/'12_robustness/board/process_coverage.csv','board / scenario / complete_routes',b,'process_scope.csv','Incomplete board means remain blank')
    add('N28','Offset stress inputs',V3/'12_robustness/README.md','local profile and one-factor perturbation magnitudes',z,'offset_witnesses.csv','Constructed perturbation only')
    for tid,tag in [('N29','O0'),('N30','O2')]:
        add(tid,'Disjoint '+tag+' contact witnesses',V3/f'12_robustness/registration/local/{tag}_disjoint.csv','support_mm=2 / lower / upper / line indices',z,'offset_witnesses.csv','Positions verified against materialized layout')
    add('N31','Direct native pair coverage',V3/'crosstalk_coverage.csv','directed_pairs / direct_native_resolved',b,'xt_scope.csv','Unresolved absolute port crosstalk')
    check(len(entries)==len({r['evidence_id'] for r in entries}),'duplicate source key')
    with (HERE/'source_map.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=entries[0],lineterminator='\n')
        w.writeheader()
        w.writerows(entries)
    print(f'Wrote {len(entries)} optical evidence records')

if __name__=='__main__':main()
