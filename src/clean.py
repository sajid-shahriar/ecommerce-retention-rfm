# File: src/clean.py

import pandas as pd

ORDER_DATE_COLS = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]


def cleanOrders(orders: pd.DataFrame) -> pd.DataFrame:
    df = orders.copy()
    for col in ORDER_DATE_COLS:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    df['order_id'] = df['order_id'].astype("string")
    df['order_status'] = df['order_status'].astype('string')
    df['customer_id'] = df['customer_id'].astype('string')
    return df


def cleanCustomers(customers: pd.DataFrame) -> pd.DataFrame:
    df = customers.copy()

    if not df["customer_id"].is_unique:
        raise ValueError("Expected customer_id to be unique in customers table.")
    
    df["customer_id"] = df["customer_id"].astype("string")
    df["customer_unique_id"] = df["customer_unique_id"].astype("string")
    df["customer_zip_code_prefix"] = df["customer_zip_code_prefix"].astype("string")
    df["customer_city"] = df["customer_city"].astype("string")
    df["customer_state"] = df["customer_state"].astype("string")
    return df


def cleanOrderItems(orderItems: pd.DataFrame) -> pd.DataFrame:
    df = orderItems.copy()
    df["shipping_limit_date"] = pd.to_datetime(df["shipping_limit_date"], errors="coerce")
    df["order_item_id"] = pd.to_numeric(df["order_item_id"], errors="coerce").astype("Int64")
    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["freight_value"] = pd.to_numeric(df["freight_value"], errors="coerce")
    df['product_id'] = df['product_id'].astype('string')
    df['order_id'] = df['order_id'].astype('string')
    df['seller_id'] = df['seller_id'].astype('string')

    return df


def cleanOrderPayments(orderPayments: pd.DataFrame) -> pd.DataFrame:
    df = orderPayments.copy()
    df["order_id"] = df["order_id"].astype("string")
    df["payment_value"] = pd.to_numeric(df["payment_value"], errors="coerce")
    df["payment_sequential"] = pd.to_numeric(df["payment_sequential"], errors="coerce").astype("Int64")
    df["payment_installments"] = pd.to_numeric(df["payment_installments"], errors="coerce").astype("Int64")
    df['payment_type'] = df['payment_type'].astype('string')
    return df


def cleanPaymentComparison(mismatch: pd.DataFrame) -> pd.DataFrame:
    df = mismatch.copy()
    if df.index.name == "order_id" or "order_id" not in df.columns:
        df = df.reset_index()
    for col in ["item_sum", "freight_sum", "total_items","payment_sum", "payment_count", "mismatch"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df['order_id'] = df['order_id'].astype('string')
    return df


def cleanAllTables(
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    orderItems: pd.DataFrame,
    orderPayments: pd.DataFrame,
    mismatch: pd.DataFrame,
) -> dict[str, pd.DataFrame]:
    return {
        "orders": cleanOrders(orders),
        "customers": cleanCustomers(customers),
        "order_items": cleanOrderItems(orderItems),
        "order_payments": cleanOrderPayments(orderPayments),
        "order_payments_comparison": cleanPaymentComparison(mismatch),
    }