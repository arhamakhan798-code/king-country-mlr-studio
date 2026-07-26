# Multiple Linear Regression Dashboard - Implementation Plan

## Overview
Building a Next.js web app that loads King County house price data (CSV), trains a Multiple Linear Regression model in-browser using JavaScript, and displays predictions, model stats, and visualizations with a stunning modern design.

## Architecture
- **Framework**: Next.js 14 (App Router)
- **Styling**: Vanilla CSS + CSS Variables (glassmorphism, dark mode)
- **Charts**: Chart.js via react-chartjs-2
- **CSV Parsing**: PapaParse
- **Regression**: Custom JS implementation (least squares via matrix operations)
- **UI**: Multi-page dashboard with animated transitions

## Features
1. **Data Overview** - Stats cards, data table preview
2. **Model Training** - Feature selection, train/test split slider
3. **Results** - R², RMSE, MAE, coefficients table
4. **Visualizations** - Actual vs Predicted, Residuals, Feature importance
5. **Prediction Tool** - Input values and get live price prediction
