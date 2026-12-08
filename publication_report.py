"""Figures, tables and factual prose derived only from completed run artifacts."""
import shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve
from research_analysis import load_data, LIMITATION
from run_support import write_json, manifest


def save_figure(fig,folder,name,cfg):
    fig.tight_layout()
    fig.savefig(folder/f'{name}.png',dpi=cfg.FIGURE_DPI,bbox_inches='tight')
    fig.savefig(folder/f'{name}.svg',bbox_inches='tight')
    plt.close(fig)


def prioritization_figures(run,cfg):
    folder=run/'figures'; folder.mkdir(exist_ok=True)
    evidence=pd.read_csv(run/'feature_evidence_matrix.csv')
    candidates=pd.read_csv(run/'prioritized_connectivity_features.csv')
    top=candidates.head(cfg.TOP_DISPLAY_FEATURES)
    fig,ax=plt.subplots(figsize=(9,6))
    if len(top):
        ax.barh(top.feature_id,top.cohens_d); ax.invert_yaxis()
        ax.set_xlabel("Cohen's d on Fisher z (ASD minus ADHD)")
    else: ax.text(.5,.5,'No features met the candidate intersection',ha='center',transform=ax.transAxes)
    ax.set_title('Candidate effects; exploratory between-dataset contrast')
    save_figure(fig,folder,'top_feature_effect_sizes',cfg)
    view=evidence.sort_values('absolute_effect',ascending=False).head(cfg.TOP_DISPLAY_FEATURES)
    fields=['statistical_evidence','predictive_evidence','stable_across_resampling','consistent_direction','measurement_valid']
    fig,ax=plt.subplots(figsize=(10,7))
    ax.imshow(view[fields].to_numpy(dtype=float),vmin=0,vmax=1,aspect='auto',cmap='Blues')
    ax.set_yticks(range(len(view)),view.feature_id)
    ax.set_xticks(range(len(fields)),fields,rotation=30,ha='right')
    ax.set_title('Descriptive evidence thresholds (largest absolute effects)')
    save_figure(fig,folder,'feature_evidence_heatmap',cfg)
    counts=evidence.evidence_category.value_counts()
    fig,ax=plt.subplots(figsize=(9,5)); ax.barh(counts.index,counts.values)
    ax.set_xlabel('Connections'); ax.set_title('Statistical and predictive evidence overlap')
    save_figure(fig,folder,'statistical_predictive_overlap',cfg)


