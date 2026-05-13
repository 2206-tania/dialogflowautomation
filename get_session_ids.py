from mysql.connector import connect, Error
from dotenv import dotenv_values

env_vars = dotenv_values(".env")

try:    
    # Establish the connection    
    connection = connect(
        host=env_vars.get("staging_db_host"),
        database=env_vars.get("staging_db_name"),
        user=env_vars.get("staging_db_user"),
        password=env_vars.get("staging_db_password"),
    )    
    if connection.is_connected():        
        print("Connected to MySQL database")        
    # # Create a cursor object        
    #     cursor = connection.cursor()        
    # # Execute a query        
    #     cursor.execute("SELECT * FROM `tbl_test_attempts` WHERE tpodID = 277420651 ORDER BY attemptDateTime DESC")        
    # # Fetch one result        
    #     record = cursor.fetchone()        
    #     print("You're connected to database: ", record)
except Error as e:    print("Error while connecting to MySQL", e)
finally:    
    if (connection.is_connected()):        
        # cursor.close()        
        connection.close()        
        print("MySQL connection is closed") 