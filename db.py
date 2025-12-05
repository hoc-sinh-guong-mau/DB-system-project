
import urllib.parse
import pandas as pd
from sqlalchemy import create_engine, text


def get_engine():
    conn_str = urllib.parse.quote_plus(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=KHIL;"
        "DATABASE=Thuongmai;"
        "Trusted_Connection=yes;"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
    )
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={conn_str}")
    return engine


def run_query(sql: str, params: dict | None = None) -> pd.DataFrame:
    """Chạy SELECT đơn giản, trả về DataFrame."""
    engine = get_engine()
    with engine.connect() as conn:
        df = pd.read_sql(text(sql), conn, params=params)
    return df


def exec_proc_select(proc_name: str, params: dict) -> pd.DataFrame:
    """
    Gọi stored procedure trả về result set.
    params: dict -> sẽ chuyển thành danh sách tham số theo thứ tự.
    """
    engine = get_engine()
    placeholders = ",".join([f":p{i}" for i in range(len(params))])
    sql = text(f"EXEC {proc_name} {placeholders}")

    bind_params = {f"p{i}": v for i, v in enumerate(params.values())}

    with engine.connect() as conn:
        df = pd.read_sql(sql, conn, params=bind_params)
    return df


def exec_proc_non_query(proc_name: str, params: dict) -> None:
    """
    Gọi stored procedure INSERT/UPDATE/DELETE.
    """
    engine = get_engine()
    placeholders = ",".join([f":p{i}" for i in range(len(params))])
    sql = text(f"EXEC {proc_name} {placeholders}")
    bind_params = {f"p{i}": v for i, v in enumerate(params.values())}

    with engine.begin() as conn:
        conn.execute(sql, bind_params)


def exec_scalar(sql: str, params: dict | None = None):
    """Chạy 1 SELECT trả về 1 giá trị duy nhất (dùng cho function)."""
    engine = get_engine()
    with engine.connect() as conn:
        result = conn.execute(text(sql), params or {})
        row = result.fetchone()
        return row[0] if row else None