def report_stage(run,cfg):
    X,raw,p,f,y=load_data(run)
    figures=run/'figures'; figures.mkdir(exist_ok=True)
    tables=run/'tables'; tables.mkdir(exist_ok=True)
    supplementary=run/'supplementary'; supplementary.mkdir(exist_ok=True)
    st=pd.read_csv(run/'connection_statistics.csv')
    evidence=pd.read_csv(run/'feature_evidence_matrix.csv')
    candidates=pd.read_csv(run/'prioritized_connectivity_features.csv')
    pred=pd.read_csv(run/'model_predictions.csv'); pred=pred[pred.model==cfg.PRIMARY_MODEL]
    performance=pd.read_csv(run/'model_assessment_summary.csv')
    primary=performance[performance.model==cfg.PRIMARY_MODEL].iloc[0]
    permutation=pd.read_csv(run/'permutation_summary.csv').iloc[0]
    qc=pd.read_csv(run/'participant_roi_qc.csv')
    local=pd.read_csv(run/'participants.csv')
    identity=pd.read_csv(run/'participant_identity_audit.csv')
    cohort=p.merge(qc[['subject_id','timepoints','constant_columns','zero_columns']],on='subject_id',validate='one_to_one')
    cohort.groupby(['dataset','diagnosis']).agg(n=('subject_id','size'),age_available=('age','count'),
        age_mean=('age','mean'),mean_timepoints=('timepoints','mean')).reset_index().to_csv(tables/'table1_cohort.csv',index=False)
    pd.crosstab(p.dataset,p.sex).to_csv(tables/'table1_sex_counts.csv')
    st.sort_values('absolute_effect',ascending=False).head(cfg.TOP_DISPLAY_FEATURES).to_csv(tables/'table2_connectivity_differences.csv',index=False)
    candidates.to_csv(tables/'table3_candidate_connections.csv',index=False)
    performance.to_csv(tables/'table4_model_performance.csv',index=False)
    evidence[['feature_id','selection_frequency','training_selection_frequency','candidate_intersection','effect_direction_consistency']].to_csv(tables/'table5_stability_overlap.csv',index=False)
    pd.read_csv(run/'confounding_audit.csv').to_csv(tables/'table6_limitations.csv',index=False)
    pd.read_csv(run/'site_connectivity_summary.csv').to_csv(tables/'table6_site_characteristics.csv',index=False)
    for source in run.glob('*.csv'):
        shutil.copy2(source,supplementary/source.name)
    fig,ax=plt.subplots(figsize=(9,5))
    counts=[len(identity),int(identity.diagnosis.isin(['ASD','ADHD']).sum()),len(local),len(p)]
    ax.bar(['Manifest records','Eligible diagnosis','Local ROI available','ROI validated'],counts)
    for i,n in enumerate(counts): ax.text(i,n,str(n),ha='center',va='bottom')
    ax.set_ylabel('Records / participants'); ax.set_title('Local cohort processing flow (not public-release completeness)')
    save_figure(fig,figures,'figure1_cohort_flow',cfg)
    labels=sorted(set(f.roi_a)|set(f.roi_b)); indices={v:i for i,v in enumerate(labels)}
    matrix=np.full((len(labels),len(labels)),np.nan)
    for row in st.itertuples():
        i,j=indices[row.roi_a],indices[row.roi_b]; matrix[i,j]=matrix[j,i]=row.difference_z
    fig,ax=plt.subplots(figsize=(7,6)); extent=np.nanmax(np.abs(matrix)) or 1
    im=ax.imshow(matrix,cmap='coolwarm',vmin=-extent,vmax=extent)
    fig.colorbar(im,ax=ax,label='Mean Fisher-z difference: ASD minus ADHD')
    ax.set_xlabel('Verified ROI order'); ax.set_ylabel('Verified ROI order')
    save_figure(fig,figures,'figure2_connectivity_difference',cfg)
    fig,axes=plt.subplots(1,3,figsize=(13,4))
    for label,mask in [('ASD',y==1),('ADHD',y==0)]:
        axes[0].hist(raw[mask].mean(1),bins=20,alpha=.5,label=label)
    axes[0].legend(); axes[0].set_xlabel('Participant mean Pearson r')
    axes[1].hist(st.p_value.dropna(),bins=30); axes[1].set_xlabel('Welch p-value')
    axes[2].hist(st.cohens_d.dropna(),bins=30); axes[2].set_xlabel("Cohen's d")
    save_figure(fig,figures,'connectivity_distribution_audit',cfg)
    prioritization_figures(run,cfg)
    for original,target in [('top_feature_effect_sizes','figure3_candidate_effects'),('statistical_predictive_overlap','figure4_evidence_convergence')]:
        for ext in ('png','svg'): shutil.copy2(figures/f'{original}.{ext}',figures/f'{target}.{ext}')
    cm=np.array([[primary.true_negative,primary.false_positive],[primary.false_negative,primary.true_positive]])
    fig,ax=plt.subplots(); ax.imshow(cm,cmap='Blues')
    for (i,j),value in np.ndenumerate(cm): ax.text(j,i,str(int(value)),ha='center')
    ax.set_xticks([0,1],['ADHD','ASD']); ax.set_yticks([0,1],['ADHD','ASD'])
    ax.set_xlabel('Predicted label'); ax.set_ylabel('Recorded true label')
    save_figure(fig,figures,'figure5_confusion_matrix',cfg)
    fig,ax=plt.subplots()
    if pred.y_true.nunique()==2:
        false_positive,true_positive,_=roc_curve(pred.y_true,pred.score)
        ax.plot(false_positive,true_positive,label=f'OOF AUC = {primary.roc_auc:.3f}'); ax.legend()
    else: ax.text(.5,.5,'ROC undefined: one class',ha='center')
    ax.plot([0,1],[0,1],'--',color='gray'); ax.set_xlabel('False-positive rate'); ax.set_ylabel('True-positive rate')
    save_figure(fig,figures,'figure6_roc',cfg)
    stable=evidence.sort_values('selection_frequency',ascending=False).head(cfg.TOP_DISPLAY_FEATURES)
    fig,ax=plt.subplots(figsize=(9,6)); ax.barh(stable.feature_id,stable.selection_frequency); ax.set_xlim(0,1)
    ax.set_xlabel('Training-resample selection frequency'); ax.invert_yaxis()
    save_figure(fig,figures,'figure7_stability',cfg)
    null=pd.read_csv(run/'permutation_scores.csv')
    fig,ax=plt.subplots(); ax.hist(null.score.dropna(),bins=20)
    ax.axvline(primary.balanced_accuracy,color='red',label='Observed pooled OOF score'); ax.legend()
    ax.set_xlabel('Balanced accuracy'); ax.set_title('Exploratory global-label null; not diagnosis-specific inference')
    save_figure(fig,figures,'figure8_permutation',cfg)
    summary=dict(run_id=manifest(run)['run_id'],n_participants=len(p),diagnosis_counts=p.diagnosis.value_counts().to_dict(),
        n_rois=len(labels),n_features=len(f),n_fdr_significant=int(st.FDR_significant.sum()),
        n_candidates=len(candidates),primary_balanced_accuracy=float(primary.balanced_accuracy),
        prediction_coverage=len(pred)/len(p),permutations_completed=int(permutation.completed),limitation=LIMITATION)
    write_json(run/'report_summary.json',summary)
    pd.DataFrame([summary]).to_csv(run/'manuscript_results_data.csv',index=False)
    captions=[
        'Figure 1. Local manifest-to-validated-cohort counts. This is not a full public-release flow.',
        'Figure 2. Fisher-z group mean differences; verified ROI order, not invented anatomical labels. Source and diagnosis are coupled.',
        'Figure 3. Candidate intersection effects on Fisher z. Empty selection is reported explicitly; no validated biomarker claim.',
        'Figure 4. Counts meeting predefined statistical/predictive thresholds; not independent validation.',
        'Figure 5. Primary-model confusion counts from pooled held-out participant predictions.',
        'Figure 6. ROC calculated from the same primary held-out scores; exploratory cohort prediction.',
        'Figure 7. Selection frequencies across successful training resamples; descriptive internal repeatability.',
        'Figure 8. Observed pooled OOF balanced accuracy and global-label refitting null. Exchangeability across sources/sites is not established.'
    ]
    report=(f"# Validated local-cohort results\n\nRun: {summary['run_id']}\n\n"
        f"{len(p)} participants with {len(labels)} verified common ROIs yielded {len(f)} connections. "
        f"{summary['n_fdr_significant']} connections met BH q < {cfg.FDR_ALPHA}; {len(candidates)} met the predefined candidate intersection. "
        f"Primary pooled OOF balanced accuracy was {primary.balanced_accuracy:.6f}, with {len(pred)}/{len(p)} prediction coverage. "
        f"{int(permutation.completed)} of {cfg.N_PERMUTATIONS} permutation fits completed.\n\n{LIMITATION}\n\n"
        'No clinical, causal, site-independent or diagnosis-specific interpretation is supported. Pointwise Welch intervals are not simultaneous intervals; fold SD is not a confidence interval.\n\n'
        '## Figure captions\n\n'+'\n\n'.join(captions))
    (run/'final_report.md').write_text(report,encoding='utf-8')
