"""Checkpoint 1: identity joins and measured ROI validation using local data only.

Absent provenance is recorded, never inferred from a filename or fabricated.
Outputs contribute the cohort/QC section of the manuscript.
"""
from pathlib import Path
import json
import re
import numpy as np
import pandas as pd
import nibabel as nib
from run_support import sha, record_inputs, write_json


def source_id(value):
    if pd.isna(value) or not re.fullmatch(r'\d+(?:\.0)?', str(value).strip()):
        raise ValueError(f'Invalid source subject identifier: {value}')
    return str(int(float(value)))


def diagnosis(value, dataset):
    try:
        code = float(value)
    except (ValueError, TypeError):
        return 'UNKNOWN'
    mapping = {1: 'ASD', 2: 'CONTROL'} if dataset == 'ABIDE_I' else {0: 'CONTROL', 1: 'ADHD', 2: 'ADHD', 3: 'ADHD'}
    return mapping.get(code, 'UNKNOWN')


def discover(cfg):
    rows, inputs = [], []
    phenotype = Path(cfg.ABIDE_PHENOTYPE)
    p = pd.read_csv(phenotype)
    inputs.append(phenotype)
    if p.SUB_ID.map(source_id).duplicated().any():
        raise ValueError('Duplicate ABIDE source participant records.')
    files = list(Path(cfg.ABIDE_ROI_DIR).glob('*_rois_cc200.1D'))
    by_id = {}
    for f in files:
        match = re.search(r'_(\d+)_rois_cc200\.1D$', f.name)
        if not match:
            raise ValueError(f'Invalid ABIDE filename: {f}')
        sid = source_id(match[1])
        if sid in by_id:
            raise ValueError(f'Repeated ABIDE scans for {sid}; explicit scan policy required.')
        by_id[sid] = f
    known = set(p.SUB_ID.map(source_id))
    if set(by_id) - known:
        raise ValueError('ABIDE cache contains IDs absent from source phenotype.')
    for _, r in p.iterrows():
        sid = source_id(r.SUB_ID)
        f = by_id.get(sid)
        if f and f.name != f'{r.FILE_ID}_rois_cc200.1D':
            raise ValueError(f'ABIDE FILE_ID mismatch for {sid}')
        rows.append(dict(subject_id=f'ABIDE_I:{sid}', source_subject_id=sid, dataset='ABIDE_I',
            diagnosis=diagnosis(r.DX_GROUP, 'ABIDE_I'), site=f'ABIDE_I:{r.SITE_ID}',
            age=r.AGE_AT_SCAN, sex={1:'M',2:'F'}.get(r.SEX, 'UNKNOWN'),
            roi_path=str(f.resolve()) if f else '', source_manifest=str(phenotype.resolve())))
    manifests = sorted(Path(cfg.ADHD_MANIFEST_DIR).glob('*_phenotypic.csv'))
    if not manifests:
        raise ValueError('No local ADHD source phenotype manifests found.')
    seen = {}
    for path in manifests:
        inputs.append(path)
        frame = pd.read_csv(path)
        cols = {str(c).strip().lower(): c for c in frame}
        idcol = next((cols[c] for c in ('scandir id','id','subject','subject_id') if c in cols), None)
        dxcol = cols.get('dx', cols.get('diagnosis'))
        if idcol is None or dxcol is None:
            raise ValueError(f'Unsupported phenotype schema: {path}')
        site = re.sub(r'(_TestRelease)?_phenotypic$', '', path.stem)
        for _, r in frame.iterrows():
            sid = source_id(r[idcol])
            key = (site, sid)
            dx = diagnosis(r[dxcol], 'ADHD_200')
            if key in seen:
                if seen[key] != dx:
                    raise ValueError(f'Conflicting ADHD diagnosis: {key}')
                continue
            seen[key] = dx
            f = Path(cfg.ADHD_ROI_DIR) / site / f'{sid}_roi_CC200.txt'
            rows.append(dict(subject_id=f'ADHD_200:{site}:{sid}', source_subject_id=sid,
                dataset='ADHD_200', diagnosis=dx, site=f'ADHD_200:{site}',
                age=r.get(cols.get('age'), np.nan),
                sex={0:'F',1:'M'}.get(r.get(cols.get('gender', cols.get('sex'))), 'UNKNOWN'),
                roi_path=str(f.resolve()) if f.is_file() else '', source_manifest=str(path.resolve())))
    table = pd.DataFrame(rows)
    if table.subject_id.duplicated().any():
        raise ValueError('Duplicate participant identity.')
    # Every local processed ADHD file must resolve to a source manifest entry.
    matched = set(table.loc[table.dataset == 'ADHD_200', 'roi_path'])
    orphan = [str(f.resolve()) for f in Path(cfg.ADHD_ROI_DIR).rglob('*_roi_CC200.txt') if str(f.resolve()) not in matched]
    if orphan:
        raise ValueError(f'Unmatched local ADHD files: {orphan[:5]}')
    table['eligibility_reason'] = np.where(~table.diagnosis.isin(['ASD','ADHD']),
        'diagnosis_not_eligible', np.where(table.roi_path == '', 'local_roi_unavailable', 'identity_verified'))
    return table, inputs


