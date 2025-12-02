Ali Masoumi
101360380

Video Link: https://youtu.be/6GD3DJdJlxI

Run Instructions:
    Prerequisites:
        Python 3.x installed
        PostgreSQL installed and running (with pgAdmin or psql available)
    
    Create the PostgreSQL database
        Database name: fitness_club
    
    Load the DDL.sql and DML.sql files into the databse and execute the script

    In .env update USERNAME and PASSWORD to match the PostgreSQL connection
        -> DATABASE_URL=postgresql://USERNAME:PASSWORD@localhost:5432/fitness_club
    
    Install Python dependencies
        Open cmd in the project root directory
        execute "python -m pip install -r requirements.txt"
    
    Run the program
        Open cmd in the project root directory
        execute "python -m app.main"
