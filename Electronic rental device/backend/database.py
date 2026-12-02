from sqlalchemy import create_engine

DATABASE_URL = "mysql+pymysql://root:********@localhost/electronic_rental"

engine = create_engine(DATABASE_URL)

print("Database connection setup successful")
 