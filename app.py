from flask import Flask, jsonify, request, render_template
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import os

app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0

DATA_PATH = os.path.join(os.path.dirname(__file__), 'data.csv')

NUMERIC_FEATURES = [
    'bedrooms', 'bathrooms', 'sqft_living', 'sqft_lot',
    'floors', 'waterfront', 'view', 'condition',
    'sqft_above', 'sqft_basement', 'yr_built', 'yr_renovated'
]

TARGET = 'price'

# Sensible Defaults & HTML5 Field Metadata
FEATURE_METADATA = {
    'bedrooms': {'type': 'number', 'default': 3, 'min': 1, 'max': 15, 'step': 1, 'label': 'Bedrooms', 'help': 'Total count of bedrooms'},
    'bathrooms': {'type': 'number', 'default': 2.0, 'min': 1, 'max': 10, 'step': 0.25, 'label': 'Bathrooms', 'help': 'Full / half bathrooms'},
    'sqft_living': {'type': 'number', 'default': 2000, 'min': 200, 'max': 15000, 'step': 10, 'label': 'Living Area (sq ft)', 'help': 'Total interior living space'},
    'sqft_lot': {'type': 'number', 'default': 7500, 'min': 500, 'max': 500000, 'step': 50, 'label': 'Lot Size (sq ft)', 'help': 'Total land lot area'},
    'floors': {'type': 'number', 'default': 1.0, 'min': 1, 'max': 4, 'step': 0.5, 'label': 'Floors / Stories', 'help': 'Number of stories'},
    'waterfront': {
        'type': 'select', 'default': 0, 'label': 'Waterfront Property', 'help': 'Direct water view/access',
        'options': [{'value': 0, 'label': 'No (Standard)'}, {'value': 1, 'label': 'Yes (Waterfront)'}]
    },
    'view': {
        'type': 'select', 'default': 0, 'label': 'View Quality', 'help': 'Overall scenery rating',
        'options': [
            {'value': 0, 'label': '0 - None'},
            {'value': 1, 'label': '1 - Fair'},
            {'value': 2, 'label': '2 - Average'},
            {'value': 3, 'label': '3 - Good'},
            {'value': 4, 'label': '4 - Excellent'}
        ]
    },
    'condition': {
        'type': 'select', 'default': 3, 'label': 'Condition Rating', 'help': 'Overall structural state',
        'options': [
            {'value': 1, 'label': '1 - Poor'},
            {'value': 2, 'label': '2 - Fair'},
            {'value': 3, 'label': '3 - Average'},
            {'value': 4, 'label': '4 - Good'},
            {'value': 5, 'label': '5 - Very Good'}
        ]
    },
    'sqft_above': {'type': 'number', 'default': 1800, 'min': 200, 'max': 12000, 'step': 10, 'label': 'Above Ground (sq ft)', 'help': 'Living space above grade'},
    'sqft_basement': {'type': 'number', 'default': 0, 'min': 0, 'max': 6000, 'step': 10, 'label': 'Basement (sq ft)', 'help': 'Basement living space'},
    'yr_built': {'type': 'number', 'default': 1995, 'min': 1800, 'max': 2026, 'step': 1, 'label': 'Year Built', 'help': 'Year construction completed'},
    'yr_renovated': {'type': 'number', 'default': 0, 'min': 0, 'max': 2026, 'step': 1, 'label': 'Year Renovated', 'help': '0 = Never Renovated'}
}

def load_data():
    df = pd.read_csv(DATA_PATH)
    df = df[NUMERIC_FEATURES + [TARGET]].dropna()
    upper = df[TARGET].quantile(0.995)
    df = df[df[TARGET] <= upper]
    return df

@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '-1'
    return response

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/overview')
def overview():
    df = load_data()
    stats = {}
    for col in NUMERIC_FEATURES + [TARGET]:
        stats[col] = {
            'mean': round(float(df[col].mean()), 2),
            'std': round(float(df[col].std()), 2),
            'min': round(float(df[col].min()), 2),
            'max': round(float(df[col].max()), 2),
            'median': round(float(df[col].median()), 2),
        }
    
    corr = df.corr()[TARGET].drop(TARGET).sort_values(ascending=False)
    correlation = {k: round(float(v), 4) for k, v in corr.items()}
    
    return jsonify({
        'total_rows': len(df),
        'features': NUMERIC_FEATURES,
        'feature_metadata': FEATURE_METADATA,
        'target': TARGET,
        'stats': stats,
        'correlation': correlation,
        'price_distribution': df[TARGET].tolist()[:2000],
        'sample': df.head(10).to_dict(orient='records'),
    })

