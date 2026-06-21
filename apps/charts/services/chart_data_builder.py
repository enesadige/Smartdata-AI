import pandas as pd
from apps.datasets.models import AnalysisSession
from apps.core.services.dataframe_store import read_current_dataframe
from apps.core.utils.dataframe_utils import safe_numeric_series, safe_datetime_series
from apps.profiling.models import ColumnProfile


class ChartDataPreparationError(ValueError):
    """Raised when selected columns cannot produce usable chart data."""


MIN_POINT_ROWS = 2
MIN_AGGREGATE_ROWS = 1
MIN_CATEGORY_COUNT = 2
MIN_SCATTER_POINTS = 3
MIN_HISTOGRAM_VALUES = 3
HISTOGRAM_BINS = 10


def _require_columns(df: pd.DataFrame, x_col: str, y_col: str, aggregation: str = "sum"):
    required_cols = [x_col]
    # Eğer count değilse y_col'un veride olması şarttır.
    # 'adet' gibi sanal kolonlar veride aranmamalıdır.
    if aggregation != "count" and y_col and y_col != "adet":
        required_cols.append(y_col)
    
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise ChartDataPreparationError(
            f"Grafik için seçilen kolonlar veride bulunamadı: {', '.join(missing)}"
        )


def _require_not_excluded(session: AnalysisSession, *columns):
    selected_columns = {column for column in columns if column}
    excluded_columns = set(
        ColumnProfile.objects.filter(
            analysis_session=session,
            column_name__in=selected_columns,
            exclude_from_analysis=True,
        ).values_list("column_name", flat=True)
    )
    if excluded_columns:
        raise ChartDataPreparationError(
            f"Analiz dışı bırakılmış kolonlar grafik üretiminde kullanılamaz: {', '.join(sorted(excluded_columns))}"
        )


def _drop_empty_x(df: pd.DataFrame, x_col: str) -> pd.DataFrame:
    prepared = df.dropna(subset=[x_col]).copy()
    if not prepared.empty:
        prepared[x_col] = prepared[x_col].astype(str).str.strip()
        prepared = prepared[prepared[x_col] != ""]
    if len(prepared) < MIN_AGGREGATE_ROWS:
        raise ChartDataPreparationError(
            f"'{x_col}' kolonu grafik ekseni için kullanılamıyor: boş olmayan kategori değeri kalmadı."
        )
    return prepared


def _prepare_numeric_y(df: pd.DataFrame, y_col: str, aggregation: str) -> pd.DataFrame:
    if aggregation == "count":
        return df

    prepared = df.copy()
    source_count = int(prepared[y_col].notna().sum())
    prepared[y_col] = safe_numeric_series(prepared[y_col])
    prepared = prepared.dropna(subset=[y_col])
    valid_count = len(prepared)
    if len(prepared) < MIN_AGGREGATE_ROWS:
        raise ChartDataPreparationError(
            f"'{y_col}' kolonu sayısal formata dönüştürülemedi: "
            f"{source_count} boş olmayan satırdan {valid_count} geçerli sayısal değer kaldı."
        )
    return prepared


def _prepare_datetime_x(df: pd.DataFrame, x_col: str, y_col: str, aggregation: str) -> pd.DataFrame:
    prepared = df.copy()
    source_count = int(prepared[x_col].notna().sum())
    prepared[x_col] = safe_datetime_series(prepared[x_col])
    required_cols = [x_col] if aggregation == "count" else [x_col, y_col]
    prepared = prepared.dropna(subset=required_cols)
    valid_date_count = int(prepared[x_col].notna().sum())

    if len(prepared) < MIN_POINT_ROWS:
        raise ChartDataPreparationError(
            f"'{x_col}' kolonundaki değerlerin çoğu tarih formatına çevrilemedi: "
            f"{source_count} boş olmayan satırdan {valid_date_count} geçerli tarih kaldı. "
            f"Line chart için en az {MIN_POINT_ROWS} geçerli tarih noktası gerekir."
        )
    return prepared


def _prepare_categorical_chart_df(df: pd.DataFrame, x_col: str, y_col: str, aggregation: str) -> pd.DataFrame:
    prepared = _drop_empty_x(df, x_col)
    return _prepare_numeric_y(prepared, y_col, aggregation)


def _prepare_line_chart_df(df: pd.DataFrame, x_col: str, y_col: str, aggregation: str) -> pd.DataFrame:
    prepared = df.dropna(subset=[x_col]).copy()
    if aggregation != "count":
        prepared = _prepare_numeric_y(prepared, y_col, aggregation)
    return _prepare_datetime_x(prepared, x_col, y_col, aggregation)


