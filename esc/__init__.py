# -*- coding: utf-8 -*-
from .bader import run_bader_workflow, run_bader_vtst_workflow
from .esc_core import (
    run_post_workflow,
    run_chgspin,
    run_mag_workflow,
    get_inherited_algo,
)
from .dos import run_dos_workflow, run_dos_90_workflow
from .charge_density import (run_chg_plot_workflow, run_cdd_workflow, run_cdd3_workflow)
from .parchg import run_parchg_workflow, run_fband_workflow
from .cohp import (run_cohp_workflow, LobsterinGenerator,
                   run_cohp_report_workflow, ensure_curve_plots,
                   plot_curve, plot_integrals, plot_panels,
                   run_cohp_compare_workflow)
from .cfs import run_cfs_workflow
from .pbc import run_pbc_workflow
from .dbc import run_dbc_workflow
from .rsh import run_rsh_workflow
from .bca import run_bca_workflow
from .batch import (
    run_bader_batch,
    run_bader_vtst_batch,
    run_elf_batch,
    run_chgspin_batch,
)

from .work_function import (run_wf_workflow, run_wf_batch_workflow,
                             run_wf_report_workflow,
                             run_wf_plot_workflow)

__all__ = [
    'run_cdd3_workflow',
    'run_chg_plot_workflow',
    'run_bader_workflow',
    'run_bader_vtst_workflow',
    'run_post_workflow',
    'run_parchg_workflow',
    'run_fband_workflow',
    'run_cohp_workflow',
    'run_cohp_report_workflow',
    'run_cohp_compare_workflow',
    'ensure_curve_plots',
    'plot_curve',
    'plot_integrals',
    'run_cfs_workflow',
    'run_pbc_workflow',
    'run_chgspin',
    'run_mag_workflow',
    'run_cdd_workflow',
    'get_inherited_algo',
    'run_dos_workflow',
    'run_dos_90_workflow',
    'LobsterinGenerator',
    'run_wf_workflow',
    'run_wf_batch_workflow',
    'run_wf_report_workflow',
    'run_wf_plot_workflow',
    'run_dbc_workflow',
    'run_rsh_workflow',
    'run_bca_workflow',
    'run_bader_batch',
    'run_bader_vtst_batch',
    'run_elf_batch',
    'run_chgspin_batch',
]
