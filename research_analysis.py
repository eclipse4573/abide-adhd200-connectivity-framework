"""Checkpoint 2 statistics and predictive evidence, consuming checkpoint 1 only.

Full-cohort statistics/prioritization never enter held-out model fitting.
"""
import warnings
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
from sklearn.base import clone
from sklearn.model_selection import StratifiedKFold
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, roc_auc_score

LIMITATION = 'Exploratory ABIDE-I ASD versus ADHD-200 ADHD; diagnosis and dataset are coupled. No diagnosis-specific, clinical or independent-site validation.'


def load_data(run):
    p = pd.read_csv(run / 'participants_processed.csv')
    f = pd.read_csv(run / 'feature_names.csv')
    X = np.load(run / 'connectivity_fisher_z.npy', allow_pickle=False)
    r = np.load(run / 'connectivity.npy', allow_pickle=False)
    if X.shape != (len(p),len(f)) or r.shape != X.shape or not np.isfinite(X).all() or not np.isfinite(r).all():
        raise ValueError('Participant/feature alignment or finite-data contract failed')
    if p.subject_id.duplicated().any() or f.feature_id.duplicated().any():
        raise ValueError('Duplicate participant/feature; repeated scans need an explicit participant-aware design')
    if set(p.diagnosis) != {'ASD','ADHD'}:
        raise ValueError('Strict two-class diagnosis contract failed')
    if not ((p.dataset == 'ABIDE_I') == (p.diagnosis == 'ASD')).all():
        raise ValueError('Unexpected source/diagnosis mapping')
    return X, r, p, f, (p.diagnosis == 'ASD').astype(int).to_numpy()


def connection_statistics(X, raw, y, features, cfg):
    a, b = X[y == 1], X[y == 0]
    if min(len(a),len(b)) < 2:
        raise ValueError('Welch inference requires at least two participants per group')
    ma, mb = a.mean(0), b.mean(0)
    va, vb = a.var(0, ddof=1), b.var(0, ddof=1)
    diff = ma-mb
    se2 = va/len(a)+vb/len(b)
    valid = se2 > 0
    t = np.full(X.shape[1], np.nan); df = t.copy(); pv = t.copy(); ci = t.copy(); effect = t.copy()
    t[valid] = diff[valid]/np.sqrt(se2[valid])
    df[valid] = se2[valid]**2/((va[valid]/len(a))**2/(len(a)-1)+(vb[valid]/len(b))**2/(len(b)-1))
    pv[valid] = 2*stats.t.sf(np.abs(t[valid]),df[valid])
    ci[valid] = stats.t.ppf((1+cfg.CI_LEVEL)/2,df[valid])*np.sqrt(se2[valid])
    pooled = np.sqrt(((len(a)-1)*va+(len(b)-1)*vb)/(len(a)+len(b)-2))
    np.divide(diff,pooled,out=effect,where=pooled>0)
    q = multipletests(np.where(np.isfinite(pv),pv,1),method='fdr_bh')[1]
    out = features.copy()
    values = dict(n_ASD=len(a), n_ADHD=len(b), ASD_mean_z=ma, ADHD_mean_z=mb,
        ASD_sd_z=np.sqrt(va), ADHD_sd_z=np.sqrt(vb), difference_z=diff,
        ASD_mean_r=raw[y==1].mean(0), ADHD_mean_r=raw[y==0].mean(0),
        ASD_sd_r=raw[y==1].std(0,ddof=1), ADHD_sd_r=raw[y==0].std(0,ddof=1),
        effect_direction=np.where(diff>0,'ASD_higher',np.where(diff<0,'ADHD_higher','equal')),
        welch_t=t, welch_df=df, p_value=pv, cohens_d=effect, absolute_effect=np.abs(effect),
        difference_z_ci_low=diff-ci, difference_z_ci_high=diff+ci,
        FDR_q_value=q, FDR_significant=valid & (q<cfg.FDR_ALPHA),
        test_status=np.where(valid,'defined','undefined_zero_variance'), analysis_scale='Fisher_z')
    for k,v in values.items(): out[k]=v
    return out


