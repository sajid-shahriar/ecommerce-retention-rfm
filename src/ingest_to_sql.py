import os
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

from sqlalchemy import BigInteger, Boolean, DateTime, Float, Integer, Numeric, String, text, create_engine

envPath = Path(__file__).resolve().parent.parent/".env"
load_dotenv(envPath)




def getEngine():
    url = os.environ["DATABASE_URL"]
    if not url:
            raise ValueError('Database url is missing')
    return create_engine(url)

def ingestCleanedTables(cleaned: dict[str, pd.DataFrame], ifExists: str = 'replace', schema : str = "rfm") -> None:
    engine = getEngine()

    tableSpecs : dict[str, dict] = {
        "orders": {
            "order_id" : String(64),
            "customer_id": String(64),
            "order_status" : String(32),
            "order_purchase_timestamp": DateTime(),
            "order_approved_at": DateTime(),
            "order_delivered_carrier_date" : DateTime(),
            "order_delivered_customer_date" : DateTime(),
            "order_estimated_delivery_date" : DateTime(),
        },
        "customers":{
            "customer_id" : String(64),
            "customer_unique_id" : String(64),
            "customer_zip_code_prefix": String(64),
            "customer_city" : String(100),
            "customer_state" : String(64),
        },
        "order_items":{
            "order_id" : String(64),
            "order_item_id" : Integer(),
            "product_id": String(64),
            "seller_id": String(64),
            "shipping_limit_date" : DateTime(),
            "price" : Numeric(10,2),
            "freight_value": Numeric(10, 2)
        },
        "order_payments": {
            "order_id" : String(64),
            "payment_sequential" : Integer(),
            "payment_type": String(),
            "payment_installments": Integer(),
            "payment_value": Numeric(10, 2)
        },
        "order_payments_comparison": {
            "order_id" : String(64),
            "item_sum" : Numeric(10,2),
            "freight_sum" : Numeric(10,2),
            "total_items" : Integer(),
            "payment_sum" : Numeric(10,2),
            "payment_count" : Integer(),
            "mismatch" : Numeric(10,2)
        }
    }

    with engine.begin() as connection:
        connection.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{schema}";'))

        print('started');
        for tableName, df in cleaned.items():
            print(f'table name: {tableName} ')
            fullDtype = tableSpecs.get(tableName, {})
            activeDtype = {col: sqlType for col, sqlType in fullDtype.items() if col in df.columns}

            for col in df.columns:
                if col not in activeDtype:
                    if pd.api.types.is_integer_dtype(df[col].dtype):
                        activeDtype[col] = BigInteger()

                    elif pd.api.types.is_float_dtype(df[col].dtype):
                                            activeDtype[col] = Float()

                    elif pd.api.types.is_datetime64_any_dtype(df[col].dtype):
                                            activeDtype[col] = DateTime()
                    elif pd.api.types.is_bool_dtype(df[col].dtype):
                                            activeDtype[col] = Boolean()

                    else:
                        activeDtype[col] = String()


            df.to_sql(
                    name = tableName,
                    schema=schema,
                    con = connection,
                    if_exists = ifExists,
                    index = False, 
                    dtype = activeDtype,
                    chunksize= 5000,
                    method = "multi"
            )

            print(f"loaded {len(df):,} rows into '{tableName}'")        