@app.route('/api/train', methods=['POST'])
def train():
    body = request.json or {}
    selected_features = body.get('features', [])
    if not selected_features:
        selected_features = NUMERIC_FEATURES

    test_size = float(body.get('test_size', 0.2))
    random_state = int(body.get('random_state', 42))

    df = load_data()
    X = df[selected_features].values
    y = df[TARGET].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )

    model = LinearRegression()
    model.fit(X_train, y_train)

    y_pred_train = model.predict(X_train)
    y_pred_test = model.predict(X_test)

    r2_train = r2_score(y_train, y_pred_train)
    r2_test = r2_score(y_test, y_pred_test)
    rmse_train = np.sqrt(mean_squared_error(y_train, y_pred_train))
    rmse_test = np.sqrt(mean_squared_error(y_test, y_pred_test))
    mae_test = mean_absolute_error(y_test, y_pred_test)

    residuals = (y_test - y_pred_test).tolist()

    sample_idx = np.random.choice(len(y_test), min(500, len(y_test)), replace=False)
    actual_sample = y_test[sample_idx].tolist()
    pred_sample = y_pred_test[sample_idx].tolist()

    coefficients = [
        {
            'feature': feat,
            'coefficient': round(float(c), 4),
            'abs_coeff': abs(float(c))
        }
        for feat, c in zip(selected_features, model.coef_)
    ]
    coefficients.sort(key=lambda x: x['abs_coeff'], reverse=True)

    return jsonify({
        'metrics': {
            'r2_train': round(r2_train, 4),
            'r2_test': round(r2_test, 4),
            'rmse_train': round(rmse_train, 2),
            'rmse_test': round(rmse_test, 2),
            'mae_test': round(mae_test, 2),
            'intercept': round(float(model.intercept_), 2),
        },
        'coefficients': coefficients,
        'scatter': {
            'actual': actual_sample,
            'predicted': pred_sample,
        },
        'residuals': residuals[:800],
        'train_size': len(X_train),
        'test_size': len(X_test),
        'selected_features': selected_features,
    })

@app.route('/api/predict', methods=['POST'])
def predict():
    body = request.json or {}
    selected_features = body.get('features', NUMERIC_FEATURES)
    if not selected_features:
        selected_features = NUMERIC_FEATURES

    input_values = body.get('values', {})

    df = load_data()
    X = df[selected_features].values
    y = df[TARGET].values

    model = LinearRegression()
    model.fit(X, y)

    row = np.array([[float(input_values.get(f, FEATURE_METADATA.get(f, {}).get('default', df[f].median()))) for f in selected_features]])
    prediction = float(model.predict(row)[0])

    return jsonify({
        'prediction': round(prediction, 2),
        'feature_metadata': FEATURE_METADATA,
    })

@app.route('/api/feature_stats')
def feature_stats():
    df = load_data()
    stats = {}
    for f in NUMERIC_FEATURES:
        meta = FEATURE_METADATA.get(f, {})
        stats[f] = {
            'mean': round(float(df[f].mean()), 2),
            'median': round(float(df[f].median()), 2),
            'min': meta.get('min', round(float(df[f].min()), 2)),
            'max': meta.get('max', round(float(df[f].max()), 2)),
            'default': meta.get('default', round(float(df[f].median()), 2)),
            'type': meta.get('type', 'number'),
            'step': meta.get('step', 1),
            'label': meta.get('label', f),
            'options': meta.get('options', [])
        }
    return jsonify({'feature_stats': stats, 'features': NUMERIC_FEATURES, 'feature_metadata': FEATURE_METADATA})

if __name__ == '__main__':
    app.run(debug=False, host='127.0.0.1', port=5000)