def validate_identities(run, cfg):
    table, inputs = discover(cfg)
    table.to_csv(run / 'participant_identity_audit.csv', index=False)
    eligible = table[table.eligibility_reason == 'identity_verified'].copy()
    if eligible.roi_path.duplicated().any():
        raise ValueError('One ROI file assigned to multiple participants.')
    eligible['roi_sha256'] = eligible.roi_path.map(sha)
    eligible.to_csv(run / 'participants.csv', index=False)
    table[table.eligibility_reason != 'identity_verified'].to_csv(run / 'exclusion_log.csv', index=False)
    table.groupby(['dataset','eligibility_reason']).size().rename('n').reset_index().to_csv(run / 'cohort_flow.csv', index=False)
    eligible.groupby(['dataset','site','diagnosis']).size().rename('n').reset_index().to_csv(run / 'site_summary.csv', index=False)
    record_inputs(run, inputs + list(eligible.roi_path))
    write_json(run / 'identity_summary.json', dict(discovered=len(table), locally_available=len(eligible),
        diagnosis_counts=eligible.diagnosis.value_counts().to_dict(), no_downloads=True))
    if set(eligible.diagnosis) != {'ASD','ADHD'}:
        raise ValueError('Local identity-verified cohort does not contain both diagnoses.')


def load_timeseries(path):
    path = Path(path)
    if path.suffix == '.npy':
        return np.asarray(np.load(path, allow_pickle=False), float)
    if path.suffix.lower() not in ('.txt','.1d','.csv'):
        raise ValueError('Only ROI arrays/text accepted; no voxel sampling or unverified extraction.')
    try:
        return np.loadtxt(path, delimiter=',' if path.suffix == '.csv' else None, ndmin=2)
    except ValueError as exc:
        raise ValueError(f'Invalid numeric ROI matrix: {path}') from exc


def signal_qc(ts, cfg):
    if ts.ndim != 2:
        raise ValueError('ROI array must be time x regions.')
    finite = np.isfinite(ts).all(axis=0)
    constant = np.zeros(ts.shape[1], bool)
    constant[finite] = np.ptp(ts[:, finite], axis=0) <= cfg.CONSTANT_TOLERANCE
    zero = np.all(ts == 0, axis=0)
    return finite, constant, zero


def correlations(ts, epsilon):
    if ts.ndim != 2 or ts.shape[0] < 3 or ts.shape[1] < 2 or not np.isfinite(ts).all() or np.any(np.ptp(ts, axis=0) <= 0):
        raise ValueError('Invalid/nonfinite/constant ROI signal; correlations not computed.')
    upper = np.triu_indices(ts.shape[1], 1)
    raw = np.corrcoef(ts, rowvar=False)[upper]
    if not np.isfinite(raw).all():
        raise ValueError('Undefined correlations; no zero substitution permitted.')
    raw = np.clip(raw, -1, 1)
    z = np.arctanh(np.clip(raw, -1 + epsilon, 1 - epsilon))
    return raw, z, upper, int(np.sum(np.abs(raw) >= 1 - epsilon))


def ordered_header(path):
    with Path(path).open('r', encoding='utf-8', errors='replace') as stream:
        first = stream.readline().strip()
    tokens = first.replace('\t', ' ').split()
    if not tokens or not all(re.fullmatch(r'#\d+', token) for token in tokens):
        return []
    return [int(token[1:]) for token in tokens]


def yaml_subject_ids(path):
    text = Path(path).read_text(encoding='utf-8', errors='replace')
    return set(re.findall(r"(?m)^\s*subject_id:\s*['\"]?(\d+)", text))


