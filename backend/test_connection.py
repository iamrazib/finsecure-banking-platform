from sqlalchemy import text

from app.db.session import engine


def test_connection():

    try:
        with engine.connect() as connection:

            result = connection.execute(
                text("SELECT DB_NAME()")
            )

            database_name = result.scalar_one()

            print("Database connection successful!")
            print(f"Connected database: {database_name}")

    except Exception as ex:

        print("Database connection failed!")
        print(str(ex))

        raise


if __name__ == "__main__":
    test_connection()