def statistics_stage(run,cfg):
    X,raw,p,f,y=load_data(run)
    out=connection_statistics(X,raw,y,f,cfg)
    out.to_csv(run/'connection_statistics.csv',index=False)
    out.to_csv(run/'all_connectivity_statistics.csv',index=False)
    out[out.FDR_significant].to_csv(run/'fdr_significant_connections.csv',index=False)
    out.sort_values('absolute_effect',ascending=False).head(cfg.TOP_DISPLAY_FEATURES).to_csv(run/'top_effect_size_connections.csv',index=False)
    pd.DataFrame([dict(n_features=len(out),n_fdr_significant=int(out.FDR_significant.sum()),
        n_nominal_significant=int((out.p_value<cfg.FDR_ALPHA).sum()),n_undefined=int((out.test_status!='defined').sum()),
        scale='Fisher_z', confidence_interval='Welch mean difference; pointwise, not simultaneous',limitation=LIMITATION)]).to_csv(run/'statistical_summary.csv',index=False)
    site=p[['dataset','site','diagnosis']].copy()
    site['mean_connectivity_r']=raw.mean(1)
    site['age']=pd.to_numeric(p.age,errors='coerce')
    site.groupby(['dataset','site','diagnosis']).agg(n=('diagnosis','size'),mean_r=('mean_connectivity_r','mean'),
        sd_r=('mean_connectivity_r','std'),age_n=('age','count'),age_mean=('age','mean')).reset_index().to_csv(run/'site_connectivity_summary.csv',index=False)
    pd.crosstab(p.dataset,p.diagnosis).to_csv(run/'dataset_diagnosis_table.csv')
    pd.crosstab(p.site,p.diagnosis).to_csv(run/'site_diagnosis_table.csv')
    pd.DataFrame([dict(diagnosis_dataset_perfectly_coupled=True, site_independence_identifiable=False,
        demographic_adjustment='not performed', harmonization='not performed',limitation=LIMITATION)]).to_csv(run/'confounding_audit.csv',index=False)


def make_pipeline(cfg,n_features,model='Logistic Regression'):
    if model=='Logistic Regression':
        estimator=LogisticRegression(C=cfg.LR_C,max_iter=cfg.LR_MAX_ITER,solver='liblinear',class_weight='balanced',random_state=cfg.RANDOM_STATE)
    elif model=='Linear SVM':
        estimator=SVC(C=cfg.LR_C,kernel='linear',probability=True,class_weight='balanced',random_state=cfg.RANDOM_STATE)
    elif model=='Random Forest':
        estimator=RandomForestClassifier(n_estimators=cfg.RF_TREES,class_weight='balanced',random_state=cfg.RANDOM_STATE,n_jobs=-1)
    else:
        raise ValueError(f'Unknown model: {model}')
    return Pipeline([('impute',SimpleImputer(strategy='median',keep_empty_features=True)),
        ('scale',StandardScaler()),('select',SelectKBest(f_classif,k=min(cfg.TOP_K_FEATURES,n_features))),('model',estimator)])


def metrics(y,pred,score):
    tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    ratio=lambda n,d: float(n/d) if d else np.nan
    sensitivity=ratio(tp,tp+fn); specificity=ratio(tn,tn+fp)
    return dict(n_test=len(y),accuracy=ratio(tp+tn,len(y)),balanced_accuracy=(sensitivity+specificity)/2,
        sensitivity=sensitivity,recall=sensitivity,specificity=specificity,precision=ratio(tp,tp+fp),
        f1=ratio(2*tp,2*tp+fp+fn),roc_auc=roc_auc_score(y,score) if len(np.unique(y))==2 else np.nan,
        true_positive=int(tp),true_negative=int(tn),false_positive=int(fp),false_negative=int(fn),
        positive_support=int(tp+fn),negative_support=int(tn+fp))


def splits(y,cfg,seed=None):
    n=min(cfg.CV_FOLDS,int(np.bincount(y,minlength=2).min()))
    if n<2: raise ValueError('Insufficient class support for stratified cross-validation')
    return list(StratifiedKFold(n_splits=n,shuffle=True,random_state=cfg.RANDOM_STATE if seed is None else seed).split(np.zeros(len(y)),y))