def _prepare_scatter_chart_df(df: pd.DataFrame, x_col: str, y_col: str) -> pd.DataFrame:
    prepared = df.copy()
    x_source_count = int(prepared[x_col].notna().sum())
    y_source_count = int(prepared[y_col].notna().sum())
    prepared[x_col] = safe_numeric_series(prepared[x_col])
    prepared[y_col] = safe_numeric_series(prepared[y_col])
    prepared = prepared.dropna(subset=[x_col, y_col])
    valid_count = len(prepared)
    if len(prepared) < MIN_SCATTER_POINTS:
        raise ChartDataPreparationError(
            f"Bu grafik için yeterli geçerli veri bulunamadı. '{x_col}' ve '{y_col}' kolonları scatter chart için sayısal formata yeterince çevrilemedi: "
            f"x kolonunda {x_source_count}, y kolonunda {y_source_count} boş olmayan değer vardı; "
            f"ikisi de geçerli sayıya dönüşen {valid_count} satır kaldı. En az {MIN_SCATTER_POINTS} geçerli x-y çifti gerekir."
        )
    return prepared


def _prepare_histogram_chart_df(df: pd.DataFrame, value_col: str) -> pd.DataFrame:
    prepared = df.copy()
    source_count = int(prepared[value_col].notna().sum())
    prepared[value_col] = safe_numeric_series(prepared[value_col])
    prepared = prepared.dropna(subset=[value_col])
    valid_count = len(prepared)
    if len(prepared) < MIN_HISTOGRAM_VALUES:
        raise ChartDataPreparationError(
            f"Bu grafik için yeterli geçerli veri bulunamadı. '{value_col}' kolonu histogram için sayısal formata dönüştürülemedi: "
            f"{source_count} boş olmayan satırdan {valid_count} geçerli sayısal değer kaldı. En az {MIN_HISTOGRAM_VALUES} değer gerekir."
        )
    return prepared

def build_chart_data(session: AnalysisSession, x_col: str, y_col: str, aggregation: str = 'sum', chart_type: str = 'bar'):
    df = read_current_dataframe(session.dataset)

    _require_columns(df, x_col, y_col, aggregation)
    _require_not_excluded(session, x_col, y_col if aggregation != "count" else None)

    allowed_aggregations = {'sum', 'mean', 'count', 'min', 'max'}
    if aggregation not in allowed_aggregations:
        raise ChartDataPreparationError(f"Desteklenmeyen aggregation: {aggregation}")

    if chart_type == 'line':
        df = _prepare_line_chart_df(df, x_col, y_col, aggregation)
        df = df.sort_values(by=x_col)

        if aggregation == 'count':
            count_col = "adet" if x_col == y_col else y_col
            df_grouped = df.groupby(df[x_col].dt.to_period("M")).size().reset_index(name=count_col)
        else:
            df_grouped = df.groupby(df[x_col].dt.to_period("M")).agg({y_col: aggregation}).reset_index()
        df_grouped[x_col] = df_grouped[x_col].astype(str)
    elif chart_type == 'scatter':
        df = _prepare_scatter_chart_df(df, x_col, y_col)
        df_grouped = df[[x_col, y_col]].head(200)
    elif chart_type == 'histogram':
        df = _prepare_histogram_chart_df(df, x_col)
        bins = pd.cut(df[x_col], bins=HISTOGRAM_BINS, duplicates="drop")
        df_grouped = bins.value_counts(sort=False).reset_index()
        df_grouped.columns = [x_col, y_col]
        df_grouped[x_col] = df_grouped[x_col].astype(str)
        if df_grouped.empty:
            raise ChartDataPreparationError("Histogram oluşturmak için yeterli sayısal veri kalmadı.")
        if (df_grouped[y_col] > 0).sum() < MIN_CATEGORY_COUNT:
            raise ChartDataPreparationError(
                f"Bu grafik için yeterli geçerli veri bulunamadı. Histogram için en az {MIN_CATEGORY_COUNT} dolu aralık gerekir."
            )
    else:
        df = _prepare_categorical_chart_df(df, x_col, y_col, aggregation)

        if aggregation == 'count':
            count_col = "adet" if x_col == y_col else y_col
            df_grouped = df.groupby(x_col).size().reset_index(name=count_col)
        else:
            df_grouped = df.groupby(x_col).agg({y_col: aggregation}).reset_index()

        if df_grouped.empty:
            raise ChartDataPreparationError("Grafik oluşturmak için gruplama sonrasında yeterli veri kalmadı.")
        if df_grouped[x_col].nunique() < MIN_CATEGORY_COUNT:
            raise ChartDataPreparationError(
                f"Bu grafik için yeterli geçerli veri bulunamadı. {chart_type} grafik için en az {MIN_CATEGORY_COUNT} farklı kategori gerekir; "
                f"{df_grouped[x_col].nunique()} kategori üretilebildi."
            )

        df_grouped = df_grouped.sort_values(by=y_col, ascending=False).head(15)

    if chart_type == 'line':
        df_grouped = df_grouped.head(50)
        if len(df_grouped) < MIN_POINT_ROWS:
            raise ChartDataPreparationError(
                f"Bu grafik için yeterli geçerli veri bulunamadı. Line chart için en az {MIN_POINT_ROWS} farklı tarih/period gerekir; "
                f"{len(df_grouped)} period üretilebildi."
            )
    return df_grouped.where(pd.notnull(df_grouped), None).to_dict(orient='records')
