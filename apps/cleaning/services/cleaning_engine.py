import pandas as pd
from apps.datasets.models import AnalysisSession
from apps.cleaning.models import CleaningOperation
from apps.core.services.dataframe_store import read_current_dataframe, save_dataframe_as_cleaned_file
from apps.core.utils.dataframe_utils import safe_numeric_series


def _check_important_column(session, column_name):
    """Önemli kolon kontrolü: is_important=True olan kolonun silinmesini engeller."""
    if not column_name:
        return
    from apps.profiling.models import ColumnProfile
    profile = ColumnProfile.objects.filter(
        analysis_session=session,
        column_name=column_name,
        is_important=True,
    ).first()
    if profile:
        raise ValueError(
            f"'{column_name}' kolonu önemli olarak işaretlenmiş. "
            f"Silmek istiyorsanız önce 'Önemli Kolon' işaretini kaldırın."
        )


def apply_cleaning_operation(session: AnalysisSession, operation_type: str, column_name: str = None, params: dict = None):
    dataset = session.dataset
    params = params or {}
    
    df = read_current_dataframe(dataset)

    before_summary = {"rows": len(df), "cols": len(df.columns)}
    after_summary = {}

    if column_name and column_name not in df.columns:
        raise ValueError(f"Kolon bulunamadı: {column_name}")
    
    # Önemli kolon koruma kontrolü (silme/kaldırma işlemleri için)
    if operation_type in ('drop_column', 'drop_empty_columns') and column_name:
        _check_important_column(session, column_name)
    
    filled_value = None  # Doldurulan değeri kaydetmek için

    if operation_type == 'fill_missing_mean':
        numeric_series = safe_numeric_series(df[column_name])
        mean_val = numeric_series.mean()
        df[column_name] = numeric_series.fillna(mean_val)
        filled_value = round(mean_val, 4) if pd.notna(mean_val) else None
    elif operation_type == 'fill_missing_median':
        numeric_series = safe_numeric_series(df[column_name])
        median_val = numeric_series.median()
        df[column_name] = numeric_series.fillna(median_val)
        filled_value = round(median_val, 4) if pd.notna(median_val) else None
    elif operation_type == 'fill_missing_mode':
        mode_val = df[column_name].mode()
        if not mode_val.empty:
            df[column_name] = df[column_name].fillna(mode_val[0])
            filled_value = mode_val[0]
    elif operation_type == 'fill_missing_zero':
        df[column_name] = df[column_name].fillna(0)
        filled_value = 0
    elif operation_type == 'fill_missing_custom':
        custom_val = params.get('value')
        df[column_name] = df[column_name].fillna(custom_val)
        filled_value = custom_val
    elif operation_type == 'fill_missing_unknown':
        df[column_name] = df[column_name].fillna('Bilinmiyor')
        filled_value = 'Bilinmiyor'
    elif operation_type == 'trim_text_columns':
        changed_columns = []
        for col in df.columns:
            if df[col].dtype == 'object':
                before = df[col].copy()
                df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
                if not before.equals(df[col]):
                    changed_columns.append(col)
        after_summary["changed_columns"] = changed_columns
        after_summary["changed_column_count"] = len(changed_columns)
    elif operation_type == 'normalize_money_columns':
        changed_columns = []
        money_keywords = [
            "tutar", "fiyat", "maliyet", "gelir", "gider",
            "borc", "borç", "alacak", "kdv", "stok_degeri",
            "net_tutar", "birim_maliyet"
        ]
        for col in df.columns:
            col_name = str(col).lower()
            if any(keyword in col_name for keyword in money_keywords):
                before = df[col].copy()
                numeric_series = safe_numeric_series(df[col])
                df.loc[numeric_series.notna(), col] = numeric_series.loc[numeric_series.notna()]
                if not before.equals(df[col]):
                    changed_columns.append(col)
        after_summary["changed_columns"] = changed_columns
        after_summary["changed_column_count"] = len(changed_columns)
    elif operation_type == 'normalize_date_columns':
        changed_columns = []
        date_keywords = [
            "tarih", "date", "zaman", "time", "created_at",
            "updated_at", "son_kullanma"
        ]
        date_part_suffixes = [
            "_year", "_month", "_day",
            "_yil", "_yıl", "_ay", "_gun", "_gün"
        ]
        from apps.core.utils.dataframe_utils import safe_datetime_series
        for col in df.columns:
            col_name = str(col).lower()
            
            # tarih_year / tarih_month / tarih_day gibi türetilmiş kolonları tarih gibi parse etme
            if any(col_name.endswith(suffix) for suffix in date_part_suffixes):
                continue
                
            if any(keyword in col_name for keyword in date_keywords):
                before = df[col].copy()
                parsed = safe_datetime_series(df[col])
                formatted = parsed.dt.strftime("%Y-%m-%d")
                df.loc[parsed.notna(), col] = formatted.loc[parsed.notna()]
                if not before.equals(df[col]):
                    changed_columns.append(col)
        after_summary["changed_columns"] = changed_columns
        after_summary["changed_column_count"] = len(changed_columns)
    elif operation_type == 'calculate_derived_fields':
        calculated_fields = []

        def has_cols(*cols):
            return all(col in df.columns for col in cols)

        def missing_mask_for(column_name):
            original = df[column_name]
            numeric = safe_numeric_series(original)

            return (
                original.isna()
                | original.astype(str).str.strip().isin(["", "nan", "None", "NaN"])
                | numeric.isna()
            )

        def fill_target_from_formula(target_col, required_cols, formula_func, formula_label):
            if not has_cols(target_col, *required_cols):
                return

            target_numeric = safe_numeric_series(df[target_col])
            input_series = {
                col: safe_numeric_series(df[col])
                for col in required_cols
            }

            computed = formula_func(input_series)

            valid_inputs_mask = computed.notna()
            target_missing_mask = missing_mask_for(target_col)

            fill_mask = target_missing_mask & valid_inputs_mask
            fill_count = int(fill_mask.sum())

            if fill_count <= 0:
                return

            df.loc[fill_mask, target_col] = computed.loc[fill_mask]

            calculated_fields.append({
                "column_name": target_col,
                "filled_count": fill_count,
                "formula": formula_label,
            })

        # 1) Satış/stok: toplam_tutar = adet * birim_fiyat
        fill_target_from_formula(
            target_col="toplam_tutar",
            required_cols=["adet", "birim_fiyat"],
            formula_func=lambda cols: cols["adet"] * cols["birim_fiyat"],
            formula_label="toplam_tutar = adet * birim_fiyat"
        )

        # 2) Alternatif satış/stok: toplam_tutar = miktar * birim_fiyat
        fill_target_from_formula(
            target_col="toplam_tutar",
            required_cols=["miktar", "birim_fiyat"],
            formula_func=lambda cols: cols["miktar"] * cols["birim_fiyat"],
            formula_label="toplam_tutar = miktar * birim_fiyat"
        )

        # 3) kdv_tutari = indirimli_tutar * kdv_orani
        def calculate_kdv_with_discount(cols):
            base_tutar = cols.get("toplam_tutar", cols.get("tutar", 0))
            kdv_orani = cols["kdv_orani"]
            normalized_kdv = kdv_orani.where(kdv_orani <= 1, kdv_orani / 100)
            
            if "indirim_orani" in cols:
                indirim_orani = cols["indirim_orani"]
                normalized_indirim = indirim_orani.where(indirim_orani <= 1, indirim_orani / 100)
                indirimli_tutar = base_tutar * (1 - normalized_indirim)
            else:
                indirimli_tutar = base_tutar
                
            return indirimli_tutar * normalized_kdv

        for base_col in ["toplam_tutar", "tutar"]:
            if has_cols("kdv_tutari", base_col, "kdv_orani"):
                if has_cols("indirim_orani"):
                    req_cols = [base_col, "kdv_orani", "indirim_orani"]
                    label = f"kdv_tutari = ({base_col} * (1 - indirim_orani)) * kdv_orani"
                else:
                    req_cols = [base_col, "kdv_orani"]
                    label = f"kdv_tutari = {base_col} * kdv_orani"
                    
                fill_target_from_formula(
                    target_col="kdv_tutari",
                    required_cols=req_cols,
                    formula_func=calculate_kdv_with_discount,
                    formula_label=label
                )
                break

        # 4) net_tutar = indirimli_tutar + kdv_tutari (veya eksi)
        def calculate_net_with_discount(cols):
            base_tutar = cols.get("toplam_tutar", cols.get("tutar", 0))
            
            if "indirim_orani" in cols:
                indirim_orani = cols["indirim_orani"]
                normalized_indirim = indirim_orani.where(indirim_orani <= 1, indirim_orani / 100)
                indirimli_tutar = base_tutar * (1 - normalized_indirim)
            else:
                indirimli_tutar = base_tutar
                
            return indirimli_tutar + cols["kdv_tutari"]

        for base_col in ["toplam_tutar", "tutar"]:
            if has_cols("net_tutar", base_col, "kdv_tutari"):
                if has_cols("indirim_orani"):
                    req_cols = [base_col, "kdv_tutari", "indirim_orani"]
                    label = f"net_tutar = ({base_col} * (1 - indirim_orani)) + kdv_tutari"
                else:
                    req_cols = [base_col, "kdv_tutari"]
                    label = f"net_tutar = {base_col} + kdv_tutari"
                    
                fill_target_from_formula(
                    target_col="net_tutar",
                    required_cols=req_cols,
                    formula_func=calculate_net_with_discount,
                    formula_label=label
                )
                break

        # 5) Stok: stok_degeri = mevcut_stok * birim_maliyet
        fill_target_from_formula(
            target_col="stok_degeri",
            required_cols=["mevcut_stok", "birim_maliyet"],
            formula_func=lambda cols: cols["mevcut_stok"] * cols["birim_maliyet"],
            formula_label="stok_degeri = mevcut_stok * birim_maliyet"
        )

        after_summary["calculated_fields"] = calculated_fields
        after_summary["calculated_field_count"] = len(calculated_fields)
        after_summary["filled_cell_count"] = sum(
            item["filled_count"] for item in calculated_fields
        )
    elif operation_type == 'drop_missing_rows':
        df = df.dropna(subset=[column_name]) if column_name else df.dropna()
    elif operation_type == 'drop_empty_rows':
        before_rows = len(df)
        df = df.dropna(how='all')
        after_summary["dropped_rows"] = before_rows - len(df)
    elif operation_type == 'drop_empty_columns':
        if column_name:
            df = df.drop(columns=[column_name])
        else:
            df = df.dropna(axis=1, how='all')
    elif operation_type == 'drop_duplicate_rows':
        df = df.drop_duplicates()
    elif operation_type == 'exclude_column':
        from apps.profiling.models import ColumnProfile
        ColumnProfile.objects.filter(analysis_session=session, column_name=column_name).update(exclude_from_analysis=True)
    elif operation_type == 'drop_column':
        df = df.drop(columns=[column_name])
    else:
        raise ValueError(f"Desteklenmeyen temizlik işlemi: {operation_type}")

    after_summary.update({"rows": len(df), "cols": len(df.columns)})
    if filled_value is not None:
        after_summary["filled_value"] = str(filled_value)
    
    save_dataframe_as_cleaned_file(dataset, df)

    CleaningOperation.objects.create(
        analysis_session=session,
        operation_type=operation_type,
        column_name=column_name,
        parameters=params,
        before_summary=before_summary,
        after_summary=after_summary
    )

    session.status = 'cleaning'
    session.current_step = 'cleaning_operation_applied'
    session.save(update_fields=['status', 'current_step', 'updated_at'])

    return after_summary