def evaluate_cv(X,y,ids,cfg,model=None,seed=None,collect=True):
    if len(set(ids))!=len(ids):
        raise ValueError('Repeated participant IDs: do not split repeated scans independently')
    predictions=[]; selected=[]; folds=[]; audit=[]
    model=model or cfg.PRIMARY_MODEL
    for fold,(train,test) in enumerate(splits(y,cfg,seed)):
        if set(ids[train]) & set(ids[test]): raise ValueError('Participant leakage')
        pipe=make_pipeline(cfg,X.shape[1],model)
        pipe.fit(X[train],y[train])
        pred=pipe.predict(X[test]); score=pipe.predict_proba(X[test])[:,1]
        predictions.extend(dict(subject_id=ids[i],fold=fold,model=model,y_true=int(y[i]),y_pred=int(pr),score=float(sc)) for i,pr,sc in zip(test,pred,score))
        folds.append(dict(fold=fold,model=model,n_train=len(train),**metrics(y[test],pred,score)))
        audit.append(dict(fold=fold,model=model,n_train=len(train),n_test=len(test),train_positive=int(y[train].sum()),
            test_positive=int(y[test].sum()),participant_overlap=0,selection_scope='training_only',effective_folds=len(splits(y,cfg,seed))))
        if collect:
            idx=pipe.named_steps['select'].get_support(indices=True)
            fitted=pipe.named_steps['model']
            weights=fitted.coef_[0] if hasattr(fitted,'coef_') else fitted.feature_importances_
            delta=X[train][y[train]==1].mean(0)-X[train][y[train]==0].mean(0)
            selected.extend(dict(fold=fold,model=model,feature_index=int(i),coefficient=float(w),
                weight_kind='coefficient' if hasattr(fitted,'coef_') else 'importance',effect_sign=int(np.sign(delta[i]))) for i,w in zip(idx,weights))
    pred=pd.DataFrame(predictions)
    if len(pred)!=len(y) or pred.subject_id.duplicated().any(): raise ValueError('Incomplete OOF prediction coverage')
    return pred,pd.DataFrame(folds),pd.DataFrame(selected),pd.DataFrame(audit)


def ml_stage(run,cfg):
    X,raw,p,f,y=load_data(run)
    predictions=[]; folds=[]; selected=[]; audits=[]
    for name in (cfg.PRIMARY_MODEL,*cfg.SECONDARY_MODELS):
        a,b,c,d=evaluate_cv(X,y,p.subject_id.to_numpy(),cfg,name)
        predictions.append(a); folds.append(b); selected.append(c); audits.append(d)
    pred=pd.concat(predictions,ignore_index=True).merge(p[['subject_id','site','dataset']],on='subject_id',validate='many_to_one')
    pred.to_csv(run/'model_predictions.csv',index=False)
    pd.concat(folds).to_csv(run/'cross_validation_results.csv',index=False)
    pd.concat(selected).merge(f,on='feature_index',validate='many_to_one').to_csv(run/'selected_features_by_fold.csv',index=False)
    pd.concat(audits).to_csv(run/'validation_audit.csv',index=False)
    assessment_from_predictions(run,cfg)


def assessment_from_predictions(run,cfg):
    _,_,p,_,y=load_data(run)
    pred=pd.read_csv(run/'model_predictions.csv')
    summaries=[]; coverage=[]; confusion=[]; foldrows=[]; errors=[]
    for model,g in pred.groupby('model'):
        if g.subject_id.duplicated().any() or set(g.subject_id)!=set(p.subject_id): raise ValueError('Prediction identity/coverage failure')
        aligned=g.set_index('subject_id').loc[p.subject_id]
        if not np.array_equal(aligned.y_true,y): raise ValueError('Prediction labels disagree with cohort')
        if not g.y_pred.isin([0,1]).all() or not np.isfinite(g.score).all(): raise ValueError('Invalid predictions')
        m=metrics(g.y_true,g.y_pred,g.score)
        summaries.append(dict(model=model,aggregation='pooled_participants',**m))
        coverage.append(dict(model=model,eligible=len(p),predicted=len(g),coverage=len(g)/len(p)))
        for true,label in ((0,'ADHD'),(1,'ASD')):
            subset=g[g.y_true==true]
            errors.append(dict(model=model,recorded_class=label,n=len(subset),errors=int((subset.y_pred!=true).sum())))
        for fold,part in g.groupby('fold'):
            foldrows.append(dict(model=model,fold=fold,**metrics(part.y_true,part.y_pred,part.score)))
        confusion.append(dict(model=model,**{k:v for k,v in m.items() if k.startswith(('true_','false_'))}))
    summary=pd.DataFrame(summaries)
    foldtable=pd.DataFrame(foldrows)
    summary.to_csv(run/'model_comparison.csv',index=False)
    summary.to_csv(run/'model_assessment_summary.csv',index=False)
    foldtable.to_csv(run/'model_assessment.csv',index=False)
    foldtable.groupby('model').agg(mean_fold_balanced_accuracy=('balanced_accuracy','mean'),
        sd_fold_balanced_accuracy=('balanced_accuracy','std'),fold_count=('fold','size')).reset_index().to_csv(run/'fold_summary.csv',index=False)
    pd.DataFrame(coverage).to_csv(run/'prediction_coverage.csv',index=False)
    pd.DataFrame(confusion).to_csv(run/'confusion_matrix.csv',index=False)
    pd.DataFrame(errors).to_csv(run/'class_specific_errors.csv',index=False)


