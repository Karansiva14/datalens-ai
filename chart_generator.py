import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

DARK_TEMPLATE = "plotly_dark"
ACCENT = "#00f5a0"
SECONDARY = "#00d9f5"

COLOR_SCALE = [
    [0.0, "#0d0d0d"],
    [0.3, "#00a87a"],
    [0.7, "#00d9f5"],
    [1.0, "#ffffff"],
]


def _base_layout(title: str) -> dict:
    return dict(
        template=DARK_TEMPLATE,
        title=dict(text=title, font=dict(color="#e0e0e0", size=16)),
        paper_bgcolor="#111",
        plot_bgcolor="#111",
        font=dict(color="#aaa"),
        margin=dict(l=40, r=20, t=50, b=40),
    )


def generate_chart(df: pd.DataFrame, spec: dict):
    """
    Generate a Plotly figure from a chart spec dict.
    spec keys: chart_type, x (optional), y (optional), title (optional)
    """
    if not spec or not spec.get("chart_type"):
        return None

    chart_type = spec.get("chart_type", "bar").lower()
    x_col = spec.get("x")
    y_col = spec.get("y")
    title = spec.get("title", chart_type.capitalize() + " Chart")

    # Validate columns
    if x_col and x_col not in df.columns:
        x_col = df.columns[0]
    if y_col and y_col not in df.columns:
        numeric = df.select_dtypes(include="number").columns
        y_col = numeric[0] if len(numeric) > 0 else None

    try:
        if chart_type == "bar":
            if x_col and y_col:
                # Aggregate if too many unique x values
                if df[x_col].nunique() > 30:
                    plot_df = df.groupby(x_col)[y_col].mean().reset_index().sort_values(y_col, ascending=False).head(20)
                else:
                    plot_df = df
                fig = px.bar(plot_df, x=x_col, y=y_col, title=title,
                             color_discrete_sequence=[ACCENT])
            else:
                fig = px.bar(df[x_col].value_counts().head(20).reset_index(),
                             x="index", y=x_col, title=title,
                             color_discrete_sequence=[ACCENT])

        elif chart_type == "line":
            if x_col and y_col:
                fig = px.line(df.sort_values(x_col), x=x_col, y=y_col, title=title,
                              color_discrete_sequence=[ACCENT])
            else:
                numeric = df.select_dtypes(include="number").iloc[:, :3]
                fig = px.line(numeric, title=title)

        elif chart_type == "scatter":
            numerics = df.select_dtypes(include="number").columns.tolist()
            _x = x_col if x_col and x_col in numerics else (numerics[0] if numerics else x_col)
            _y = y_col if y_col and y_col in numerics else (numerics[1] if len(numerics) > 1 else y_col)
            sample = df.sample(min(500, len(df)), random_state=42)
            fig = px.scatter(sample, x=_x, y=_y, title=title,
                             color_discrete_sequence=[ACCENT], opacity=0.7)

        elif chart_type == "histogram":
            col = y_col or x_col or df.select_dtypes(include="number").columns[0]
            fig = px.histogram(df, x=col, title=title,
                               color_discrete_sequence=[ACCENT], nbins=30)

        elif chart_type == "box":
            numerics = df.select_dtypes(include="number").columns.tolist()
            cols = [y_col] if y_col and y_col in numerics else numerics[:4]
            fig = px.box(df, y=cols, title=title,
                         color_discrete_sequence=[ACCENT, SECONDARY, "#f59e0b", "#a78bfa"])

        elif chart_type == "heatmap":
            corr = df.select_dtypes(include="number").corr()
            fig = go.Figure(data=go.Heatmap(
                z=corr.values,
                x=corr.columns.tolist(),
                y=corr.index.tolist(),
                colorscale=COLOR_SCALE,
                text=corr.round(2).values,
                texttemplate="%{text}",
            ))
            fig.update_layout(title=title)

        else:
            return None

        fig.update_layout(**_base_layout(title))
        return fig

    except Exception as e:
        print(f"[chart error] {e}")
        return None
