
import os
from pathlib import Path

import snowflake.connector
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(PROJECT_ROOT / ".env")


def get_connection():

    private_key_path = PROJECT_ROOT / os.environ[
        "SNOWFLAKE_PRIVATE_KEY_PATH"
    ]

    if not private_key_path.exists():
        raise FileNotFoundError(
            f"Private key not found: {private_key_path}"
        )

    connection_params = {
        "account": os.environ["SNOWFLAKE_ACCOUNT"],
        "user": os.environ["SNOWFLAKE_USER"],
        "role": os.environ["SNOWFLAKE_ROLE"],
        "warehouse": os.environ["SNOWFLAKE_WAREHOUSE"],
        "database": os.environ["SNOWFLAKE_DATABASE"],
        "schema": os.environ["SNOWFLAKE_SCHEMA"],
        "authenticator": "SNOWFLAKE_JWT",
        "private_key_file": str(private_key_path)
    }

    passphrase = os.getenv(
        "SNOWFLAKE_PRIVATE_KEY_PASSPHRASE"
    )

    if passphrase:
        connection_params[
            "private_key_file_pwd"
        ] = passphrase

    connection = snowflake.connector.connect(
        **connection_params
    )

    return connection


def main():

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                CURRENT_USER(),
                CURRENT_ROLE(),
                CURRENT_WAREHOUSE(),
                CURRENT_DATABASE(),
                CURRENT_SCHEMA()
        """)

        result = cursor.fetchone()

        print("Snowflake connection successful!")
        print("User:", result[0])
        print("Role:", result[1])
        print("Warehouse:", result[2])
        print("Database:", result[3])
        print("Schema:", result[4])

        cursor.close()

    finally:
        connection.close()


if __name__ == "__main__":
    main()
