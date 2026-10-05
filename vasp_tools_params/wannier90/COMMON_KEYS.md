# Wannier90 常用键清单

排序依据：**官方示例里的实际使用次数**（wannier90 官方仓库里全部 .win 文件（examples + test-suite））。

- 在官方示例里出现过的键：**168** 个（本目录共收录 248 个）
- 其余 80 个没在官方示例里出现，多为专用/后处理键。

| 排名 | 键 | 使用次数 | 默认值 | 所属层级 | 说明 |
| --- | --- | --- | --- | --- | --- |
| 1 | [`mp_grid`](seedname_win/system/mp_grid.md) | 167 | No default | System | Dimensions of the regular (Monkhorst-Pack) k-point mesh. For example, for a $2\times2\tim… |
| 2 | [`num_wann`](seedname_win/system/num_wann.md) | 162 | No default | System | Number of WF to be found. |
| 3 | [`num_iter`](seedname_win/wannierise/num_iter.md) | 137 | 100 | Wannierise | Total number of iterations in the minimisation procedure. Set `num_iter=0` if you wish to… |
| 4 | [`num_bands`](seedname_win/system/num_bands.md) | 131 | num_bands | System | Total number of bands passed to the code in the `seedname.mmn` file. |
| 5 | [`dis_win_max`](seedname_win/disentanglement/dis_win_max.md) | 108 | — | Disentanglement | The upper bound of the outer energy window for the disentanglement procedure. Units are e… |
| 6 | [`dis_froz_max`](seedname_win/disentanglement/dis_froz_max.md) | 102 | No default | Disentanglement | The upper bound of the inner (frozen) energy window for the disentanglement procedure. If… |
| 7 | [`dis_num_iter`](seedname_win/disentanglement/dis_num_iter.md) | 100 | 200 | Disentanglement | In the disentanglement procedure, the number of iterations used to extract the most conne… |
| 8 | [`use_ws_distance`](seedname_win/post_processing/use_ws_distance.md) | 79 | true | Post-Processing | Improves the interpolation of the k-space Hamiltonian, by applying a translation to each … |
| 9 | [`search_shells`](seedname_win/system/search_shells.md) | 72 | 36 | System | Specifies the number of shells of neighbours over which to search in attempting to determ… |
| 10 | [`dis_mix_ratio`](seedname_win/disentanglement/dis_mix_ratio.md) | 64 | 0 | Disentanglement | In the disentanglement procedure, the mixing parameter to use for convergence (see pages … |
| 11 | [`spinors`](seedname_win/system/spinors.md) | 55 | false | System | If `spinors=true`, then `wannier90` assumes that the WF correspond to singularly occupied… |
| 12 | [`bands_plot`](seedname_win/post_processing/bands_plot.md) | 54 | false | Post-Processing | If `bands_plot = true`, then the code will calculate the band structure, through Wannier … |
| 13 | [`dis_win_min`](seedname_win/disentanglement/dis_win_min.md) | 53 | — | Disentanglement | The lower bound of the outer energy window for the disentanglement procedure. Units are e… |
| 14 | [`num_print_cycles`](seedname_win/wannierise/num_print_cycles.md) | 49 | — | Wannierise | Write data to the master output file `seedname.wout` every `num_print_cycles` iterations. |
| 15 | [`conv_window`](seedname_win/wannierise/conv_window.md) | 45 | -1 | Wannierise | If `conv_window`$\:>1$, then the minimisation is said to be converged if the change in $\… |
| 16 | [`fermi_energy`](seedname_win/post_processing/fermi_energy.md) | 45 | 0 | Post-Processing | The Fermi energy in eV. If `fermi_energy` is specified, `fermi_energy_min`, `fermi_energy… |
| 17 | [`conv_tol`](seedname_win/wannierise/conv_tol.md) | 42 | 1 | Wannierise | If `conv_window`$\:>1$, then this is the convergence tolerance on $\Omega$, otherwise not… |
| 18 | [`berry_task`](postw90/berry/berry_task.md) | 41 | No default | berry | The quantity to compute when `berry=true` |
| 19 | [`dis_froz_min`](seedname_win/disentanglement/dis_froz_min.md) | 41 | — | Disentanglement | The lower bound of the inner energy window for the disentanglement procedure. Units are e… |
| 20 | [`berry_kmesh`](postw90/berry/berry_kmesh.md) | 38 | — | berry | Overrides the `kmesh` global variable (see Sec. Global variables). |
| 21 | [`berry`](postw90/berry/berry.md) | 33 | false | berry | Determines whether to enter the berry routines. |
| 22 | [`dis_conv_tol`](seedname_win/disentanglement/dis_conv_tol.md) | 33 | 1 | Disentanglement | In the disentanglement procedure, the minimisation of $\Omega_{\mathrm{I}}$ is said to be… |
| 23 | [`exclude_bands`](seedname_win/job_control/exclude_bands.md) | 33 | — | Job Control | A k-point independent list of states to exclude from the calculation of the overlap matri… |
| 24 | [`guiding_centres`](seedname_win/wannierise/guiding_centres.md) | 31 | false | Wannierise | Use guiding centres during the minimisation, in order to avoid local minima. |
| 25 | [`bands_num_points`](seedname_win/post_processing/bands_num_points.md) | 30 | — | Post-Processing | If `bands_plot = true`, then the number of points along the first section of the bandstru… |
| 26 | [`iprint`](seedname_win/job_control/iprint.md) | 23 | 1 | Job Control | This indicates the level of verbosity of the output from 0 ("low"), the bare minimum, to … |
| 27 | [`uHu_formatted`](postw90/global_variables/uHu_formatted.md) | 22 | — | Global variables | If `uHu_formatted`=`true`, then the uHu matrix elements will be read from disk as formatt… |
| 28 | [`kpath_num_points`](postw90/kpath/kpath_num_points.md) | 19 | 100 | kpath | If `kpath`=`true`, then the number of points along the first section of the bandstructure… |
| 29 | [`kpath_task`](postw90/kpath/kpath_task.md) | 19 | bands | kpath | The quantities to plot when `kpath=true` |
| 30 | [`kubo_freq_max`](postw90/berry/kubo_freq_max.md) | 16 | dis_froz_max | berry | Upper limit of the frequency range for computing the optical conductivity, JDOS and ac SH… |
| 31 | [`kubo_freq_step`](postw90/berry/kubo_freq_step.md) | 16 | 0 | berry | Difference between consecutive values of the optical frequency between `kubo_freq_min` an… |
| 32 | [`wannier_plot`](seedname_win/post_processing/wannier_plot.md) | 16 | — | Post-Processing | If `wannier_plot = true`, then the code will write out the Wannier functions in a format … |
| 33 | [`fermi_energy_max`](seedname_win/post_processing/fermi_energy_max.md) | 15 | fermi_energy_min + 1 | Post-Processing | The maximum value in the range of Fermi energies. Units are eV. |
| 34 | [`fermi_energy_min`](seedname_win/post_processing/fermi_energy_min.md) | 15 | No default | Post-Processing | Instead of specifyfing a single Fermi energy, it is possible to scan the Fermi level over… |
| 35 | [`fermi_energy_step`](seedname_win/post_processing/fermi_energy_step.md) | 15 | 0 | Post-Processing | Difference between consecutive values of the Fermi energy when scanning from `fermi_energ… |
| 36 | [`kubo_adpt_smr`](postw90/berry/kubo_adpt_smr.md) | 15 | — | berry | Overrides the `adpt_smr` global variable (see Sec. Global variables). |
| 37 | [`shc_alpha`](postw90/berry/shc_alpha.md) | 15 | 1 | berry | The $\alpha$ index of spin Hall conductivity $\sigma_{\alpha\beta}^{\text{spin}\gamma}$, … |
| 38 | [`shc_beta`](postw90/berry/shc_beta.md) | 15 | 2 | berry | The $\beta$ index of spin Hall conductivity $\sigma_{\alpha\beta}^{\text{spin}\gamma}$, i… |
| 39 | [`shc_freq_scan`](postw90/berry/shc_freq_scan.md) | 15 | false | berry | Determines whether to calculate the frequency scan (i.e. the ac SHC) or the Fermi energy … |
| 40 | [`shc_gamma`](postw90/berry/shc_gamma.md) | 15 | 3 | berry | The $\gamma$ index of spin Hall conductivity $\sigma_{\alpha\beta}^{\text{spin}\gamma}$, … |
| 41 | [`shc_method`](postw90/berry/shc_method.md) | 15 | — | berry | If it is `qiao/ryoo`, the ac or dc SHC is calculated using Junfeng Qiao's/Jihoon Ryoo's m… |
| 42 | [`wannier_plot_supercell`](seedname_win/post_processing/wannier_plot_supercell.md) | 15 | 2 | Post-Processing | The code generates the WFs on a grid corresponding to a 'super-unit-cell'. If `wannier_pl… |
| 43 | [`length_unit`](seedname_win/job_control/length_unit.md) | 14 | — | Job Control | The length unit to be used for writing quantities in the output file `seedname.wout`. |
| 44 | [`spn_formatted`](postw90/global_variables/spn_formatted.md) | 14 | false | Global variables | If `spn_formatted`=`true`, then the spin matrix elements will be read from disk as format… |
| 45 | [`write_hr`](seedname_win/post_processing/write_hr.md) | 14 | false | Post-Processing | If `write_hr = true`, then the Hamiltonian matrix in the WF basis will be written to a fi… |
| 46 | [`kslice_2dkmesh`](postw90/kslice/kslice_2dkmesh.md) | 13 | — | kslice | Dimensions of the $k$-point grid covering the slice. If two integers $m$ $n$ are given, t… |
| 47 | [`kslice_b1`](postw90/kslice/kslice_b1.md) | 13 | $(1 | kslice | Reduced coordinates of the first reciprocal-space vector defining the slice. |
| 48 | [`kslice_b2`](postw90/kslice/kslice_b2.md) | 13 | $(0 | kslice | Reduced coordinates of the second reciprocal-space vector defining the slice. |
| 49 | [`kslice_corner`](postw90/kslice/kslice_corner.md) | 13 | $(0 | kslice | Reduced coordinates of the lower-left corner of the slice in k-space. |
| 50 | [`kslice_task`](postw90/kslice/kslice_task.md) | 13 | fermi_lines | kslice | The quantity to plot when `kslice=true` |
| 51 | [`kubo_freq_min`](postw90/berry/kubo_freq_min.md) | 13 | — | berry | Lower limit of the frequency range for computing the optical conductivity, JDOS and ac SH… |
| 52 | [`gamma_only`](seedname_win/system/gamma_only.md) | 12 | false | System | If `gamma_only=true`, then `wannier90` uses a branch of algorithms for disentanglement an… |
| 53 | [`kmesh`](postw90/global_variables/kmesh.md) | 12 | — | Global variables | Dimensions of the interpolation grid used in `postw90.x`. |
| 54 | [`bands_plot_format`](seedname_win/post_processing/bands_plot_format.md) | 11 | — | Post-Processing | Format in which to plot the interpolated band structure. The valid options for this param… |
| 55 | [`num_dump_cycles`](seedname_win/wannierise/num_dump_cycles.md) | 11 | — | Wannierise | Write sufficient information to do a restart every `num_dump_cycles` iterations. |
| 56 | [`dis_conv_window`](seedname_win/disentanglement/dis_conv_window.md) | 10 | — | Disentanglement | In the disentanglement procedure, the minimisation is said to be converged if the fractio… |
| 57 | [`site_symmetry`](seedname_win/wannierise/site_symmetry.md) | 10 | false | Wannierise | Construct symmetry-adapted Wannier functions. For the detail of the theoretical backgroun… |
| 58 | [`symmetrize_eps`](seedname_win/wannierise/symmetrize_eps.md) | 10 | 1 | Wannierise | Convergence threshold to check whether the symmetry condition (Eq. (19) in Ref. 4) on the… |
| 59 | [`auto_projections`](seedname_win/job_control/auto_projections.md) | 9 | — | Job Control | If `.true.` and no projections block is defined, then `wannier90` writes an additional bl… |
| 60 | [`higher_order_n`](seedname_win/system/higher_order_n.md) | 9 | — | System | Specifies the order of finite-difference (FD) formula. The default is 1. Assuming the fir… |
| 61 | [`berry_curv_unit`](postw90/global_variables/berry_curv_unit.md) | 8 | ang2 | Global variables | Unit in which the Berry curvature is specified at input (in `berry_curv_adpt_kmesh_thresh… |
| 62 | [`gyrotropic`](postw90/gyrotropic/gyrotropic.md) | 8 | false | Gyrotropic | Determines whether to enter the gyrotropic routines. |
| 63 | [`gyrotropic_box_b1`](postw90/gyrotropic/gyrotropic_box_b1.md) | 8 | value is 1 | Gyrotropic | three real numbers. In reduced coordinates. Default value is 1.0 0.0 0.0 |
| 64 | [`gyrotropic_box_b2`](postw90/gyrotropic/gyrotropic_box_b2.md) | 8 | value is 0 | Gyrotropic | three real numbers. In reduced coordinates. Default value is 0.0 1.0 0.0 |
| 65 | [`gyrotropic_box_b3`](postw90/gyrotropic/gyrotropic_box_b3.md) | 8 | value is 0 | Gyrotropic | three real numbers. In reduced coordinates. Default value is 0.0 0.0 1.0 |
| 66 | [`gyrotropic_box_center`](postw90/gyrotropic/gyrotropic_box_center.md) | 8 | value is 0 | Gyrotropic | three real numbers. Optionally the integration may be restricted to a parallelogram, cent… |
| 67 | [`gyrotropic_degen_thresh`](postw90/gyrotropic/gyrotropic_degen_thresh.md) | 8 | — | Gyrotropic | The threshould to eliminate degenerate bands from the calculation in order to avoid diver… |
| 68 | [`gyrotropic_freq_max`](postw90/gyrotropic/gyrotropic_freq_max.md) | 8 | dis_froz_max | Gyrotropic | Upper limit of the frequency range for computing the optical activity. Units are eV. |
| 69 | [`gyrotropic_freq_min`](postw90/gyrotropic/gyrotropic_freq_min.md) | 8 | — | Gyrotropic | Lower limit of the frequency range for computing the optical activity. |
| 70 | [`gyrotropic_freq_step`](postw90/gyrotropic/gyrotropic_freq_step.md) | 8 | 0 | Gyrotropic | Difference between consecutive values of the optical frequency between `gyrotropic_freq_m… |
| 71 | [`gyrotropic_kmesh`](postw90/gyrotropic/gyrotropic_kmesh.md) | 8 | — | Gyrotropic | Overrides the `kmesh` global variable (see Sec. Global variables). |
| 72 | [`gyrotropic_smr_fixed_en_width`](postw90/gyrotropic/gyrotropic_smr_fixed_en_width.md) | 8 | — | Gyrotropic | Overrides the `smr_fixed_en_width` global variable (see Sec. Global variables). |
| 73 | [`gyrotropic_smr_max_arg`](postw90/gyrotropic/gyrotropic_smr_max_arg.md) | 8 | — | Gyrotropic | Overrides the `smr_max_arg` global variable (see Sec. Global variables). |
| 74 | [`gyrotropic_task`](postw90/gyrotropic/gyrotropic_task.md) | 8 | No default | Gyrotropic | The quantity to compute when `gyrotropic=true` |
| 75 | [`kpath`](postw90/kpath/kpath.md) | 8 | false | kpath | Determines whether to enter the kpath routines. |
| 76 | [`kpath_bands_colour`](postw90/kpath/kpath_bands_colour.md) | 8 | none | kpath | When `kpath_task=bands`, colour code the energy bands according to the specified quantity. |
| 77 | [`sc_eta`](postw90/berry/sc_eta.md) | 8 | 0 | berry | The width $\eta$ used to broaden energy differences in denominators of the form |
| 78 | [`translate_home_cell`](seedname_win/job_control/translate_home_cell.md) | 8 | false | Job Control | Determines whether to translate the final Wannier centres to the home unit cell at the en… |
| 79 | [`kubo_smr_fixed_en_width`](postw90/berry/kubo_smr_fixed_en_width.md) | 7 | — | berry | Overrides the `smr_fixed_en_width` global variable (see Sec. Global variables). |
| 80 | [`sc_phase_conv`](postw90/berry/sc_phase_conv.md) | 7 | 1 | berry | Convention for the expansion of the Bloch states in shift-current calculations. It can on… |
| 81 | [`transl_inv_full`](postw90/global_variables/transl_inv_full.md) | 6 | false | Global variables | If `transl_inv_full=true`, the translationally-invariant finite difference formula is use… |
| 82 | [`dis_spheres_first_wann`](seedname_win/disentanglement/dis_spheres_first_wann.md) | 5 | — | Disentanglement | Index of the first band that has to be considered as a Wannier function. Used only if `di… |
| 83 | [`dis_spheres_num`](seedname_win/disentanglement/dis_spheres_num.md) | 5 | — | Disentanglement | Number of spheres in reciprocal space where the k-dependent disentanglement is performed.… |
| 84 | [`dist_cutoff`](seedname_win/post_processing/dist_cutoff.md) | 5 | 1000 | Post-Processing | The largest distance between two WFs for which the Hamiltonian matrix element is retained… |
| 85 | [`dist_cutoff_mode`](seedname_win/post_processing/dist_cutoff_mode.md) | 5 | — | Post-Processing | Dimension in which the distance between two WFs is calculated. The vector connecting two … |
| 86 | [`dos`](postw90/dos/dos.md) | 5 | false | DOS | Determines whether to enter the DOS routines. |
| 87 | [`dos_energy_max`](postw90/dos/dos_energy_max.md) | 5 | the upper | DOS | Upper limit of the energy range for computing the DOS. Units are eV. |
| 88 | [`dos_energy_min`](postw90/dos/dos_energy_min.md) | 5 | the minimum value of the energy eigenvalues stored | DOS | Lower limit of the energy range for computing the DOS. Units are eV. |
| 89 | [`dos_energy_step`](postw90/dos/dos_energy_step.md) | 5 | 0 | DOS | Energy step for the grid of energies used to plot the dos. Units are eV. |
| 90 | [`num_valence_bands`](postw90/global_variables/num_valence_bands.md) | 5 | No default | Global variables | Number of valence bands of the system. Used in different modules and for the scissors shi… |
| 91 | [`one_dim_axis`](seedname_win/post_processing/one_dim_axis.md) | 5 | No default | Post-Processing | Extended direction for a one-dimensional system or confined direction for a two-dimension… |
| 92 | [`restart`](seedname_win/job_control/restart.md) | 5 | — | Job Control | If `restart` is present the code will attempt to restart the calculation from the `seedna… |
| 93 | [`tran_energy_step`](seedname_win/post_processing/tran_energy_step.md) | 5 | 0 | Post-Processing | Sampling interval of the energy values from `tran_win_min` to `tran_win_max`. Units are e… |
| 94 | [`tran_win_max`](seedname_win/post_processing/tran_win_max.md) | 5 | 3 | Post-Processing | The upper bound of the energy window for the transport calculation. Units are eV. |
| 95 | [`tran_win_min`](seedname_win/post_processing/tran_win_min.md) | 5 | -3 | Post-Processing | The lower bound of the energy window for the transport calculation. Units are eV. |
| 96 | [`translation_centre_frac`](seedname_win/post_processing/translation_centre_frac.md) | 5 | (0 | Post-Processing | Centre of the unit cell to which the final Wannier centres are translated. Numbers are in… |
| 97 | [`transport`](seedname_win/post_processing/transport.md) | 5 | — | Post-Processing | If `transport = true`, then the code will calculate quantum conductance and density of st… |
| 98 | [`transport_mode`](seedname_win/post_processing/transport_mode.md) | 5 | — | Post-Processing | If `transport_mode = bulk`, quantum conductance and density of states are calculated for … |
| 99 | [`use_bloch_phases`](seedname_win/wannierise/use_bloch_phases.md) | 5 | false | Wannierise | Determines whether to use the Bloch functions as the initial guess for the projections. C… |
| 100 | [`wvfn_formatted`](seedname_win/job_control/wvfn_formatted.md) | 5 | — | Job Control | If `wvfn_formatted`=`true`, then the wavefunctions will be read from disk as formatted (i… |
| 101 | [`dis_froz_proj`](seedname_win/disentanglement/dis_froz_proj.md) | 4 | — | Disentanglement | To activate projectability disentanglement procedure, which selectively discard/disentang… |
| 102 | [`geninterp`](postw90/generic_band_interpolation/geninterp.md) | 4 | false | Generic Band Interpolation | Determines whether to enter the Generic Band Interpolation routines. |
| 103 | [`geninterp_alsofirstder`](postw90/generic_band_interpolation/geninterp_alsofirstder.md) | 4 | false | Generic Band Interpolation | Whether to calculate also the first derivatives of the bands at the given $k$ points. |
| 104 | [`use_ss_functional`](seedname_win/wannierise/use_ss_functional.md) | 4 | false | Wannierise | If `true`, use Stengel-Spaldin spread functional and if `false`, use Marzari-Vanderbilt s… |
| 105 | [`wannier_plot_list`](seedname_win/post_processing/wannier_plot_list.md) | 4 | — | Post-Processing | A list of WF to plot. The WF numbered as per the `seedname.wout` file after the minimisat… |
| 106 | [`boltz_calc_also_dos`](postw90/boltzwann/boltz_calc_also_dos.md) | 3 | false | BoltzWann | Whether to calculate also the DOS while calculating the TDF. |
| 107 | [`boltz_dos_adpt_smr`](postw90/boltzwann/boltz_dos_adpt_smr.md) | 3 | — | BoltzWann | Overrides the `adpt_smr` global variable (see Sec. Global variables). |
| 108 | [`boltz_dos_energy_step`](postw90/boltzwann/boltz_dos_energy_step.md) | 3 | 0 | BoltzWann | Energy step for the grid of energies for the DOS. |
| 109 | [`boltz_dos_smr_fixed_en_width`](postw90/boltzwann/boltz_dos_smr_fixed_en_width.md) | 3 | — | BoltzWann | Overrides the `smr_fixed_en_width` global variable (see Sec. Global variables). |
| 110 | [`boltz_mu_max`](postw90/boltzwann/boltz_mu_max.md) | 3 | No default | BoltzWann | Maximum value for the chemical potential $\mu$ for which we want to calculate the transpo… |
| 111 | [`boltz_mu_min`](postw90/boltzwann/boltz_mu_min.md) | 3 | No default | BoltzWann | Minimum value for the chemical potential $\mu$ for which we want to calculate the transpo… |
| 112 | [`boltz_mu_step`](postw90/boltzwann/boltz_mu_step.md) | 3 | No default | BoltzWann | Energy step for the grid of chemical potentials $\mu$ for which we want to calculate the … |
| 113 | [`boltz_relax_time`](postw90/boltzwann/boltz_relax_time.md) | 3 | 10 fs | BoltzWann | The relaxation time to be used for the calculation of the TDF and the transport coefficie… |
| 114 | [`boltz_temp_max`](postw90/boltzwann/boltz_temp_max.md) | 3 | No default | BoltzWann | Maximum value for the temperature $T$ for which we want to calculate the transport coeffi… |
| 115 | [`boltz_temp_min`](postw90/boltzwann/boltz_temp_min.md) | 3 | No default | BoltzWann | Minimum value for the temperature $T$ for which we want to calculate the transport coeffi… |
| 116 | [`boltz_temp_step`](postw90/boltzwann/boltz_temp_step.md) | 3 | No default | BoltzWann | Energy step for the grid of temperatures $T$ for which we want to calculate the transport… |
| 117 | [`boltzwann`](postw90/boltzwann/boltzwann.md) | 3 | false | BoltzWann | Determines whether to enter the routines. |
| 118 | [`dis_proj_max`](seedname_win/disentanglement/dis_proj_max.md) | 3 | No default | Disentanglement | The upper bound for the projectability disentanglement procedure. For states with project… |
| 119 | [`dis_proj_min`](seedname_win/disentanglement/dis_proj_min.md) | 3 | No default | Disentanglement | The lower bound for the projectability disentanglement procedure. |
| 120 | [`kslice`](postw90/kslice/kslice.md) | 3 | false | kslice | Determines whether to enter the kslice routines. |
| 121 | [`postproc_setup`](seedname_win/job_control/postproc_setup.md) | 3 | false | Job Control | If `postproc_setup`=`true`, then the wannier code will write `seedname.nnkp` file and exi… |
| 122 | [`scissors_shift`](postw90/global_variables/scissors_shift.md) | 3 | 0 eV (i | Global variables | Scissors shift applied to the conduction bands. |
| 123 | [`smr_type`](postw90/global_variables/smr_type.md) | 3 | gauss | Global variables | Defines the analytical form used for the broadened delta function in the computation of t… |
| 124 | [`tran_read_ht`](seedname_win/post_processing/tran_read_ht.md) | 3 | false | Post-Processing | If `tran_write_ht = true`, then the Hamiltonian matrix formatted for the transport calcul… |
| 125 | [`transl_inv`](postw90/global_variables/transl_inv.md) | 3 | false | Global variables | If `transl_inv=true`, the Marzari-Vanderbilt formula is used for diagonal part of positio… |
| 126 | [`write_ndegen_applied`](seedname_win/post_processing/write_ndegen_applied.md) | 3 | false | Post-Processing | If `write_ndegen_applied = true`, then `seedname_hr.dat`, `seedname_r.dat` and `seedname_… |
| 127 | [`write_rmn`](seedname_win/post_processing/write_rmn.md) | 3 | false | Post-Processing | If `write_rmn = true`, then the position operator in the WF basis will be written to a fi… |
| 128 | [`write_xyz`](seedname_win/job_control/write_xyz.md) | 3 | false | Job Control | Determines whether to write the atomic positions and final Wannier centres to an xyz file… |
| 129 | [`kdotp_bands`](postw90/berry/kdotp_bands.md) | 2 | No default | berry | Band indexes of bands belonging to $k\cdot p$ basis. Number of entries must be equal to t… |
| 130 | [`kdotp_kpoint`](postw90/berry/kdotp_kpoint.md) | 2 | 0 | berry | Defines the $k$ point around which the $k\cdot p$ expansion is performed. |
| 131 | [`kdotp_num_bands`](postw90/berry/kdotp_num_bands.md) | 2 | No default | berry | Number of bands forming the $k\cdot p$ basis set. |
| 132 | [`kubo_eigval_max`](postw90/berry/kubo_eigval_max.md) | 2 | the upper | berry | Maximum energy eigenvalue of the eigenstates to be included in the evaluation of the opti… |
| 133 | [`num_elec_per_state`](postw90/global_variables/num_elec_per_state.md) | 2 | 1 if | Global variables | Number of electrons per state. It can only take the values one or two. |
| 134 | [`optimisation`](seedname_win/job_control/optimisation.md) | 2 | 3 | Job Control | This indicates the level of optimisation used in the code. This is a trade between speed … |
| 135 | [`precond`](seedname_win/wannierise/precond.md) | 2 | false | Wannierise | Whether or not to use preconditioning to speed up the minimization of the spreads. This i… |
| 136 | [`sc_use_eta_corr`](postw90/global_variables/sc_use_eta_corr.md) | 2 | true | Global variables | If `sc_use_eta_corr=true`, apply the finite-eta correction of the shift current (Eq. (19)… |
| 137 | [`slwf_num`](seedname_win/wannierise/slwf_num.md) | 2 | — | Wannierise | The number of objective Wannier functions for selective localisation in the selectively l… |
| 138 | [`spin_moment`](postw90/global_variables/spin_moment.md) | 2 | false | Global variables | Determines whether to evaluate the spin moment. |
| 139 | [`tetrahedron_cutoff`](postw90/berry/tetrahedron_cutoff.md) | 2 | $10^{-4}$ | berry | Relative threshold used to regularise the analytic integral over a tetrahedron. If two of… |
| 140 | [`tetrahedron_method`](postw90/berry/tetrahedron_method.md) | 2 | false | berry | If `true`, the Brillouin-zone integral for the spin Hall conductivity is evaluated by the… |
| 141 | [`tran_num_bb`](seedname_win/post_processing/tran_num_bb.md) | 2 | 0 | Post-Processing | Size of a bulk Hamiltonian matrix. This number is equal to the number of WFs in one princ… |
| 142 | [`tran_num_cell_ll`](seedname_win/post_processing/tran_num_cell_ll.md) | 2 | 0 | Post-Processing | Number of unit cells in one principal layer of left lead. Used if `transport_mode = lcr` … |
| 143 | [`tran_num_ll`](seedname_win/post_processing/tran_num_ll.md) | 2 | 0 | Post-Processing | Size of a left-lead Hamiltonian matrix. If `transport_mode = lcr` and `tran_read_ht = fal… |
| 144 | [`write_proj`](seedname_win/wannierise/write_proj.md) | 2 | — | Wannierise | If `write_proj = true`, then the projection of each of the original Bloch states lying in… |
| 145 | [`write_u_matrices`](seedname_win/post_processing/write_u_matrices.md) | 2 | false | Post-Processing | Write the $\mathbf{U}^{(\mathbf{k})}$ and $\mathbf{U}^{\mathrm{dis}(\mathbf{k})}$ matrice… |
| 146 | [`write_vdw_data`](seedname_win/job_control/write_vdw_data.md) | 2 | false | Job Control | Determines whether to write `seedname.vdw` for subsequent post-processing by the `w90vdw`… |
| 147 | [`bands_plot_dim`](seedname_win/post_processing/bands_plot_dim.md) | 1 | — | Post-Processing | Dimension of the system. If `bands_plot_dim < 3` and `bands_plot_mode = cut`, lattice vec… |
| 148 | [`bands_plot_mode`](seedname_win/post_processing/bands_plot_mode.md) | 1 | — | Post-Processing | To interpolate the band structure along the k-point path, either use the Slater-Koster in… |
| 149 | [`berry_curv_adpt_kmesh`](postw90/berry/berry_curv_adpt_kmesh.md) | 1 | 1 | berry | If a positive integer $n$ is given and `berry_task=ahc`[or `berry_task=shc`], an $n\times… |
| 150 | [`berry_curv_adpt_kmesh_thresh`](postw90/berry/berry_curv_adpt_kmesh_thresh.md) | 1 | 100 | berry | Magnitude of the Berry curvature[Berry curvature-like term of SHC] (in units of `berry_cu… |
| 151 | [`dis_proj_auto`](seedname_win/disentanglement/dis_proj_auto.md) | 1 | — | Disentanglement | Determine the projectability thresholds `dis_proj_min` and `dis_proj_max` automatically a… |
| 152 | [`dos_adpt_smr`](postw90/dos/dos_adpt_smr.md) | 1 | — | DOS | Overrides the `adpt_smr` global variable (see Sec. Global variables). |
| 153 | [`dos_smr_fixed_en_width`](postw90/dos/dos_smr_fixed_en_width.md) | 1 | — | DOS | Overrides the `smr_fixed_en_width` global variable (see Sec. Global variables). |
| 154 | [`higher_order_nearest_shells`](seedname_win/system/higher_order_nearest_shells.md) | 1 | — | System | Instead of 2, 3, ..., n times the first-order shells, search the nearest shells from the … |
| 155 | [`kmesh_shell_from_file`](seedname_win/system/kmesh_shell_from_file.md) | 1 | — | System | If set to `.true.`, the b-vectors of each shell, and their grouping into shells, are read… |
| 156 | [`kubo_adpt_smr_fac`](postw90/berry/kubo_adpt_smr_fac.md) | 1 | — | berry | Overrides the `adpt_smr_fac` global variable (see Sec. Global variables). |
| 157 | [`kubo_adpt_smr_max`](postw90/berry/kubo_adpt_smr_max.md) | 1 | — | berry | Overrides the `adpt_smr_max` global variable (see Sec. Global variables). |
| 158 | [`num_cg_steps`](seedname_win/wannierise/num_cg_steps.md) | 1 | 5 | Wannierise | Number of conjugate gradient steps to take before resetting to steepest descents. |
| 159 | [`num_guide_cycles`](seedname_win/wannierise/num_guide_cycles.md) | 1 | 1 | Wannierise | If `guiding_centres` is set to `true`, then the guiding centres are used only every `num_… |
| 160 | [`select_projections`](seedname_win/job_control/select_projections.md) | 1 | — | Job Control | A list of projections to be included in the wannierisation procedure. In the case that `n… |
| 161 | [`slwf_constrain`](seedname_win/wannierise/slwf_constrain.md) | 1 | — | Wannierise | If `slwf_constrain=true`, then the centres of the objective Wannier functions are constra… |
| 162 | [`slwf_lambda`](seedname_win/wannierise/slwf_lambda.md) | 1 | — | Wannierise | The value of the Lagrange multiplier $\lambda$ for the constraint term in term added to m… |
| 163 | [`spin_decomp`](postw90/global_variables/spin_decomp.md) | 1 | false | Global variables | If `true`, extra columns are added to some output files (such as `seedname-dos.dat` for t… |
| 164 | [`tetrahedron_avoid_degeneracy`](postw90/berry/tetrahedron_avoid_degeneracy.md) | 1 | $3\times10^{-4}$ | berry | Threshold below which a band splitting at a corner of a tetrahedron is treated as an acci… |
| 165 | [`wannier_plot_format`](seedname_win/post_processing/wannier_plot_format.md) | 1 | — | Post-Processing | WF can be plotted in either XCrySDen (xsf) format or Gaussian cube format. The valid opti… |
| 166 | [`wannier_plot_mode`](seedname_win/post_processing/wannier_plot_mode.md) | 1 | — | Post-Processing | Choose the mode in which to plot the WF, either as a molecule or as a crystal. |
| 167 | [`wannier_plot_radius`](seedname_win/post_processing/wannier_plot_radius.md) | 1 | 3 | Post-Processing | If `wannier_plot_format=cube`, then `wannier_plot_radius` is the radius of the sphere tha… |
| 168 | [`write_bvec`](seedname_win/post_processing/write_bvec.md) | 1 | false | Post-Processing | If `write_bvec = true`, then the matrix elements of bvector and their weights will be wri… |

## System（有使用的 9 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`mp_grid`](seedname_win/system/mp_grid.md) | 167 | No default |
| [`num_wann`](seedname_win/system/num_wann.md) | 162 | No default |
| [`num_bands`](seedname_win/system/num_bands.md) | 131 | num_bands |
| [`search_shells`](seedname_win/system/search_shells.md) | 72 | 36 |
| [`spinors`](seedname_win/system/spinors.md) | 55 | false |
| [`gamma_only`](seedname_win/system/gamma_only.md) | 12 | false |
| [`higher_order_n`](seedname_win/system/higher_order_n.md) | 9 | — |
| [`kmesh_shell_from_file`](seedname_win/system/kmesh_shell_from_file.md) | 1 | — |
| [`higher_order_nearest_shells`](seedname_win/system/higher_order_nearest_shells.md) | 1 | — |

## Job Control（有使用的 12 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`exclude_bands`](seedname_win/job_control/exclude_bands.md) | 33 | — |
| [`iprint`](seedname_win/job_control/iprint.md) | 23 | 1 |
| [`length_unit`](seedname_win/job_control/length_unit.md) | 14 | — |
| [`auto_projections`](seedname_win/job_control/auto_projections.md) | 9 | — |
| [`translate_home_cell`](seedname_win/job_control/translate_home_cell.md) | 8 | false |
| [`restart`](seedname_win/job_control/restart.md) | 5 | — |
| [`wvfn_formatted`](seedname_win/job_control/wvfn_formatted.md) | 5 | — |
| [`postproc_setup`](seedname_win/job_control/postproc_setup.md) | 3 | false |
| [`write_xyz`](seedname_win/job_control/write_xyz.md) | 3 | false |
| [`optimisation`](seedname_win/job_control/optimisation.md) | 2 | 3 |
| [`write_vdw_data`](seedname_win/job_control/write_vdw_data.md) | 2 | false |
| [`select_projections`](seedname_win/job_control/select_projections.md) | 1 | — |

## Disentanglement（有使用的 14 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`dis_win_max`](seedname_win/disentanglement/dis_win_max.md) | 108 | — |
| [`dis_froz_max`](seedname_win/disentanglement/dis_froz_max.md) | 102 | No default |
| [`dis_num_iter`](seedname_win/disentanglement/dis_num_iter.md) | 100 | 200 |
| [`dis_mix_ratio`](seedname_win/disentanglement/dis_mix_ratio.md) | 64 | 0 |
| [`dis_win_min`](seedname_win/disentanglement/dis_win_min.md) | 53 | — |
| [`dis_froz_min`](seedname_win/disentanglement/dis_froz_min.md) | 41 | — |
| [`dis_conv_tol`](seedname_win/disentanglement/dis_conv_tol.md) | 33 | 1 |
| [`dis_conv_window`](seedname_win/disentanglement/dis_conv_window.md) | 10 | — |
| [`dis_spheres_num`](seedname_win/disentanglement/dis_spheres_num.md) | 5 | — |
| [`dis_spheres_first_wann`](seedname_win/disentanglement/dis_spheres_first_wann.md) | 5 | — |
| [`dis_froz_proj`](seedname_win/disentanglement/dis_froz_proj.md) | 4 | — |
| [`dis_proj_min`](seedname_win/disentanglement/dis_proj_min.md) | 3 | No default |
| [`dis_proj_max`](seedname_win/disentanglement/dis_proj_max.md) | 3 | No default |
| [`dis_proj_auto`](seedname_win/disentanglement/dis_proj_auto.md) | 1 | — |

## Wannierise（有使用的 17 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`num_iter`](seedname_win/wannierise/num_iter.md) | 137 | 100 |
| [`num_print_cycles`](seedname_win/wannierise/num_print_cycles.md) | 49 | — |
| [`conv_window`](seedname_win/wannierise/conv_window.md) | 45 | -1 |
| [`conv_tol`](seedname_win/wannierise/conv_tol.md) | 42 | 1 |
| [`guiding_centres`](seedname_win/wannierise/guiding_centres.md) | 31 | false |
| [`num_dump_cycles`](seedname_win/wannierise/num_dump_cycles.md) | 11 | — |
| [`site_symmetry`](seedname_win/wannierise/site_symmetry.md) | 10 | false |
| [`symmetrize_eps`](seedname_win/wannierise/symmetrize_eps.md) | 10 | 1 |
| [`use_bloch_phases`](seedname_win/wannierise/use_bloch_phases.md) | 5 | false |
| [`use_ss_functional`](seedname_win/wannierise/use_ss_functional.md) | 4 | false |
| [`precond`](seedname_win/wannierise/precond.md) | 2 | false |
| [`write_proj`](seedname_win/wannierise/write_proj.md) | 2 | — |
| [`slwf_num`](seedname_win/wannierise/slwf_num.md) | 2 | — |
| [`num_cg_steps`](seedname_win/wannierise/num_cg_steps.md) | 1 | 5 |
| [`num_guide_cycles`](seedname_win/wannierise/num_guide_cycles.md) | 1 | 1 |
| [`slwf_constrain`](seedname_win/wannierise/slwf_constrain.md) | 1 | — |
| [`slwf_lambda`](seedname_win/wannierise/slwf_lambda.md) | 1 | — |

## Post-Processing（有使用的 34 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`use_ws_distance`](seedname_win/post_processing/use_ws_distance.md) | 79 | true |
| [`bands_plot`](seedname_win/post_processing/bands_plot.md) | 54 | false |
| [`fermi_energy`](seedname_win/post_processing/fermi_energy.md) | 45 | 0 |
| [`bands_num_points`](seedname_win/post_processing/bands_num_points.md) | 30 | — |
| [`wannier_plot`](seedname_win/post_processing/wannier_plot.md) | 16 | — |
| [`wannier_plot_supercell`](seedname_win/post_processing/wannier_plot_supercell.md) | 15 | 2 |
| [`fermi_energy_min`](seedname_win/post_processing/fermi_energy_min.md) | 15 | No default |
| [`fermi_energy_max`](seedname_win/post_processing/fermi_energy_max.md) | 15 | fermi_energy_min + 1 |
| [`fermi_energy_step`](seedname_win/post_processing/fermi_energy_step.md) | 15 | 0 |
| [`write_hr`](seedname_win/post_processing/write_hr.md) | 14 | false |
| [`bands_plot_format`](seedname_win/post_processing/bands_plot_format.md) | 11 | — |
| [`transport`](seedname_win/post_processing/transport.md) | 5 | — |
| [`transport_mode`](seedname_win/post_processing/transport_mode.md) | 5 | — |
| [`tran_win_min`](seedname_win/post_processing/tran_win_min.md) | 5 | -3 |
| [`tran_win_max`](seedname_win/post_processing/tran_win_max.md) | 5 | 3 |
| [`tran_energy_step`](seedname_win/post_processing/tran_energy_step.md) | 5 | 0 |
| [`translation_centre_frac`](seedname_win/post_processing/translation_centre_frac.md) | 5 | (0 |
| [`dist_cutoff`](seedname_win/post_processing/dist_cutoff.md) | 5 | 1000 |
| [`dist_cutoff_mode`](seedname_win/post_processing/dist_cutoff_mode.md) | 5 | — |
| [`one_dim_axis`](seedname_win/post_processing/one_dim_axis.md) | 5 | No default |
| [`wannier_plot_list`](seedname_win/post_processing/wannier_plot_list.md) | 4 | — |
| [`write_rmn`](seedname_win/post_processing/write_rmn.md) | 3 | false |
| [`write_ndegen_applied`](seedname_win/post_processing/write_ndegen_applied.md) | 3 | false |
| [`tran_read_ht`](seedname_win/post_processing/tran_read_ht.md) | 3 | false |
| [`tran_num_bb`](seedname_win/post_processing/tran_num_bb.md) | 2 | 0 |
| [`tran_num_ll`](seedname_win/post_processing/tran_num_ll.md) | 2 | 0 |
| [`tran_num_cell_ll`](seedname_win/post_processing/tran_num_cell_ll.md) | 2 | 0 |
| [`write_u_matrices`](seedname_win/post_processing/write_u_matrices.md) | 2 | false |
| [`wannier_plot_format`](seedname_win/post_processing/wannier_plot_format.md) | 1 | — |
| [`wannier_plot_mode`](seedname_win/post_processing/wannier_plot_mode.md) | 1 | — |
| [`wannier_plot_radius`](seedname_win/post_processing/wannier_plot_radius.md) | 1 | 3 |
| [`bands_plot_mode`](seedname_win/post_processing/bands_plot_mode.md) | 1 | — |
| [`bands_plot_dim`](seedname_win/post_processing/bands_plot_dim.md) | 1 | — |
| [`write_bvec`](seedname_win/post_processing/write_bvec.md) | 1 | false |

## Global variables（有使用的 13 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`uHu_formatted`](postw90/global_variables/uHu_formatted.md) | 22 | — |
| [`spn_formatted`](postw90/global_variables/spn_formatted.md) | 14 | false |
| [`kmesh`](postw90/global_variables/kmesh.md) | 12 | — |
| [`berry_curv_unit`](postw90/global_variables/berry_curv_unit.md) | 8 | ang2 |
| [`transl_inv_full`](postw90/global_variables/transl_inv_full.md) | 6 | false |
| [`num_valence_bands`](postw90/global_variables/num_valence_bands.md) | 5 | No default |
| [`smr_type`](postw90/global_variables/smr_type.md) | 3 | gauss |
| [`scissors_shift`](postw90/global_variables/scissors_shift.md) | 3 | 0 eV (i |
| [`transl_inv`](postw90/global_variables/transl_inv.md) | 3 | false |
| [`num_elec_per_state`](postw90/global_variables/num_elec_per_state.md) | 2 | 1 if |
| [`spin_moment`](postw90/global_variables/spin_moment.md) | 2 | false |
| [`sc_use_eta_corr`](postw90/global_variables/sc_use_eta_corr.md) | 2 | true |
| [`spin_decomp`](postw90/global_variables/spin_decomp.md) | 1 | false |

## DOS（有使用的 6 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`dos`](postw90/dos/dos.md) | 5 | false |
| [`dos_energy_min`](postw90/dos/dos_energy_min.md) | 5 | the minimum value of the energy eigenvalues stored |
| [`dos_energy_max`](postw90/dos/dos_energy_max.md) | 5 | the upper |
| [`dos_energy_step`](postw90/dos/dos_energy_step.md) | 5 | 0 |
| [`dos_adpt_smr`](postw90/dos/dos_adpt_smr.md) | 1 | — |
| [`dos_smr_fixed_en_width`](postw90/dos/dos_smr_fixed_en_width.md) | 1 | — |

## kpath（有使用的 4 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`kpath_task`](postw90/kpath/kpath_task.md) | 19 | bands |
| [`kpath_num_points`](postw90/kpath/kpath_num_points.md) | 19 | 100 |
| [`kpath`](postw90/kpath/kpath.md) | 8 | false |
| [`kpath_bands_colour`](postw90/kpath/kpath_bands_colour.md) | 8 | none |

## kslice（有使用的 6 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`kslice_task`](postw90/kslice/kslice_task.md) | 13 | fermi_lines |
| [`kslice_corner`](postw90/kslice/kslice_corner.md) | 13 | $(0 |
| [`kslice_b1`](postw90/kslice/kslice_b1.md) | 13 | $(1 |
| [`kslice_b2`](postw90/kslice/kslice_b2.md) | 13 | $(0 |
| [`kslice_2dkmesh`](postw90/kslice/kslice_2dkmesh.md) | 13 | — |
| [`kslice`](postw90/kslice/kslice.md) | 3 | false |

## berry（有使用的 26 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`berry_task`](postw90/berry/berry_task.md) | 41 | No default |
| [`berry_kmesh`](postw90/berry/berry_kmesh.md) | 38 | — |
| [`berry`](postw90/berry/berry.md) | 33 | false |
| [`kubo_freq_max`](postw90/berry/kubo_freq_max.md) | 16 | dis_froz_max |
| [`kubo_freq_step`](postw90/berry/kubo_freq_step.md) | 16 | 0 |
| [`kubo_adpt_smr`](postw90/berry/kubo_adpt_smr.md) | 15 | — |
| [`shc_freq_scan`](postw90/berry/shc_freq_scan.md) | 15 | false |
| [`shc_method`](postw90/berry/shc_method.md) | 15 | — |
| [`shc_alpha`](postw90/berry/shc_alpha.md) | 15 | 1 |
| [`shc_beta`](postw90/berry/shc_beta.md) | 15 | 2 |
| [`shc_gamma`](postw90/berry/shc_gamma.md) | 15 | 3 |
| [`kubo_freq_min`](postw90/berry/kubo_freq_min.md) | 13 | — |
| [`sc_eta`](postw90/berry/sc_eta.md) | 8 | 0 |
| [`kubo_smr_fixed_en_width`](postw90/berry/kubo_smr_fixed_en_width.md) | 7 | — |
| [`sc_phase_conv`](postw90/berry/sc_phase_conv.md) | 7 | 1 |
| [`kubo_eigval_max`](postw90/berry/kubo_eigval_max.md) | 2 | the upper |
| [`tetrahedron_method`](postw90/berry/tetrahedron_method.md) | 2 | false |
| [`tetrahedron_cutoff`](postw90/berry/tetrahedron_cutoff.md) | 2 | $10^{-4}$ |
| [`kdotp_kpoint`](postw90/berry/kdotp_kpoint.md) | 2 | 0 |
| [`kdotp_num_bands`](postw90/berry/kdotp_num_bands.md) | 2 | No default |
| [`kdotp_bands`](postw90/berry/kdotp_bands.md) | 2 | No default |
| [`berry_curv_adpt_kmesh`](postw90/berry/berry_curv_adpt_kmesh.md) | 1 | 1 |
| [`berry_curv_adpt_kmesh_thresh`](postw90/berry/berry_curv_adpt_kmesh_thresh.md) | 1 | 100 |
| [`kubo_adpt_smr_fac`](postw90/berry/kubo_adpt_smr_fac.md) | 1 | — |
| [`kubo_adpt_smr_max`](postw90/berry/kubo_adpt_smr_max.md) | 1 | — |
| [`tetrahedron_avoid_degeneracy`](postw90/berry/tetrahedron_avoid_degeneracy.md) | 1 | $3\times10^{-4}$ |

## Gyrotropic（有使用的 13 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`gyrotropic`](postw90/gyrotropic/gyrotropic.md) | 8 | false |
| [`gyrotropic_task`](postw90/gyrotropic/gyrotropic_task.md) | 8 | No default |
| [`gyrotropic_kmesh`](postw90/gyrotropic/gyrotropic_kmesh.md) | 8 | — |
| [`gyrotropic_freq_min`](postw90/gyrotropic/gyrotropic_freq_min.md) | 8 | — |
| [`gyrotropic_freq_max`](postw90/gyrotropic/gyrotropic_freq_max.md) | 8 | dis_froz_max |
| [`gyrotropic_freq_step`](postw90/gyrotropic/gyrotropic_freq_step.md) | 8 | 0 |
| [`gyrotropic_smr_fixed_en_width`](postw90/gyrotropic/gyrotropic_smr_fixed_en_width.md) | 8 | — |
| [`gyrotropic_smr_max_arg`](postw90/gyrotropic/gyrotropic_smr_max_arg.md) | 8 | — |
| [`gyrotropic_degen_thresh`](postw90/gyrotropic/gyrotropic_degen_thresh.md) | 8 | — |
| [`gyrotropic_box_center`](postw90/gyrotropic/gyrotropic_box_center.md) | 8 | value is 0 |
| [`gyrotropic_box_b1`](postw90/gyrotropic/gyrotropic_box_b1.md) | 8 | value is 1 |
| [`gyrotropic_box_b2`](postw90/gyrotropic/gyrotropic_box_b2.md) | 8 | value is 0 |
| [`gyrotropic_box_b3`](postw90/gyrotropic/gyrotropic_box_b3.md) | 8 | value is 0 |

## BoltzWann（有使用的 12 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`boltzwann`](postw90/boltzwann/boltzwann.md) | 3 | false |
| [`boltz_relax_time`](postw90/boltzwann/boltz_relax_time.md) | 3 | 10 fs |
| [`boltz_mu_min`](postw90/boltzwann/boltz_mu_min.md) | 3 | No default |
| [`boltz_mu_max`](postw90/boltzwann/boltz_mu_max.md) | 3 | No default |
| [`boltz_mu_step`](postw90/boltzwann/boltz_mu_step.md) | 3 | No default |
| [`boltz_temp_min`](postw90/boltzwann/boltz_temp_min.md) | 3 | No default |
| [`boltz_temp_max`](postw90/boltzwann/boltz_temp_max.md) | 3 | No default |
| [`boltz_temp_step`](postw90/boltzwann/boltz_temp_step.md) | 3 | No default |
| [`boltz_calc_also_dos`](postw90/boltzwann/boltz_calc_also_dos.md) | 3 | false |
| [`boltz_dos_energy_step`](postw90/boltzwann/boltz_dos_energy_step.md) | 3 | 0 |
| [`boltz_dos_adpt_smr`](postw90/boltzwann/boltz_dos_adpt_smr.md) | 3 | — |
| [`boltz_dos_smr_fixed_en_width`](postw90/boltzwann/boltz_dos_smr_fixed_en_width.md) | 3 | — |

## Generic Band Interpolation（有使用的 2 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`geninterp`](postw90/generic_band_interpolation/geninterp.md) | 4 | false |
| [`geninterp_alsofirstder`](postw90/generic_band_interpolation/geninterp_alsofirstder.md) | 4 | false |

---

由 `fetch_tool_params.py` 自动生成。