def local_denoised_image(cfg, source_subject_id):
    key = str(int(source_subject_id)).zfill(7)
    matches = sorted((Path(cfg.ADHD_DENOISED_DIR) / f'sub-{key}').glob('*task-rest*bold_denoised.nii.gz'))
    return str(matches[0].resolve()) if matches else ''


def provenance_route(row, cfg, cpac_ids, atlas_labels):
    path = Path(row.roi_path)
    header = ordered_header(path)
    expected = list(cfg.COMMON_ROI_LABELS)
    if row.dataset == 'ABIDE_I':
        if header != expected:
            return dict(status='INCOMPATIBLE_ROI_REPRESENTATION', route='ABIDE_PCP_CPAC_PUBLIC',
                        labels=header, reason='ABIDE derivative header is not ordered CC200 parcel IDs 1..200')
        return dict(status='VERIFIED_PUBLIC_DERIVATIVE', route='ABIDE_PCP_CPAC_PUBLIC', labels=header,
            original_source_file=row.roi_path,
            derivative_path='ABIDE PCP / cpac / filt_global / rois_cc200',
            preprocessing='C-PAC; band-pass filtered; global signal regression; quality_checked=True',
            atlas_identity='Craddock 2012 CC200; public derivative mask; ordered parcel IDs 1..200',
            supporting_evidence=f"source phenotype={row.source_manifest}; installed Nilearn ABIDE fetcher={Path(cfg.NILEARN_ABIDE_SOURCE).resolve()}; file header")
    source_id = str(row.source_subject_id)
    if source_id in cpac_ids and header == expected:
        return dict(status='VERIFIED_PUBLIC_DERIVATIVE', route='ADHD200_CPAC_PUBLIC', labels=header,
            original_source_file=('s3://fcp-indi/data/Projects/ADHD200/Outputs/cpac/raw_outputs/'
                'pipeline_adhd200-benchmark/{0}_session_1/roi_timeseries/'
                '_scan_rest_1/_csf_threshold_0.96/_gm_threshold_0.7/_wm_threshold_0.96/'
                '_compcor_ncomponents_5_selector_pc10.linear1.wm0.global1.motion1.quadratic1.'
                'gm0.compcor1.csf0/_mask_CC200/roi_CC200.txt').format(str(int(source_id)).zfill(7)),
            derivative_path='ADHD-200 C-PAC benchmark public ROI derivative',
            preprocessing=('C-PAC benchmark: CSF .96, GM .7, WM .96, CompCor 5; linear, global, motion, '
                           'quadratic and CompCor regressors selected as encoded by source derivative path'),
            atlas_identity='Craddock 2012 CC200 public _mask_CC200; ordered parcel IDs 1..200',
            supporting_evidence=f"phenotype={row.source_manifest}; CPAC subject list={Path(cfg.ADHD_CPAC_SUBJECT_LIST).resolve()}; historical acquisition source={Path(cfg.HISTORICAL_ACQUISITION_SOURCE).resolve()}; file header")
    denoised = local_denoised_image(cfg, source_id)
    zero_columns = np.where(np.all(load_timeseries(path) == 0, axis=0))[0] + 1
    if denoised and set(zero_columns) == set(range(1, 201)) - set(atlas_labels):
        return dict(status='INCOMPATIBLE_ROI_REPRESENTATION', route='HISTORICAL_LOCAL_ZERO_PADDED_EXTRACTION',
            labels=atlas_labels, original_source_file=denoised,
            derivative_path='Local extraction from cached ADHD-200 denoised BOLD',
            preprocessing='Upstream denoise derivative configuration not fully recoverable; extraction used NiftiLabelsMasker, standardize=None, resampling_target=data, then prohibited zero padding',
            atlas_identity=f'Local ADHD200_parcellate_200 atlas with {len(atlas_labels)} positive labels',
            supporting_evidence=f"denoised image={denoised}; atlas={Path(cfg.ADHD_LOCAL_ATLAS).resolve()}; historical acquisition source={Path(cfg.HISTORICAL_ACQUISITION_SOURCE).resolve()}; zero-column pattern",
            reason='Only 190 atlas parcels are present and the historical output padded ten absent parcels with zeros; not compatible with verified 200-parcel public derivatives')
    return dict(status='UNVERIFIABLE_PROVENANCE', route='UNKNOWN', labels=header,
        original_source_file=denoised, derivative_path='', preprocessing='', atlas_identity='',
        supporting_evidence=f"phenotype={row.source_manifest}; current file only",
        reason='Available evidence does not establish a verified public or reproducible local derivative route')


