from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import etl.ingest , etl.transform , etl.load
from db.session import SessionLocal
from models.catalog import Catalog
from models.product import Product


# Define three modular functions for each ETL phase
def ingest_function(**kwargs):
    catalog_source = 'catalogs.csv'
    product_source = 'products.csv'

    # Load datasets separately
    kwargs['ti'].xcom_push(
        key='catalogs_df' , value=etl.ingest.load_data(f'source/{catalog_source}' , 'csv')
    )
    kwargs['ti'].xcom_push(
        key='products_df' , value=etl.ingest.load_data(f'source/{product_source}' , 'csv')
    )


def transform_function(**kwargs):
    # Fetch dataframes from XCom (shared variables between tasks)
    catalogs_df = kwargs['ti'].xcom_pull(key='catalogs_df')
    products_df = kwargs['ti'].xcom_pull(key='products_df')

    # Transform data
    transformed_catalogs_df = etl.transform.transform_data(catalogs_df , ['id' , 'name' , 'description'])
    transformed_products_df = etl.transform.transform_data(products_df , ['id' , 'name' , 'description' , 'category'] ,
                                                           ['price'])

    # Push transformed dataframes back to XCom
    kwargs['ti'].xcom_push(key='transformed_catalogs_df' , value=transformed_catalogs_df)
    kwargs['ti'].xcom_push(key='transformed_products_df' , value=transformed_products_df)


def load_function(**kwargs):
    # Fetch transformed dataframes from XCom
    transformed_catalogs_df = kwargs['ti'].xcom_pull(key='transformed_catalogs_df')
    transformed_products_df = kwargs['ti'].xcom_pull(key='transformed_products_df')

    # Load data into the database
    db_session = SessionLocal()
    etl.load.load_to_db(db_session , transformed_catalogs_df , Catalog , 'catalogs.csv')
    etl.load.load_to_db(db_session , transformed_products_df , Product , 'products.csv')
    db_session.close()


# Define the DAG
default_args = {
    'owner': 'airflow' ,
    'depends_on_past': False ,
    'retries': 1 ,
}

with DAG(
        dag_id="etl_pipeline_dag" ,
        default_args=default_args ,
        description="A DAG for the ETL pipeline" ,
        schedule_interval=None ,  # Triggered manually or externally
        start_date=datetime(2023 , 1 , 1) ,
        catchup=False ,
) as dag:
    # Define Python tasks for each ETL phase
    ingest_task = PythonOperator(
        task_id='ingest_task' ,
        python_callable=ingest_function ,
        provide_context=True ,  # Allows XCom for inter-task communication
    )

    transform_task = PythonOperator(
        task_id="transform_task" ,
        python_callable=transform_function ,
        provide_context=True ,
    )

    load_task = PythonOperator(
        task_id="load_task" ,
        python_callable=load_function ,
        provide_context=True ,
    )

    # Set task dependencies (Ingest -> Transform -> Load)
    ingest_task >> transform_task >> load_task