def empirical_p(observed,scores):
    if not np.isfinite(observed) or not len(scores): return np.nan
    return (1+np.sum(np.asarray(scores)>=observed))/(1+len(scores))


def stability_stage(run,cfg):
    X,raw,p,f,y=load_data(run)
    ids=p.subject_id.to_numpy()
    records=[]; iterations=[]
    for iteration in range(cfg.N_STABILITY_RUNS):
        try:
            # A reproducible stratified training set from each new CV partition.
            train,_=splits(y,cfg,cfg.RANDOM_STATE+iteration+1)[0]
            pipe=make_pipeline(cfg,X.shape[1])
            pipe.fit(X[train],y[train])
            idx=pipe.named_steps['select'].get_support(indices=True)
            coef=pipe.named_steps['model'].coef_[0]
            diff=X[train][y[train]==1].mean(0)-X[train][y[train]==0].mean(0)
            records.extend(dict(iteration=iteration,feature_index=int(i),coefficient=float(w),effect_sign=int(np.sign(diff[i]))) for i,w in zip(idx,coef))
            iterations.append(dict(iteration=iteration,status='complete',reason=''))
        except Exception as exc:
            iterations.append(dict(iteration=iteration,status='failed',reason=str(exc)))
    detail=pd.DataFrame(records,columns=['iteration','feature_index','coefficient','effect_sign'])
    detail.to_csv(run/'stability_selected_features.csv',index=False)
    pd.DataFrame(iterations).to_csv(run/'stability_iterations.csv',index=False)
    successful=sum(r['status']=='complete' for r in iterations)
    if not successful: raise ValueError('No successful stability iterations')
    rows=[]
    for i in range(len(f)):
        g=detail[detail.feature_index==i]
        consistency=lambda values: max(int((values>0).sum()),int((values<0).sum()))/len(values) if len(values) else np.nan
        rows.append(dict(feature_index=i,selection_count=len(g),selection_frequency=len(g)/successful,
            valid_iterations=successful,coefficient_mean=g.coefficient.mean(),
            coefficient_direction_consistency=consistency(g.coefficient),effect_direction_consistency=consistency(g.effect_sign)))
    f.merge(pd.DataFrame(rows),on='feature_index',validate='one_to_one').to_csv(run/'feature_stability.csv',index=False)
    pd.DataFrame([dict(requested=cfg.N_STABILITY_RUNS,completed=successful,failed=cfg.N_STABILITY_RUNS-successful)]).to_csv(run/'stability_summary.csv',index=False)
    base=pd.read_csv(run/'model_predictions.csv')
    base=base[base.model==cfg.PRIMARY_MODEL]
    observed=metrics(base.y_true,base.y_pred,base.score)['balanced_accuracy']
    rng=np.random.default_rng(cfg.RANDOM_STATE)
    scores=[]
    for iteration in range(cfg.N_PERMUTATIONS):
        try:
            shuffled=rng.permutation(y)
            pred,_,_,_=evaluate_cv(X,shuffled,ids,cfg,collect=False)
            score=metrics(pred.y_true,pred.y_pred,pred.score)['balanced_accuracy']
            scores.append(dict(iteration=iteration,score=score,status='complete',reason=''))
        except Exception as exc:
            scores.append(dict(iteration=iteration,score=np.nan,status='failed',reason=str(exc)))
    table=pd.DataFrame(scores,columns=['iteration','score','status','reason'])
    table.to_csv(run/'permutation_scores.csv',index=False)
    valid=table.loc[table.status=='complete','score'].to_numpy(float)
    complete=len(valid)==cfg.N_PERMUTATIONS and len(valid)>0
    pd.DataFrame([dict(observed_balanced_accuracy=observed,empirical_p_value=empirical_p(observed,valid) if complete else np.nan,
        null_mean=float(valid.mean()) if len(valid) else np.nan,null_std=float(valid.std()) if len(valid) else np.nan,
        requested=cfg.N_PERMUTATIONS,completed=len(valid),failed=cfg.N_PERMUTATIONS-len(valid),
        interpretation='Exploratory global-label null; exchangeability across sites not established; not diagnosis-specific inference',
        inferential_claim_supported=False)]).to_csv(run/'permutation_summary.csv',index=False)