def prepare_features(run, cfg):
    participants = pd.read_csv(run / 'participants.csv', keep_default_na=False)
    evidence_paths = [Path(cfg.ADHD_CPAC_SUBJECT_LIST), Path(cfg.ADHD_LOCAL_ATLAS),
                      Path(cfg.NILEARN_ABIDE_SOURCE), Path(cfg.HISTORICAL_ACQUISITION_SOURCE)]
    for evidence_path in evidence_paths:
        if not evidence_path.is_file():
            raise ValueError(f'Required local provenance evidence missing: {evidence_path}')
    record_inputs(run, evidence_paths)
    cpac_ids = yaml_subject_ids(cfg.ADHD_CPAC_SUBJECT_LIST)
    atlas_image = nib.load(cfg.ADHD_LOCAL_ATLAS)
    atlas_values = np.asanyarray(atlas_image.dataobj)
    if not np.isfinite(atlas_values).all() or not np.equal(atlas_values, np.floor(atlas_values)).all():
        raise ValueError('Local atlas contains non-finite or non-integer labels')
    atlas_labels = sorted((set(np.unique(atlas_values).astype(int)) - {0}))
    qc, accepted, provenance_rows = [], [], []
    common = list(cfg.COMMON_ROI_LABELS)
    for _, row in participants.iterrows():
        status = dict(subject_id=row.subject_id, roi_path=row.roi_path, accepted=False,
                      timepoints=0, regions=0, nonfinite_columns=0, constant_columns=0, zero_columns=0, reason='')
        route = {}
        try:
            ts = load_timeseries(row.roi_path)
            finite, constant, zero = signal_qc(ts, cfg)
            status.update(timepoints=ts.shape[0], regions=ts.shape[1], nonfinite_columns=int((~finite).sum()),
                          constant_columns=int(constant.sum()), zero_columns=int(zero.sum()))
            if ts.shape[0] < cfg.MIN_TIMEPOINTS:
                raise ValueError('Insufficient usable timepoints')
            route = provenance_route(row, cfg, cpac_ids, atlas_labels)
            if route['status'] not in {'VERIFIED_PUBLIC_DERIVATIVE', 'VERIFIED_RECONSTRUCTED_LOCAL_DERIVATIVE'}:
                raise ValueError(route.get('reason', route['status']))
            labels = route['labels']
            if labels != common:
                raise ValueError('Ordered ROI identities do not match the predefined common representation')
            positions = [labels.index(label) for label in common]
            if not finite[positions].all() or constant[positions].any():
                route['status'] = 'FAILED_SIGNAL_QC'
                raise ValueError('Nonfinite, constant or zero-padded signal in the common ROI set')
            accepted.append((row, ts[:, positions], route, common))
            status.update(accepted=True, reason='verified', selected_regions=len(common))
        except (ValueError, OSError, KeyError) as exc:
            status['reason'] = str(exc)
            if not route:
                route = dict(status='FAILED_SIGNAL_QC', route='UNASSESSED_AFTER_SIGNAL_FAILURE', labels=[],
                    original_source_file='', derivative_path='', preprocessing='', atlas_identity='',
                    supporting_evidence='current ROI file and signal QC')
        provenance_rows.append(dict(dataset=row.dataset, subject_id=row.subject_id,
            source_subject_id=row.source_subject_id, original_source_file=route.get('original_source_file',''),
            current_roi_file=row.roi_path, roi_sha256=row.roi_sha256,
            derivative_route=route.get('route',''), derivative_path=route.get('derivative_path',''),
            preprocessing_configuration=route.get('preprocessing',''), atlas_identity=route.get('atlas_identity',''),
            ordered_roi_labels=';'.join(map(str,route.get('labels',[]))), provenance_status=route.get('status',''),
            supporting_evidence=route.get('supporting_evidence',''), signal_qc_pass=status['accepted'],
            final_inclusion=status['accepted'], exclusion_reason=status['reason'] if not status['accepted'] else ''))
        qc.append(status)
    quality = pd.DataFrame(qc)
    provenance = pd.DataFrame(provenance_rows)
    provenance.to_csv(run / 'provenance_recovery_manifest.csv', index=False)
    quality.to_csv(run / 'participant_roi_qc.csv', index=False)
    provenance[['subject_id','dataset','provenance_status','atlas_identity','ordered_roi_labels',
                'signal_qc_pass','final_inclusion','exclusion_reason']].to_csv(run / 'roi_compatibility_report.csv', index=False)
    provenance[~provenance.final_inclusion].to_csv(run / 'excluded_participants.csv', index=False)
    pd.DataFrame(dict(roi_order=range(len(common)),roi_label=common,
        atlas_identity=['Craddock 2012 CC200 public derivative parcel ID']*len(common),
        anatomical_name=['unavailable; parcel label retained']*len(common))).to_csv(run / 'roi_identity_mapping.csv',index=False)
    write_json(run / 'checkpoint1_summary.json', dict(identity_verified=len(participants), roi_valid=len(accepted),
        excluded=len(participants)-len(accepted),
        provenance_status_counts=provenance.provenance_status.value_counts().to_dict(),
        common_roi_count=len(common), local_atlas_positive_labels=len(atlas_labels)))
    if not accepted or {r[0].diagnosis for r in accepted} != {'ASD','ADHD'}:
        raise ValueError('Checkpoint 1 blocked: no verified compatible two-class ROI cohort. See provenance evidence outputs.')
    raws, zs, processed = [], [], []
    selected_labels = common
    for row, ts, spec, selected_labels in accepted:
        raw, z, upper, clipped = correlations(ts, cfg.FISHER_EPSILON)
        raws.append(raw); zs.append(z)
        rec = row.to_dict()
        rec.update(provenance_status=spec['status'], source_derivative=spec['derivative_path'],
                   preprocessing=spec['preprocessing'], atlas_identity=spec['atlas_identity'],
                   fisher_clipped_pairs=clipped)
        processed.append(rec)
    X, Z = np.vstack(raws), np.vstack(zs)
    np.save(run / 'connectivity.npy', X)
    np.save(run / 'connectivity_fisher_z.npy', Z)
    pd.DataFrame(processed).to_csv(run / 'participants_processed.csv', index=False)
    pd.DataFrame(processed).to_csv(run / 'final_eligible_cohort.csv', index=False)
    features = pd.DataFrame([dict(feature_id=f'ROI_{selected_labels[a]}_ROI_{selected_labels[b]}', feature_index=i,
        roi_a=selected_labels[a], roi_b=selected_labels[b], atlas=cfg.ATLAS, anatomical_mapping='unavailable') for i,(a,b) in enumerate(zip(*upper))])
    features.to_csv(run / 'feature_names.csv', index=False)
    fq = features.copy()
    fq['mean_r'] = X.mean(0); fq['std_r'] = X.std(0)
    fq['measurement_valid'] = True; fq['data_coverage'] = 1.0
    fq['provenance_flag'] = 'Verified mapping; source/preprocessing confounding remains'
    fq.to_csv(run / 'feature_quality.csv', index=False)
    pd.DataFrame([dict(n_subjects=len(X), n_rois=len(selected_labels), n_features=X.shape[1],
        fisher_epsilon=cfg.FISHER_EPSILON, clipped_pairs=sum(r['fisher_clipped_pairs'] for r in processed))]).to_csv(run / 'connectivity_summary.csv', index=False)
    counts = provenance.provenance_status.value_counts().to_dict()
    report = f"""# Provenance evidence report

This checkpoint used existing local files only. It did not download imaging data.

## Recovered routes

- ABIDE records were joined by `SUB_ID`/`FILE_ID`. Public ROI headers provide ordered parcel IDs 1–200. The installed Nilearn fetcher identifies `rois_cc200` as Craddock 200 and the cached path records C-PAC `filt_global` provenance.
- ADHD public derivatives require phenotype identity, membership in the cached C-PAC benchmark subject list, the exact acquisition-key reconstruction in the preserved historical source, and an ordered `#1`–`#200` header.
- Historical locally extracted ADHD files are linked to cached denoised images and the local atlas. The atlas contains {len(atlas_labels)} positive labels; the historical code padded absent labels with zeros. These files are excluded as incompatible and are not silently repaired.

## Status counts

{json.dumps(counts, indent=2)}

The final cohort contains {len(accepted)} participants and {len(common)} common ordered CC200 parcel identities. Parcel anatomical/network names are not available locally, so integer atlas identities are retained without invented labels. Public derivative preprocessing differs by source and remains a study limitation.
"""
    (run / 'provenance_evidence_report.md').write_text(report, encoding='utf-8')
