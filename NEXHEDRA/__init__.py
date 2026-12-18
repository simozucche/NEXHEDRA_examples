# -*- coding: utf-8 -*-
# ======== #
# __INIT__ #
# ======== #

#USER DATA
from NEXHEDRA.user_data import (print_logo, show_stk_mol, get_vertex_type_from_i_count, ask_yes_no, load_building_block_safe, preview_matched_topologies_interactive, user_inputs)

#ADD NEW MESHES
from NEXHEDRA.add_new_meshes import (read_xyz_element_coords, degree_map, render_labeled_vertices, apply_manual_overrides,
remove_vertices, infer_faces_from_edges, equalize_edge_lengths, add_topology_entry, reset_new_topologies)

#COMPOSITE POLYHEDRA
from NEXHEDRA.composite_polyhedra import (raw_edges_from_faces, face_normal_and_center, polygon_edge_length, select_orthogonal_subset, kabsch_rotation, best_correspondence_rotation, best_cyclic_face_match, build_macro_micro_geometry, build_core_shell_geometry, print_composite_qc, round_val, format_literal, build_constants_table, coord_to_str, reorder_vertices_by_topicity, verify_composite_json, save_composite_polyhedron_canonical_json, plot_composite_polyhedron, mesh_parser_from_path, report_mesh_metadata, build_periodic_array_geometry)

#POLYHEDRAL MESH and FRAMEWORK TOPOLOGY definitions
from NEXHEDRA.Topologies import Meshes

#HTML VISUALIZER
from NEXHEDRA.html_visualizer import (show_legend, plot_polyhedron, resolve_polyhedron_json_folder, preview_topology, plot_polyhedron_with_labels, preview_topology_with_labels)

#DUMMY PLACER
from NEXHEDRA.dummy_placer import (read_mol_counts, add_dummy_placer_atoms, has_shared_bonder_atom, SharedAtomAstatineFactory, strip_dummy_atoms_from_mol2, needs_dummy_placer_atoms, deterministic_perp)

#STK MESH GENERATOR
from NEXHEDRA.stk_topogen import (mesh_parser, calculate_centroids, calculate_vertex_connections, categorize_vertices, generate_stk_template, get_inter_face_edges, get_cross_face_edges, get_excluded_face_edges, get_i_vectors, project_onto_plane, compute_best_vertex_alignments, build_cage_factory)

#ESSENTIALS
from NEXHEDRA.essentials import (count_atoms_in_mol2, extract_atom_types_from_mol2, parse_mol2_connectivity_with_sorted_atoms, format_mol2_atom_line, rename_residues_by_input_sequences, rename_residues, get_all_residues_with_atoms, parse_mol2_connectivity_with_sorted_atoms, extract_residue_connections, compute_residue_distances, compute_min_interatomic_clash, tag_mol2_residues_from_categories, category_residue_prefixes)

#OPTIMIZER
from NEXHEDRA.optimizer import (filter_inputs, generate_mol2, update_scaling_factor_in_file, regenerate_mol2, topology_optimizer, optimized_mol2_file, apply_spherical_push, estimate_fragment_vdw_diameter, propagate_push_to_raw_mol2, validate_mol2_coordinates, propagate_push_to_raw_mol)

#UFF_obabel
from NEXHEDRA.UFF_obabel import (optimize_mol_with_uff, energy_mol_with_uff)

#MAIN
from NEXHEDRA.main import (redirect_to_log, custom_meshes, make_picklable, restore_stk_objects, run_single_topology, assign_conformer_output_dirs, poly_forge, print_summary_table)

__version__ = '0.1.0'

__all__ = ['print_logo', #USER DATA
           'show_stk_mol',
           'get_vertex_type_from_i_count',
           'ask_yes_no',
           'load_building_block_safe',
           'preview_matched_topologies_interactive',
           'user_inputs',
           'read_xyz_element_coords',  #ADD NEW MESHES
           'degree_map',
           'render_labeled_vertices',
           'apply_manual_overrides',
           'remove_vertices',
           'infer_faces_from_edges',
           'equalize_edge_lengths',
           'add_topology_entry',
           'reset_new_topologies',
           'raw_edges_from_faces', #COMPOSITE POLYHEDRA
           'face_normal_and_center', 
           'polygon_edge_length', 
           'select_orthogonal_subset', 
           'kabsch_rotation', 
           'best_correspondence_rotation', 
           'best_cyclic_face_match', 
           'build_macro_micro_geometry', 
           'build_core_shell_geometry', 
           'print_composite_qc', 
           'round_val', 
           'format_literal', 
           'build_constants_table', 
           'coord_to_str', 
           'save_composite_polyhedron_canonical_json',  
           'reorder_vertices_by_topicity', 
           'verify_composite_json',
           'plot_composite_polyhedron',
           'mesh_parser_from_path',
           'report_mesh_metadata',
           'build_periodic_array_geometry',
           'Meshes', #POLYHEDRAL MESH and FRAMEWORK TOPOLOGY definitions
           'show_legend', #HTML VISUALIZER
           'plot_polyhedron',
           'resolve_polyhedron_json_folder',
           'preview_topology',
           'plot_polyhedron_with_labels',
           'preview_topology_with_labels',
           'read_mol_counts', #DUMMY PLACER
           'add_dummy_placer_atoms', 
           'needs_dummy_placer_atoms',
           'has_shared_bonder_atom', 
           'SharedAtomAstatineFactory', 
           'strip_dummy_atoms_from_mol2',
           'deterministic_perp',
           'mesh_parser', #STK MESH GENERATOR
           'get_i_vectors',
           'project_onto_plane',
           'compute_best_vertex_alignments',
           'calculate_centroids',
           'calculate_vertex_connections',
           'get_inter_face_edges',
           'get_cross_face_edges',
           'get_excluded_face_edges',
           'categorize_vertices',
           'compute_min_interatomic_clash',
           'generate_stk_template',  
           'build_cage_factory', 
           'count_atoms_in_mol2', #ESSENTIALS
           'extract_atom_types_from_mol2',
           'parse_mol2_connectivity_with_sorted_atoms',
           'format_mol2_atom_line',          
           'rename_residues_by_input_sequences',
           'rename_residues',
           'get_all_residues_with_atoms',
           'parse_mol2_connectivity_with_sorted_atoms',
           'extract_residue_connections',
           'compute_residue_distances',   
           'tag_mol2_residues_from_categories', 
           'category_residue_prefixes', 
           'generate_mol2', #OPTIMIZER
           'update_scaling_factor_in_file',
           'regenerate_mol2',
           'topology_optimizer',
           'optimized_mol2_file',    
           'filter_inputs', 
           'apply_spherical_push', 
           'estimate_fragment_vdw_diameter', 
           'propagate_push_to_raw_mol2',
           'validate_mol2_coordinates',
           'propagate_push_to_raw_mol', 
           'optimize_mol_with_uff', #UFF_obabel
           'energy_mol_with_uff',             
           'poly_forge', #MAIN
           'redirect_to_log',
           'custom_meshes',
           'make_picklable',
           'restore_stk_objects',
           'run_single_topology',
           'assign_conformer_output_dirs',
           'print_summary_table']                   
