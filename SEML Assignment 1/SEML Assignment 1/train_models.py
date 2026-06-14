import pandas as pd, numpy as np, warnings, json
warnings.filterwarnings('ignore')
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OrdinalEncoder
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, f1_score, classification_report, confusion_matrix
import xgboost as xgb
import joblib, os

BASE = '/sessions/trusting-confident-gauss/mnt/SEML Assignment 1'

client = pd.read_csv(f'{BASE}/telecom/Client.csv')
record = pd.read_csv(f'{BASE}/telecom/Record.csv')
df = pd.merge(client, record, on='Customer_ID', how='inner')
print('Merged:', df.shape)

null_pct = df.isnull().sum() / len(df)
drop_cols = ['Customer_ID'] + null_pct[null_pct > 0.40].index.tolist()
print('Dropping:', [c for c in drop_cols if c != 'Customer_ID'])
df = df.drop(columns=drop_cols)

X = df.drop(columns=['churn'])
y = df['churn']
cat_cols = X.select_dtypes(include='object').columns.tolist()
num_cols = X.select_dtypes(exclude='object').columns.tolist()
print(f'Features: {len(num_cols)} numeric, {len(cat_cols)} categorical, churn_rate={y.mean()*100:.2f}%')

X_train, X_temp, y_train, y_temp = train_test_split(X, y, test_size=0.30, stratify=y, random_state=42)
X_val, X_test, y_val, y_test = train_test_split(X_temp, y_temp, test_size=0.50, stratify=y_temp, random_state=42)
print(f'Split -> Train:{len(X_train)} Val:{len(X_val)} Test:{len(X_test)}')

num_pipe = Pipeline([('imputer', SimpleImputer(strategy='median')), ('scaler', StandardScaler())])
cat_pipe = Pipeline([
    ('imputer', SimpleImputer(strategy='most_frequent')),
    ('encoder', OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1))
])
preprocessor = ColumnTransformer([('num', num_pipe, num_cols), ('cat', cat_pipe, cat_cols)])

models = {
    'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
    'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1),
    'XGBoost': xgb.XGBClassifier(n_estimators=100, random_state=42, eval_metric='logloss', verbosity=0)
}

results = {}
pipes = {}
for name, clf in models.items():
    pipe = Pipeline([('preprocessor', preprocessor), ('classifier', clf)])
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)
    y_prob = pipe.predict_proba(X_test)[:,1]
    auc = roc_auc_score(y_test, y_prob)
    f1 = f1_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred).tolist()
    results[name] = {'auc': round(auc,4), 'f1': round(f1,4), 'cm': cm}
    pipes[name] = pipe
    print(f'{name}: AUC={auc:.4f}  F1={f1:.4f}')

best_name = max(results, key=lambda k: results[k]['auc'])
print(f'\nBest: {best_name}  {results[best_name]}')
print(classification_report(y_test, pipes[best_name].predict(X_test)))

# Feature importance from RF
rf_pipe = pipes['Random Forest']
feat_names = num_cols + cat_cols
importances = rf_pipe.named_steps['classifier'].feature_importances_
top10 = sorted(zip(feat_names, importances), key=lambda x: x[1], reverse=True)[:10]
print('Top 10 features (RF):')
for fn, imp in top10:
    print(f'  {fn}: {imp:.4f}')

out = {'results': results, 'best': best_name, 'num_cols': num_cols, 'cat_cols': cat_cols,
       'churn_rate': float(y.mean()), 'top10_features': [(f, round(float(i),4)) for f,i in top10],
       'shapes': {'train': len(X_train), 'val': len(X_val), 'test': len(X_test)}}
with open(f'{BASE}/results.json', 'w') as f:
    json.dump(out, f, indent=2)
joblib.dump(pipes[best_name], f'{BASE}/best_model.pkl')
print('Done. results.json and best_model.pkl saved.')