def prioritization_stage(run,cfg):
    X,raw,p,f,y=load_data(run)
    st=pd.read_csv(run/'connection_statistics.csv')
    stability=pd.read_csv(run/'feature_stability.csv')
    quality=pd.read_csv(run/'feature_quality.csv')
    selected=pd.read_csv(run/'selected_features_by_fold.csv')
    selected=selected[selected.model==cfg.PRIMARY_MODEL]
    folds=pd.read_csv(run/'validation_audit.csv')
    nfolds=folds[folds.model==cfg.PRIMARY_MODEL].fold.nunique()
    predictive=selected.groupby('feature_id').agg(training_selection_count=('fold','nunique'),
        training_coefficient_mean=('coefficient','mean')).reset_index()
    out=st.merge(stability.drop(columns=[c for c in f.columns if c!='feature_id']),on='feature_id',validate='one_to_one')
    out=out.merge(quality[['feature_id','measurement_valid','data_coverage','provenance_flag']],on='feature_id',validate='one_to_one')
    out=out.merge(predictive,on='feature_id',how='left',validate='one_to_one')
    if len(out)!=len(f) or set(out.feature_id)!=set(f.feature_id): raise ValueError('Incomplete evidence join')
    out['training_selection_count']=out.training_selection_count.fillna(0).astype(int)
    out['training_selection_frequency']=out.training_selection_count/nfolds
    out['statistical_evidence']=out.FDR_significant
    out['predictive_evidence']=out.training_selection_frequency>=cfg.FOLD_SELECTION_THRESHOLD
    out['stable_across_resampling']=out.selection_frequency>=cfg.STABILITY_THRESHOLD
    out['consistent_direction']=out.effect_direction_consistency>=cfg.DIRECTION_THRESHOLD
    out['candidate_intersection']=out.statistical_evidence & out.predictive_evidence & out.consistent_direction & out.measurement_valid
    out['stable_candidate']=out.candidate_intersection & out.stable_across_resampling
    out['evidence_category']=np.select([out.statistical_evidence & out.predictive_evidence,out.statistical_evidence,out.predictive_evidence],
        ['Both statistical and predictive evidence','Statistical evidence only','Predictive evidence only'],default='Neither threshold met')
    means=pd.DataFrame(X).groupby(p.site.to_numpy()).mean()
    out['site_mean_z_range']=means.max().to_numpy()-means.min().to_numpy()
    out['site_sensitivity_interpretation']='Descriptive range only; one-class source-qualified sites; source difference aliases diagnosis'
    out['measurement_or_provenance_limit']='Verified retained measurements; preprocessing/source confounding remains'
    out.to_csv(run/'feature_evidence_matrix.csv',index=False)
    out[out.candidate_intersection].sort_values(['FDR_q_value','absolute_effect'],ascending=[True,False]).to_csv(run/'prioritized_connectivity_features.csv',index=False)
    out[['feature_id','statistical_evidence','predictive_evidence','stable_across_resampling','candidate_intersection','stable_candidate']].to_csv(run/'statistical_ml_overlap.csv',index=False)
    out[['feature_id','effect_direction','effect_direction_consistency','coefficient_direction_consistency','consistent_direction']].to_csv(run/'feature_direction_consistency.csv',index=False)
    pd.DataFrame([dict(n_features=len(out),n_candidates=int(out.candidate_intersection.sum()),n_stable_candidates=int(out.stable_candidate.sum()),
        statistical_threshold=cfg.FDR_ALPHA,fold_selection_threshold=cfg.FOLD_SELECTION_THRESHOLD,
        stability_threshold=cfg.STABILITY_THRESHOLD,direction_threshold=cfg.DIRECTION_THRESHOLD,limitation=LIMITATION)]).to_csv(run/'feature_prioritization_summary.csv',index=False)
