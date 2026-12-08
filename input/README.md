Source data goes here. Nothing in this folder is committed: ABIDE I and
ADHD-200 are redistributable only under their own data use terms.

Expected layout:

```
input/ABIDE_I/ABIDE_pcp/Phenotypic_V1_0b_preprocessed1.csv
input/ABIDE_I/ABIDE_pcp/cpac/filt_global/*_rois_cc200.1D
input/ADHD_200/RawDataBIDS/processed_rois/<site>/<id>_roi_CC200.txt
```

ABIDE I preprocessed derivatives (C-PAC, `filt_global`, `rois_cc200`) come from
the ABIDE Preprocessed Initiative, or from Nilearn's `fetch_abide_pcp`.
ADHD-200 derivatives come from the ADHD-200 Preprocessed Initiative / FCP-INDI.

The ADHD-200 manifests, atlas and denoised images live outside this folder,
under `external/ADHD200/` by default. See `config.py` for the environment
variables that relocate any of these paths.
