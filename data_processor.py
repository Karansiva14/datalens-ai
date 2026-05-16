import pandas as pd
import numpy as np


def load_data(uploaded_file) -> pd.DataFrame:
    """Load and clean a CSV file uploaded via Streamlit."""
    df = pd.read_csv(uploaded_file)
    # Strip whitespace from column names
    df.columns = df.columns.str.strip()
    # Try to parse date-like columns automatically
    for col in df.columns:
        if df[col].dtype == object:
            try:
                parsed = pd.to_datetime(df[col], infer_datetime_format=True)
                df[col] = parsed
            except Exception:
                pass
    return df


def get_column_info(df: pd.DataFrame) -> dict:
    """Classify columns and return a structured metadata dict."""
    col_types = {}
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            col_types[col] = "numeric"
        elif pd.api.types.is_datetime64_any_dtype(df[col]):
            col_types[col] = "datetime"
        else:
            col_types[col] = "categorical"

    numeric_cols = [c for c, t in col_types.items() if t == "numeric"]
    categorical_cols = [c for c, t in col_types.items() if t == "categorical"]
    datetime_cols = [c for c, t in col_types.items() if t == "datetime"]

    return {
        "columns": col_types,
        "numeric_cols": len(numeric_cols),
        "categorical_cols": len(categorical_cols),
        "datetime_cols": len(datetime_cols),
        "numeric_names": numeric_cols,
        "categorical_names": categorical_cols,
        "datetime_names": datetime_cols,
        "all_cols": list(df.columns),
    }


def get_summary_stats(df: pd.DataFrame) -> dict:
    """Return lightweight summary statistics for the LLM context."""
    numeric_df = df.select_dtypes(include=[np.number])
    stats = {}
    for col in numeric_df.columns:
        stats[col] = {
            "min": round(float(numeric_df[col].min()), 4),
            "max": round(float(numeric_df[col].max()), 4),
            "mean": round(float(numeric_df[col].mean()), 4),
            "std": round(float(numeric_df[col].std()), 4),
            "null_pct": round(df[col].isnull().mean() * 100, 2),
        }

    cat_stats = {}
    for col in df.select_dtypes(include=["object", "category"]).columns:
        vc = df[col].value_counts()
        cat_stats[col] = {
            "unique": int(df[col].nunique()),
            "top_5": vc.head(5).to_dict(),
        }

    return {"numeric": stats, "categorical": cat_stats, "shape": df.shape}
