import streamlit as st
import pandas as pd
import io
import json

# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="Data Schema Validator",
    page_icon="🗂️",
    layout="wide"
)

st.markdown("""
<style>
    .block-container { padding-top: 2rem; }
    [data-testid="stMetricValue"] { font-size: 1.6rem; }
</style>
""", unsafe_allow_html=True)

# =========================================================
# BUILT-IN SCHEMAS
# =========================================================

BUILTIN_SCHEMAS = {

    "Brand Master": {
        "columns": {
            "name":            {"type": "varchar",   "max_length": 20,  "nullable": False, "unique": False, "case_insensitive_unique": True},
            "short-name":      {"type": "varchar",   "max_length": 10,  "nullable": False,  "unique": True, "case_insensitive_unique": True},
            "remark":          {"type": "varchar",   "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "logo-image":      {"type": "varchar",   "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "is-active":       {"type": "int",                          "nullable": False, "unique": False, "case_insensitive_unique": False},
            "inactive-reason": {"type": "varchar",   "max_length": 45,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "is-validated":    {"type": "int",                          "nullable": False,  "unique": False, "case_insensitive_unique": False},
            "created-by":      {"type": "varchar",   "max_length": 255, "nullable": False, "unique": False, "case_insensitive_unique": False},
            "updated-by":      {"type": "varchar",   "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "created-at":      {"type": "timestamp",                    "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "updated-at":      {"type": "timestamp",                    "nullable": True,  "unique": False, "case_insensitive_unique": False},
        }
    },

    "Companies": {
        "columns": {
            "name":            {"type": "varchar",   "max_length": 128, "nullable": False, "unique": False, "case_insensitive_unique": False},
            "type":            {"type": "enum",      "allowed_values": ["manufacturer", "marketer", "both"],
                                                     "nullable": False, "unique": False, "case_insensitive_unique": False},
            "grade":           {"type": "varchar",   "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "category":        {"type": "varchar",   "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "certifications":  {"type": "varchar",   "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "short-name":      {"type": "varchar",   "max_length": 12,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "remark":          {"type": "varchar",   "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "address-1":       {"type": "varchar",   "max_length": 25,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "address-2":       {"type": "varchar",   "max_length": 25,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "address-3":       {"type": "varchar",   "max_length": 25,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "city-id":         {"type": "int",                          "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "state-id":        {"type": "int",                          "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "pincode":         {"type": "int",                          "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "inactive-reason": {"type": "varchar",   "max_length": 45,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "is-validated":    {"type": "int",                          "nullable": False,  "unique": False, "case_insensitive_unique": False},
            "is-active":       {"type": "int",                          "nullable": False, "unique": False, "case_insensitive_unique": False},
            "created-at":      {"type": "timestamp",                    "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "created-by":      {"type": "varchar",   "max_length": 255, "nullable": False, "unique": False, "case_insensitive_unique": False},
            "updated-at":      {"type": "timestamp",                    "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "updated-by":      {"type": "varchar",   "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
        }
    },

    "Product Master": {
        "columns": {
            "name":                    {"type": "varchar", "max_length": 255, "nullable": False, "unique": True, "case_insensitive_unique": True},
            "product-category-id":     {"type": "int",                        "nullable": False,  "unique": False, "case_insensitive_unique": False},
            "short-name":              {"type": "varchar", "max_length": 50,  "nullable": False,  "unique": True, "case_insensitive_unique": True},
            "remark":                  {"type": "varchar", "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "is-validated":            {"type": "int",                        "nullable": False,  "unique": False, "case_insensitive_unique": False},
            "is-active":               {"type": "int",                        "nullable": False, "unique": False, "case_insensitive_unique": False},
            "inactive-reason":         {"type": "varchar", "max_length": 45,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "created-by":              {"type": "varchar", "max_length": 255, "nullable": False, "unique": False, "case_insensitive_unique": False},
            "updated-by":              {"type": "varchar", "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "created-at":              {"type": "timestamp",                  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "updated-at":              {"type": "timestamp",                  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "product-sub-category-id": {"type": "int",                        "nullable": True,  "unique": False, "case_insensitive_unique": False},
        }
    },

    "Product Sub-Category": {
        "columns": {
            "name":                {"type": "varchar", "max_length": 255, "nullable": False, "unique": False, "case_insensitive_unique": False},
            "product-category-id": {"type": "int",                        "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "short-name":          {"type": "varchar", "max_length": 50,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "remark":              {"type": "varchar", "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "is-validated":        {"type": "int",                        "nullable": False,  "unique": False, "case_insensitive_unique": False},
            "is-active":           {"type": "int",                        "nullable": False, "unique": False, "case_insensitive_unique": False},
            "inactive-reason":     {"type": "varchar", "max_length": 45,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "created-by":          {"type": "varchar", "max_length": 255, "nullable": False, "unique": False, "case_insensitive_unique": False},
            "updated-by":          {"type": "varchar", "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "created-at":          {"type": "timestamp",                  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "updated-at":          {"type": "timestamp",                  "nullable": True,  "unique": False, "case_insensitive_unique": False},
        }
    },

    "Use Master": {
        "columns": {
            "name":               {"type": "varchar", "max_length": 255,  "nullable": False, "unique": True, "case_insensitive_unique": True},
            "short-description":  {"type": "varchar", "max_length": 255,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "long-description":   {"type": "varchar", "max_length": 1000, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "course-duration":    {"type": "varchar", "max_length": 255,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "remark":             {"type": "varchar", "max_length": 255,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "is-validated":       {"type": "int",                         "nullable": False,  "unique": False, "case_insensitive_unique": False},
            "is-active":          {"type": "int",                         "nullable": False, "unique": False, "case_insensitive_unique": False},
            "inactive-reason":    {"type": "varchar", "max_length": 45,   "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "created-by":         {"type": "varchar", "max_length": 255,  "nullable": False, "unique": False, "case_insensitive_unique": False},
            "created-at":         {"type": "timestamp",                   "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "updated-by":         {"type": "varchar", "max_length": 255,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "updated-at":         {"type": "timestamp",                   "nullable": True,  "unique": False, "case_insensitive_unique": False},
        }
    },

    "Drug Use Mapping": {
        "columns": {
            "drug-id":        {"type": "int",                         "nullable": False, "unique": False, "case_insensitive_unique": False},
            "use-master-id":  {"type": "int",                         "nullable": False, "unique": False, "case_insensitive_unique": False},
            "ranking":        {"type": "varchar", "max_length": 45,   "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "is-active":      {"type": "int",                         "nullable": False, "unique": False, "case_insensitive_unique": False},
            "created-by":     {"type": "varchar", "max_length": 255,  "nullable": False, "unique": False, "case_insensitive_unique": False},
            "updated-by":     {"type": "varchar", "max_length": 255,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "created-at":     {"type": "timestamp",                   "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "updated-at":     {"type": "timestamp",                   "nullable": True,  "unique": False, "case_insensitive_unique": False},
        }
    },

    "Drug Variant Mapping": {
        "columns": {
            "drug-id":           {"type": "int",                        "nullable": False, "unique": False, "case_insensitive_unique": False},
            "variant-master-id": {"type": "int",                        "nullable": False, "unique": False, "case_insensitive_unique": False},
            "custom-value":      {"type": "varchar", "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "is-active":         {"type": "int",                        "nullable": False, "unique": False, "case_insensitive_unique": False},
            "created-by":        {"type": "varchar", "max_length": 255, "nullable": False, "unique": False, "case_insensitive_unique": False},
            "updated-by":        {"type": "varchar", "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "created-at":        {"type": "timestamp",                  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "updated-at":        {"type": "timestamp",                  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "ranking":           {"type": "int",                        "nullable": True,  "unique": False, "case_insensitive_unique": False},
        }
    },

    "Variant Master": {
        "columns": {
            "name":            {"type": "varchar", "max_length": 255, "nullable": False, "unique": True, "case_insensitive_unique": True},
            "type":            {"type": "enum",    "allowed_values": ["master", "custom"],
                                                   "nullable": False, "unique": False, "case_insensitive_unique": False},
            "inactive-reason": {"type": "varchar", "max_length": 45,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "remark":          {"type": "varchar", "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "is-validated":    {"type": "int",                        "nullable": False,  "unique": False, "case_insensitive_unique": False},
            "is-active":       {"type": "int",                        "nullable": False, "unique": False, "case_insensitive_unique": False},
            "created-by":      {"type": "varchar", "max_length": 255, "nullable": False, "unique": False, "case_insensitive_unique": False},
            "updated-by":      {"type": "varchar", "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "created-at":      {"type": "timestamp",                  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "updated-at":      {"type": "timestamp",                  "nullable": True,  "unique": False, "case_insensitive_unique": False},
        }
    },

    "Variant Values Master": {
        "columns": {
            "name":              {"type": "varchar", "max_length": 255, "nullable": False, "unique": False, "case_insensitive_unique": False},
            "variant-master-id": {"type": "int",                        "nullable": False, "unique": False, "case_insensitive_unique": False},
            "short-name":        {"type": "varchar", "max_length": 50,  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "is-active":         {"type": "int",                        "nullable": False, "unique": False, "case_insensitive_unique": False},
            "created-by":        {"type": "varchar", "max_length": 255, "nullable": False, "unique": False, "case_insensitive_unique": False},
            "updated-by":        {"type": "varchar", "max_length": 255, "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "created-at":        {"type": "timestamp",                  "nullable": True,  "unique": False, "case_insensitive_unique": False},
            "updated-at":        {"type": "timestamp",                  "nullable": True,  "unique": False, "case_insensitive_unique": False},
        }
    },
}

# =========================================================
# SCHEMA PERSISTENCE
# =========================================================

SCHEMA_FILE = "saved_schemas.json"

def load_saved_schemas():
    try:
        with open(SCHEMA_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return {}

def save_schemas_to_file(schemas):
    try:
        with open(SCHEMA_FILE, "w") as f:
            json.dump(schemas, f, indent=2)
        return True
    except Exception:
        return False

def get_all_schemas():
    return {**BUILTIN_SCHEMAS, **load_saved_schemas()}


# =========================================================
# COLUMN NAME NORMALISER
# Converts any column name variant to a canonical lowercase-hyphenated form.
# e.g. "Short Name", "short_name", "ShortName", "short-name" → "short-name"
# =========================================================

def normalise_col(col: str) -> str:
    """Lowercase, replace underscores and spaces with hyphens, strip whitespace."""
    return col.strip().lower().replace("_", "-").replace(" ", "-")


def build_col_map(df_columns) -> dict:
    """
    Returns a dict: normalised_name -> actual_column_name_in_df
    so we can look up schema columns regardless of how the CSV was exported.
    """
    return {normalise_col(c): c for c in df_columns}


# =========================================================
# VALIDATION HELPERS
# =========================================================

def check_varchar(series, max_length):
    type_ok   = series.apply(lambda x: pd.isna(x) or isinstance(x, str))
    length_ok = series.apply(lambda x: pd.isna(x) or len(str(x)) <= max_length)
    return type_ok, length_ok

def check_int(series):
    return series.apply(lambda x: pd.isna(x) or str(x).strip().lstrip('-').isdigit())

def check_timestamp(series):
    return pd.to_datetime(series, errors='coerce').notna() | series.isna()

def check_boolean(series):
    allowed = {'0', '1', 'yes', 'no', 'true', 'false'}
    return series.apply(lambda x: pd.isna(x) or str(x).strip().lower() in allowed)

def check_enum(series, allowed_values):
    allowed_lower = [str(v).strip().lower() for v in allowed_values]
    return series.apply(lambda x: pd.isna(x) or str(x).strip().lower() in allowed_lower)

def check_fk(series, reference_values):
    ref_lower = [str(v).strip().lower() for v in reference_values]
    return series.apply(lambda x: pd.isna(x) or str(x).strip().lower() in ref_lower)

def check_non_nullable(series):
    return series.notna() & (series.astype(str).str.strip() != '')

def check_unique_ci(series):
    return ~series.astype(str).str.strip().str.lower().duplicated(keep=False)

def check_unique_cs(series):
    return ~series.duplicated(keep=False)

# =========================================================
# CORE VALIDATION ENGINE
# =========================================================

def run_validation(df, schema_def, upload_mode="create"):
    errors = []
    columns = schema_def.get("columns", {})

    # Build a normalised column map for the upload file
    upload_col_map = build_col_map(df.columns)

    if "id" in df.columns or "id" in upload_col_map:
        actual_id_col = upload_col_map.get("id", "id")
        if upload_mode == "update":
            id_series = df[actual_id_col]
            null_mask = id_series.isna() | (id_series.astype(str).str.strip() == "")
            for idx in df[null_mask].index:
                errors.append({"Column": "id", "Issue": "NULL_OR_BLANK",
                    "Row": idx + 2, "Value": str(df.at[idx, actual_id_col]),
                    "Details": "id is required and cannot be empty in Update mode"})
            valid_int = id_series.apply(lambda x: pd.isna(x) or str(x).strip().lstrip('-').isdigit())
            for idx in df[~valid_int].index:
                errors.append({"Column": "id", "Issue": "INVALID_DATA_TYPE",
                    "Row": idx + 2, "Value": str(df.at[idx, actual_id_col])[:60],
                    "Details": "id must be an integer in Update mode"})
            dup_mask = id_series.duplicated(keep=False)
            for idx in df[dup_mask & ~null_mask].index:
                errors.append({"Column": "id", "Issue": "DUPLICATE_VALUE",
                    "Row": idx + 2, "Value": str(df.at[idx, actual_id_col])[:60],
                    "Details": "Duplicate id found — each row must have a unique id in Update mode"})
    else:
        if upload_mode == "update":
            errors.append({"Column": "id", "Issue": "COLUMN_NOT_FOUND",
                "Row": "-", "Value": "-",
                "Details": "id column is mandatory for Update mode — add it with the existing record IDs"})

    for col_name, rules in columns.items():
        if col_name == "id":
            continue

        # Find the actual column in the upload CSV using normalised matching
        norm_col = normalise_col(col_name)
        actual_col = upload_col_map.get(norm_col)

        if actual_col is None:
            errors.append({"Column": col_name, "Issue": "COLUMN_NOT_FOUND",
                "Row": "-", "Value": "-", "Details": "Column missing from uploaded file"})
            continue

        series   = df[actual_col]
        col_type = rules.get("type", "varchar")

        if col_type == "varchar":
            max_len = rules.get("max_length", 255)
            type_ok, length_ok = check_varchar(series, max_len)
            for idx in df[~type_ok].index:
                errors.append({"Column": col_name, "Issue": "INVALID_DATA_TYPE",
                    "Row": idx + 2, "Value": str(df.at[idx, actual_col])[:60],
                    "Details": "Expected text/string value"})
            for idx in df[~length_ok].index:
                val = str(df.at[idx, actual_col])
                errors.append({"Column": col_name, "Issue": "VARCHAR_LENGTH_EXCEEDED",
                    "Row": idx + 2, "Value": val[:60],
                    "Details": f"Max {max_len} chars | Actual: {len(val)} chars"})

        elif col_type == "int":
            valid = check_int(series)
            for idx in df[~valid].index:
                errors.append({"Column": col_name, "Issue": "INVALID_DATA_TYPE",
                    "Row": idx + 2, "Value": str(df.at[idx, actual_col])[:60],
                    "Details": "Expected integer value"})

        elif col_type == "timestamp":
            valid = check_timestamp(series)
            for idx in df[~valid].index:
                errors.append({"Column": col_name, "Issue": "INVALID_DATA_TYPE",
                    "Row": idx + 2, "Value": str(df.at[idx, actual_col])[:60],
                    "Details": "Expected date/timestamp value"})

        elif col_type == "boolean":
            valid = check_boolean(series)
            for idx in df[~valid].index:
                errors.append({"Column": col_name, "Issue": "INVALID_BOOLEAN",
                    "Row": idx + 2, "Value": str(df.at[idx, actual_col])[:60],
                    "Details": "Allowed: 0, 1, yes, no, true, false"})

        elif col_type == "enum":
            allowed = rules.get("allowed_values", [])
            valid   = check_enum(series, allowed)
            for idx in df[~valid].index:
                errors.append({"Column": col_name, "Issue": "INVALID_ENUM_VALUE",
                    "Row": idx + 2, "Value": str(df.at[idx, actual_col])[:60],
                    "Details": f"Allowed values: {', '.join(str(v) for v in allowed)}"})

        elif col_type == "foreign_key":
            ref_vals = rules.get("reference_values", [])
            if ref_vals:
                valid = check_fk(series, ref_vals)
                for idx in df[~valid].index:
                    errors.append({"Column": col_name, "Issue": "INVALID_FOREIGN_KEY",
                        "Row": idx + 2, "Value": str(df.at[idx, actual_col])[:60],
                        "Details": f"Value not found in reference list ({len(ref_vals)} entries)"})

        if not rules.get("nullable", True):
            valid = check_non_nullable(series)
            for idx in df[~valid].index:
                errors.append({"Column": col_name, "Issue": "NULL_OR_BLANK",
                    "Row": idx + 2, "Value": str(df.at[idx, actual_col]),
                    "Details": "This column cannot be empty"})

        if rules.get("unique", False):
            valid = check_unique_cs(series)
            for idx in df[~valid].index:
                errors.append({"Column": col_name, "Issue": "DUPLICATE_VALUE",
                    "Row": idx + 2, "Value": str(df.at[idx, actual_col])[:60],
                    "Details": "Duplicate value (case-sensitive)"})

        if rules.get("case_insensitive_unique", False):
            valid = check_unique_ci(series)
            for idx in df[~valid].index:
                errors.append({"Column": col_name, "Issue": "CASE_INSENSITIVE_DUPLICATE",
                    "Row": idx + 2, "Value": str(df.at[idx, actual_col])[:60],
                    "Details": 'Duplicate when ignoring case (e.g. "ORG" vs "org")'})

    return pd.DataFrame(errors) if errors else pd.DataFrame(
        columns=["Column", "Issue", "Row", "Value", "Details"])


# =========================================================
# UNIQUE COLUMN HELPERS
# =========================================================

def get_unique_columns(schema_def):
    """Return list of unique-key column entries from the schema."""
    unique_cols = []
    for col_name, rules in schema_def.get("columns", {}).items():
        if rules.get("unique", False) or rules.get("case_insensitive_unique", False):
            unique_cols.append({
                "col": col_name,
                "ci": rules.get("case_insensitive_unique", False)
            })
    return unique_cols


# =========================================================
# EXISTING MASTER DEDUP CHECK  — FIXED
#
# Root cause of the original bug:
#   The existing master CSV is exported from a DB and may have different
#   column name formatting (e.g. "Short Name", "short_name", "ShortName")
#   vs. the schema's hyphenated names ("short-name").
#   The original code only did a direct lowercase match, so if the names
#   didn't match exactly, the check silently skipped those columns and
#   reported zero conflicts — even when real duplicates existed.
#
# Fix: use normalise_col() on BOTH the schema column names and the existing
#   master CSV column names before comparing, so any variant resolves to the
#   same canonical hyphenated form.
# =========================================================

def run_existing_master_check(upload_df, existing_df, schema_def):
    """
    Compare upload_df against existing_df (current DB master).
    Uses normalised column name matching so "Short Name", "short_name",
    "ShortName", and "short-name" all match the schema column "short-name".

    Returns:
        conflict_df    — rows from upload_df that clash with existing master
        clean_df       — rows from upload_df with no conflicts (safe to upload)
        conflict_detail — DataFrame detailing which column/value clashed
        col_warnings   — list of warning strings for columns that couldn't be matched
    """
    unique_cols  = get_unique_columns(schema_def)
    col_warnings = []

    if not unique_cols:
        return pd.DataFrame(), upload_df.copy(), pd.DataFrame(
            columns=["Row (in upload)", "Column", "Value in upload", "Match type", "Details"]), []

    # Build a normalised column map for the existing master CSV
    # Maps: normalised_col_name -> actual column name in existing_df
    existing_col_map = build_col_map(existing_df.columns)

    # Build a normalised column map for the upload CSV
    upload_col_map = build_col_map(upload_df.columns)

    conflict_rows   = set()
    conflict_detail = []

    for entry in unique_cols:
        schema_col = entry["col"]          # e.g. "short-name"
        ci         = entry["ci"]
        norm_col   = normalise_col(schema_col)  # e.g. "short-name"

        # Resolve the actual column name in upload_df
        upload_actual = upload_col_map.get(norm_col)
        # Resolve the actual column name in existing_df
        existing_actual = existing_col_map.get(norm_col)

        if upload_actual is None:
            # Schema column not in upload file — schema validator already flags this
            continue

        if existing_actual is None:
            col_warnings.append(
                f"**{schema_col}** — not found in existing master CSV "
                f"(tried normalised key `{norm_col}`). Skipped. "
                f"Available columns: {', '.join(existing_df.columns.tolist()[:10])}"
            )
            continue

        # Build the set of existing values for fast lookup
        existing_vals = existing_df[existing_actual].dropna().astype(str).str.strip()
        if ci:
            existing_set = set(existing_vals.str.lower())
        else:
            existing_set = set(existing_vals)

        for idx, val in upload_df[upload_actual].items():
            if pd.isna(val) or str(val).strip() == "":
                continue
            compare_val = str(val).strip()
            check_val   = compare_val.lower() if ci else compare_val
            if check_val in existing_set:
                conflict_rows.add(idx)
                conflict_detail.append({
                    "Row (in upload)":    idx + 2,
                    "Column":             schema_col,
                    "Value in upload":    compare_val,
                    "Match type":         "Case-insensitive" if ci else "Exact",
                    "Details":            "Already exists in current master"
                })

    conflict_df = upload_df.loc[sorted(conflict_rows)].copy()
    clean_df    = upload_df.drop(index=list(conflict_rows)).reset_index(drop=True)
    detail_df   = pd.DataFrame(conflict_detail) if conflict_detail else pd.DataFrame(
        columns=["Row (in upload)", "Column", "Value in upload", "Match type", "Details"])

    return conflict_df, clean_df, detail_df, col_warnings


# =========================================================
# AUTO-CORRECTED FILE BUILDER — FIXED
#
# The original version had two issues:
#   1. It called run_existing_master_check() internally with the original df,
#      but by this point df may have a non-contiguous index — causing row
#      index mismatches when computing `r = int(row["Row (in upload)"]) - 2`.
#   2. The internal dedup step ran on a reset_index df, so its removal count
#      was fine, but the logic could miss conflicts already handled above.
#
# Fix: pass in pre-computed conflict_rows (original 0-based indices) directly
#   instead of re-running the check and re-parsing row numbers.
# =========================================================

def build_corrected_file(df, schema_def, errors_df, existing_conflict_indices=None):
    """
    Produce a corrected DataFrame by:
      1. Removing rows that have schema validation errors.
      2. Removing rows whose indices are in existing_conflict_indices
         (pre-computed by run_existing_master_check to avoid double-running).
      3. Within remaining rows, keep first occurrence of any internal
         duplicates on unique-key columns.

    Args:
        df                        : original upload DataFrame (0-based index)
        schema_def                : schema dict
        errors_df                 : output of run_validation()
        existing_conflict_indices : set of 0-based df indices from run_existing_master_check()

    Returns:
        corrected_df, summary dict
    """
    summary = {}

    # Step 1 — rows with schema errors
    error_rows = set()
    if not errors_df.empty:
        for _, row in errors_df.iterrows():
            try:
                r = int(row["Row"]) - 2   # sheet row (1-based, header=row1) → 0-based index
                if 0 <= r < len(df):
                    error_rows.add(r)
            except (ValueError, TypeError):
                pass
    summary["rows_removed_schema_errors"] = len(error_rows)

    # Step 2 — rows clashing with existing master (passed in directly — no re-run)
    existing_conflict_rows = set(existing_conflict_indices) if existing_conflict_indices else set()
    summary["rows_removed_master_conflicts"] = len(existing_conflict_rows - error_rows)

    all_bad  = error_rows | existing_conflict_rows
    corrected = df.drop(index=list(all_bad)).reset_index(drop=True)

    # Step 3 — internal dedup: for each unique-key column, keep first occurrence
    unique_cols             = get_unique_columns(schema_def)
    upload_col_map          = build_col_map(corrected.columns)
    internal_dup_removed    = 0

    for entry in unique_cols:
        schema_col = entry["col"]
        ci         = entry["ci"]
        actual_col = upload_col_map.get(normalise_col(schema_col))
        if actual_col is None:
            continue
        before = len(corrected)
        key    = corrected[actual_col].astype(str).str.strip()
        if ci:
            key = key.str.lower()
        corrected            = corrected[~key.duplicated(keep="first")].reset_index(drop=True)
        internal_dup_removed += before - len(corrected)

    summary["rows_removed_internal_duplicates"] = internal_dup_removed
    summary["final_row_count"]                  = len(corrected)
    return corrected, summary


# =========================================================
# ISSUE ICONS
# =========================================================

ISSUE_ICON = {
    "COLUMN_NOT_FOUND":           "🔴",
    "INVALID_DATA_TYPE":          "🟠",
    "VARCHAR_LENGTH_EXCEEDED":    "🟡",
    "NULL_OR_BLANK":              "🔴",
    "DUPLICATE_VALUE":            "🟠",
    "CASE_INSENSITIVE_DUPLICATE": "🟡",
    "INVALID_ENUM_VALUE":         "🟠",
    "INVALID_FOREIGN_KEY":        "🟠",
    "INVALID_BOOLEAN":            "🟡",
    "EXISTS_IN_MASTER":           "🔴",
}

MASTER_GROUPS = {
    "💊 Drug & Product": ["Product Master", "Product Sub-Category", "Use Master",
                          "Drug Use Mapping", "Drug Variant Mapping"],
    "🏭 Company & Brand": ["Brand Master", "Companies"],
    "🔬 Variant": ["Variant Master", "Variant Values Master"],
}

# =========================================================
# TABS
# =========================================================

tab_validate, tab_manage = st.tabs(["🔍  Validate CSV", "⚙️  Schema Manager"])

# ─────────────────────────────────────────────────────────
# TAB 1 — VALIDATE
# ─────────────────────────────────────────────────────────

with tab_validate:
    st.title("🗂️ Data Schema Validator")
    st.caption("Upload a bulk-upload CSV and validate it against your master schema before processing.")

    all_schemas = get_all_schemas()

    if not all_schemas:
        st.warning("No schemas defined yet. Go to the Schema Manager tab to create one.")
        st.stop()

    # ── Upload Mode ───────────────────────────────────────
    st.markdown("#### Upload Mode")
    mode_col1, mode_col2 = st.columns([2, 5])
    with mode_col1:
        upload_mode = st.radio(
            "Upload mode",
            options=["➕ Create New", "✏️ Update Existing"],
            horizontal=True,
            label_visibility="collapsed"
        )
    upload_mode_key = "create" if upload_mode == "➕ Create New" else "update"

    with mode_col2:
        if upload_mode_key == "create":
            st.info("**Create mode** — `id` column not required. New records will get IDs assigned by the database.")
        else:
            st.warning("**Update mode** — `id` column is **mandatory**, must be a non-null unique integer matching an existing record.")

    st.divider()

    left, right = st.columns([1, 2])

    with left:
        st.subheader("1 · Select master")

        group_options  = list(MASTER_GROUPS.keys()) + ["📂 All Masters"]
        selected_group = st.radio("Filter by group", group_options, index=len(group_options) - 1,
                                  label_visibility="collapsed")

        if selected_group == "📂 All Masters":
            schema_options = list(all_schemas.keys())
        else:
            group_masters  = MASTER_GROUPS.get(selected_group, [])
            schema_options = [s for s in group_masters if s in all_schemas]
            schema_options += [s for s in all_schemas if s not in BUILTIN_SCHEMAS and s not in schema_options]

        schema_name = st.selectbox("Master", options=schema_options, label_visibility="collapsed")
        schema_def  = all_schemas[schema_name]
        columns_def = schema_def.get("columns", {})

        with st.expander("📋 View expected columns"):
            preview_rows = []
            for cname, crules in columns_def.items():
                t     = crules.get("type", "varchar")
                extra = ""
                if t == "varchar":
                    extra = f"max {crules.get('max_length', 255)} chars"
                elif t == "enum":
                    vals  = crules.get("allowed_values", [])
                    extra = ", ".join(str(v) for v in vals[:5])
                    if len(vals) > 5:
                        extra += f" +{len(vals)-5} more"
                elif t == "foreign_key":
                    extra = f"{len(crules.get('reference_values', []))} reference values"
                elif t == "boolean":
                    extra = "0/1/yes/no/true/false"
                preview_rows.append({
                    "Column":   cname,
                    "Type":     t,
                    "Extra":    extra,
                    "Nullable": "✅ Yes" if crules.get("nullable", True) else "❌ No",
                    "Unique":   "✅" if crules.get("unique") or crules.get("case_insensitive_unique") else "—",
                })
            st.dataframe(pd.DataFrame(preview_rows), hide_index=True, use_container_width=True)

    with right:
        st.subheader("2 · Upload your CSV file")
        uploaded = st.file_uploader("Drop your CSV here", type=["csv"], label_visibility="collapsed")

    st.divider()

    # ── Existing Master Upload Section ────────────────────
    st.subheader("3 · Check against existing master (optional)")
    st.caption(
        "Export your current master from the DB and upload it here. "
        "The tool will flag any rows in your upload CSV whose unique-key values already exist in the master — "
        "preventing duplicate insert errors."
    )

    # Show which columns will be checked and warn about column name format
    unique_cols_info = get_unique_columns(schema_def)
    if unique_cols_info:
        st.info(
            f"ℹ️ Unique columns for this schema: **{', '.join(e['col'] for e in unique_cols_info)}**  \n"
            "The tool auto-matches column names — your existing master can use hyphens, underscores, "
            "or spaces (e.g. `short-name`, `short_name`, `Short Name` all match `short-name`)."
        )

    existing_uploaded = st.file_uploader(
        "Upload current master CSV (exported from DB)",
        type=["csv"],
        key="existing_master",
        label_visibility="collapsed"
    )

    existing_df = None
    if existing_uploaded:
        try:
            existing_df = pd.read_csv(existing_uploaded)

            # Show the raw column names from the DB export so user can verify
            with st.expander("🔍 Column names detected in existing master CSV"):
                st.write(existing_df.columns.tolist())

            existing_col_map_preview = build_col_map(existing_df.columns)
            st.success(f"✅ Existing master loaded — {len(existing_df):,} records, {len(existing_df.columns)} columns.")

            # Show which unique columns resolved successfully and which didn't
            matched_cols  = []
            missing_cols  = []
            for entry in unique_cols_info:
                norm = normalise_col(entry["col"])
                if norm in existing_col_map_preview:
                    actual = existing_col_map_preview[norm]
                    matched_cols.append(f"`{entry['col']}` → found as `{actual}`")
                else:
                    missing_cols.append(entry["col"])

            if matched_cols:
                st.info("**Unique columns matched in existing master:**\n" + "\n".join(f"- {m}" for m in matched_cols))
            if missing_cols:
                st.warning(
                    f"⚠️ These unique-key columns **could not be matched** in the existing master CSV and will be **skipped**: "
                    f"{', '.join(missing_cols)}  \n"
                    f"Check that your DB export includes these columns (any hyphen/underscore/space variant is fine)."
                )
        except Exception as e:
            st.error(f"Could not read existing master file: {e}")
            existing_df = None

    st.divider()

    # ── RESULTS ───────────────────────────────────────────
    if uploaded:
        try:
            df = pd.read_csv(uploaded)
        except Exception as e:
            st.error(f"Could not read file: {e}")
            st.stop()

        st.subheader(f"4 · Results  {'(Create Mode)' if upload_mode_key == 'create' else '(Update Mode)'}")

        with st.spinner("Running validation..."):
            errors_df = run_validation(df, schema_def, upload_mode=upload_mode_key)

        # ── Schema validation metrics ─────────────────────
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total rows",      len(df))
        m2.metric("Schema errors",   len(errors_df))
        m3.metric("Columns checked", len(columns_def))
        m4.metric("Schema status",   "✅ PASSED" if len(errors_df) == 0 else "❌ FAILED")

        st.divider()

        if len(errors_df) == 0:
            st.success("🎉 No schema errors found!")
        else:
            st.error(f"Found **{len(errors_df)} schema error(s)**. See details below.")

            st.subheader("Issue summary")
            summary_tbl = errors_df["Issue"].value_counts().reset_index()
            summary_tbl.columns = ["Issue", "Count"]
            summary_tbl.insert(0, " ", summary_tbl["Issue"].map(lambda x: ISSUE_ICON.get(x, "⚪")))
            st.dataframe(summary_tbl, hide_index=True, use_container_width=True)

            st.subheader("Detailed error list")
            fc1, fc2 = st.columns(2)
            with fc1:
                f_issue = st.multiselect("Filter by issue type",
                    options=errors_df["Issue"].unique().tolist(),
                    default=errors_df["Issue"].unique().tolist())
            with fc2:
                f_col = st.multiselect("Filter by column",
                    options=errors_df["Column"].unique().tolist(),
                    default=errors_df["Column"].unique().tolist())

            filtered = errors_df[
                errors_df["Issue"].isin(f_issue) &
                errors_df["Column"].isin(f_col)
            ]
            st.dataframe(filtered, hide_index=True, use_container_width=True, height=340)

            buf = io.StringIO()
            filtered.to_csv(buf, index=False)
            st.download_button(
                "⬇️ Download error report (CSV)",
                data=buf.getvalue(),
                file_name=f"{schema_name.replace(' ', '_')}_errors.csv",
                mime="text/csv"
            )

        # ── Existing Master Conflict Section ──────────────
        # Store conflict indices here so build_corrected_file can reuse them
        existing_conflict_indices = set()

        if existing_df is not None:
            st.divider()
            st.subheader("Existing master conflict check")

            with st.spinner("Checking against existing master..."):
                conflict_df, clean_df, conflict_detail, col_warnings = run_existing_master_check(
                    df, existing_df, schema_def
                )
                # Save 0-based indices of conflicting rows for later use
                existing_conflict_indices = set(conflict_df.index.tolist())

            # Show any column matching warnings
            for warn in col_warnings:
                st.warning(f"⚠️ Column skipped during master check: {warn}")

            em1, em2, em3 = st.columns(3)
            em1.metric("Rows in upload",        len(df))
            em2.metric("Conflicts with master", len(conflict_df),
                       delta=f"-{len(conflict_df)}" if len(conflict_df) else None,
                       delta_color="inverse")
            em3.metric("Safe to upload",        len(clean_df))

            if len(conflict_df) == 0:
                st.success("✅ No conflicts with existing master — all rows are new unique records.")
            else:
                st.error(
                    f"**{len(conflict_df)} row(s)** in your upload already exist in the current master "
                    f"on a unique key column. These will cause duplicate errors if uploaded as-is."
                )
                st.markdown("**Conflict detail**")
                st.dataframe(conflict_detail, hide_index=True, use_container_width=True, height=280)

                buf2 = io.StringIO()
                conflict_detail.to_csv(buf2, index=False)
                st.download_button(
                    "⬇️ Download conflict report (CSV)",
                    data=buf2.getvalue(),
                    file_name=f"{schema_name.replace(' ', '_')}_master_conflicts.csv",
                    mime="text/csv",
                    key="dl_conflicts"
                )

        # ── Auto-Corrected File Section ───────────────────
        st.divider()
        st.subheader("✨ Auto-corrected file")
        st.caption(
            "Download a clean, corrected CSV with all problem rows removed — "
            "schema error rows, master conflict rows, and internal duplicates are all stripped out. "
            "This file is ready for bulk upload."
        )

        if st.button("🛠️ Generate corrected file", type="primary"):
            with st.spinner("Building corrected file..."):
                corrected_df, correction_summary = build_corrected_file(
                    df, schema_def, errors_df,
                    existing_conflict_indices=existing_conflict_indices
                )

            cs1, cs2, cs3, cs4 = st.columns(4)
            cs1.metric("Original rows",               len(df))
            cs2.metric("Removed (schema errors)",     correction_summary["rows_removed_schema_errors"])
            cs3.metric("Removed (master conflicts)",  correction_summary["rows_removed_master_conflicts"])
            cs4.metric("Removed (internal dups)",     correction_summary["rows_removed_internal_duplicates"])

            st.success(f"✅ Corrected file ready — **{correction_summary['final_row_count']} rows** retained.")

            if correction_summary["final_row_count"] == 0:
                st.warning("⚠️ All rows were removed. Please review your data — nothing would be uploaded.")
            else:
                st.markdown("**Preview (first 10 rows)**")
                st.dataframe(corrected_df.head(10), hide_index=True, use_container_width=True)

                buf3 = io.StringIO()
                corrected_df.to_csv(buf3, index=False)
                st.download_button(
                    "⬇️ Download corrected file (CSV)",
                    data=buf3.getvalue(),
                    file_name=f"{schema_name.replace(' ', '_')}_corrected.csv",
                    mime="text/csv",
                    key="dl_corrected"
                )

    else:
        st.info("👆 Upload a CSV file above to start validation.")


# ─────────────────────────────────────────────────────────
# TAB 2 — SCHEMA MANAGER
# ─────────────────────────────────────────────────────────

with tab_manage:
    st.title("Schema Manager")
    st.caption("Create, view, import, and export schemas — no code editing required.")

    saved_schemas = load_saved_schemas()

    mgr_l, mgr_r = st.columns([1, 1])

    with mgr_l:
        st.subheader("All schemas")
        all_s = get_all_schemas()

        if all_s:
            for sname, sdef in all_s.items():
                is_builtin = sname in BUILTIN_SCHEMAS
                label      = f"{'🔒 ' if is_builtin else ''}{sname}  —  {len(sdef.get('columns', {}))} columns"
                with st.expander(label):
                    for cname, crules in sdef.get("columns", {}).items():
                        t      = crules.get("type", "varchar")
                        req    = "required" if not crules.get("nullable", True) else "nullable"
                        detail = ""
                        if t == "varchar":
                            detail = f", max {crules.get('max_length', 255)}"
                        elif t == "enum":
                            vals   = crules.get("allowed_values", [])
                            detail = f": {', '.join(str(v) for v in vals)}"
                        elif t == "foreign_key":
                            detail = f", {len(crules.get('reference_values', []))} ref values"
                        st.markdown(f"- **{cname}** `{t}`{detail} · {req}")

                    if not is_builtin:
                        if st.button(f"🗑️ Delete '{sname}'", key=f"del_{sname}"):
                            del saved_schemas[sname]
                            save_schemas_to_file(saved_schemas)
                            st.success(f"Deleted '{sname}'")
                            st.rerun()
        else:
            st.info("No schemas yet.")

        st.divider()
        st.markdown("**Export all schemas**")
        export_blob = json.dumps(
            {n: {"schema_name": n, "columns": d.get("columns", {})}
             for n, d in all_s.items()},
            indent=2
        )
        st.download_button("⬇️ Export all schemas (JSON)", data=export_blob,
            file_name="schemas_export.json", mime="application/json")

    with mgr_r:
        create_tab, import_tab = st.tabs(["➕ Create new", "📥 Import JSON"])

        with create_tab:
            new_name = st.text_input("Master name", placeholder="e.g. Schedule Master")

            if "nc" not in st.session_state:
                st.session_state.nc = []

            with st.container(border=True):
                st.markdown("**Add a column**")
                a1, a2 = st.columns(2)
                with a1:
                    cin_name = st.text_input("Column name", placeholder="e.g. schedule-type", key="cin_name")
                with a2:
                    cin_type = st.selectbox("Type", key="cin_type",
                        options=["varchar", "int", "timestamp", "boolean", "enum", "foreign_key"])

                cin_max_len  = None
                cin_allowed  = []
                cin_ref_vals = []

                if cin_type == "varchar":
                    cin_max_len = st.number_input("Max length (characters)",
                        min_value=1, max_value=65535, value=255, key="cin_max")
                elif cin_type == "enum":
                    raw_enum    = st.text_input("Allowed values — comma separated",
                        placeholder="H, G, X, SOS", key="cin_enum")
                    cin_allowed = [v.strip() for v in raw_enum.split(",") if v.strip()]
                    if cin_allowed:
                        st.caption(f"Detected: {cin_allowed}")
                elif cin_type == "foreign_key":
                    raw_fk       = st.text_area("Reference values — one per line",
                        placeholder="REF001\nREF002", key="cin_fk", height=80)
                    cin_ref_vals = [v.strip() for v in raw_fk.splitlines() if v.strip()]
                    if cin_ref_vals:
                        st.caption(f"{len(cin_ref_vals)} reference values loaded")

                b1, b2, b3 = st.columns(3)
                with b1: cin_nullable  = st.checkbox("Nullable",  value=True,  key="cin_null")
                with b2: cin_unique    = st.checkbox("Unique",    value=False, key="cin_uniq")
                with b3: cin_ci_unique = st.checkbox("CI Unique", value=False, key="cin_ci",
                    help="Case-insensitive uniqueness check")

                if st.button("➕ Add column", use_container_width=True, key="btn_add_col"):
                    if not cin_name.strip():
                        st.warning("Enter a column name.")
                    else:
                        rule = {
                            "type":                    cin_type,
                            "nullable":                cin_nullable,
                            "unique":                  cin_unique,
                            "case_insensitive_unique": cin_ci_unique,
                        }
                        if cin_type == "varchar":
                            rule["max_length"]       = int(cin_max_len)
                        elif cin_type == "enum":
                            rule["allowed_values"]   = cin_allowed
                        elif cin_type == "foreign_key":
                            rule["reference_values"] = cin_ref_vals

                        st.session_state.nc.append({"name": cin_name.strip(), "rules": rule})
                        st.success(f"Column '{cin_name.strip()}' added.")

            if st.session_state.nc:
                st.markdown(f"**Columns in new schema ({len(st.session_state.nc)})**")
                for i, col in enumerate(st.session_state.nc):
                    r1, r2 = st.columns([5, 1])
                    with r1:
                        t      = col['rules']['type']
                        detail = ""
                        if t == "varchar":
                            detail = f", max {col['rules'].get('max_length', 255)}"
                        elif t == "enum":
                            detail = f": {', '.join(str(v) for v in col['rules'].get('allowed_values', []))}"
                        elif t == "foreign_key":
                            detail = f", {len(col['rules'].get('reference_values', []))} refs"
                        st.markdown(f"`{col['name']}` — **{t}**{detail}")
                    with r2:
                        if st.button("✕", key=f"rm_{i}"):
                            st.session_state.nc.pop(i)
                            st.rerun()

                st.divider()
                if st.button("💾 Save schema", type="primary", use_container_width=True):
                    if not new_name.strip():
                        st.warning("Enter a master name first.")
                    else:
                        new_def = {"columns": {col["name"]: col["rules"] for col in st.session_state.nc}}
                        saved_schemas[new_name.strip()] = new_def
                        if save_schemas_to_file(saved_schemas):
                            st.success(f"✅ Schema '{new_name}' saved!")
                            st.session_state.nc = []
                            st.rerun()
                        else:
                            st.error("Save failed — check file write permissions.")

        with import_tab:
            st.markdown("Paste a JSON schema (exported from this tool, or hand-crafted).")
            st.code('''{
  "schema_name": "Schedule Master",
  "columns": {
    "name": {
      "type": "varchar",
      "max_length": 100,
      "nullable": false,
      "unique": false,
      "case_insensitive_unique": false
    },
    "schedule-type": {
      "type": "enum",
      "allowed_values": ["H", "G", "X", "SOS"],
      "nullable": false,
      "unique": false,
      "case_insensitive_unique": false
    }
  }
}''', language="json")

            json_paste = st.text_area("Paste JSON here", height=180, key="json_import")

            if st.button("📥 Import schema", use_container_width=True):
                try:
                    parsed      = json.loads(json_paste)
                    import_name = parsed.get("schema_name", "").strip()
                    import_cols = parsed.get("columns", {})
                    if not import_name:
                        st.error("JSON must include a 'schema_name' field.")
                    elif not import_cols:
                        st.error("JSON must include a 'columns' field with at least one column.")
                    else:
                        saved_schemas[import_name] = {"columns": import_cols}
                        if save_schemas_to_file(saved_schemas):
                            st.success(f"✅ Imported '{import_name}' successfully!")
                            st.rerun()
                except json.JSONDecodeError as e:
                    st.error(f"Invalid JSON: {e}")
