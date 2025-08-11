import pandas as pd
from sqlalchemy.orm import Session
from models.catalog import Catalog
from db.session import Base


def load_to_db(db: Session , df: pd.DataFrame , model: type(Base) , file_name: str):
    try:
        final_data = []

        for _, row in df.iterrows():
            # Convert DataFrame row to dictionary and adjust as needed
            row_dict = row.to_dict()

            # Map 'id' column in DataFrame to 'system_id' in the model
            if 'id' in row_dict:
                row_dict['source_id'] = row_dict.pop('id')

            if 'catalog_name' in row_dict:
                catalog = db.query(Catalog).filter(Catalog.name == row_dict['catalog_name']).first()
                row_dict['catalog_id'] = catalog.id

            # Add the source_name to the row
            row_dict['source_name'] = file_name

            # Create a model instance
            obj = model(**row_dict)
            final_data.append(obj)

        # Bulk add data for better performance
        db.bulk_save_objects(final_data)
        db.commit()

        print(f"Successfully loaded {len(final_data)} records from '{file_name}' into the {model.__tablename__} table.")

    except Exception as e:
        db.rollback()
        print(f"Error while loading data from {file_name}: {e}")
        raise e

