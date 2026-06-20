import pandas as pd
import mysql.connector
import os

def clean(value):
    if pd.isna(value):
        return None
    return value

df = pd.read_csv(r"C:\Users\User\Documents\data cleaning project\data\cleaned\netflix_titles_cleaned.csv")

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.environ.get("MYSQL_ROOT_PASSWORD"),
    database="netflix_db"
)
cursor = conn.cursor()

cursor = conn.cursor()

# Clear out old data so each run starts fresh
cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
cursor.execute("TRUNCATE TABLE title_genres")
cursor.execute("TRUNCATE TABLE title_directors")
cursor.execute("TRUNCATE TABLE titles")
cursor.execute("TRUNCATE TABLE genres")
cursor.execute("TRUNCATE TABLE directors")
cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
conn.commit()
print("Cleared old data")
# 1. Insert all titles
insert_title = """
    INSERT INTO titles (show_id, type, title, cast, country, date_added,
                         release_year, rating, duration, description,
                         duration_value, duration_unit)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""
for _, row in df.iterrows():
    cursor.execute(insert_title, (
        clean(row['show_id']), clean(row['type']), clean(row['title']),
        clean(row['cast']), clean(row['country']), clean(row['date_added']),
        clean(row['release_year']), clean(row['rating']), clean(row['duration']),
        clean(row['description']), clean(row['duration_value']), clean(row['duration_unit'])
    ))
conn.commit()
print(f"Inserted {len(df)} titles")

def get_or_create(cursor, table, id_column, name):
    """Insert a name into a lookup table, or fetch its existing id if it's already there."""
    try:
        cursor.execute(f"INSERT INTO {table} (name) VALUES (%s)", (name,))
        return cursor.lastrowid
    except mysql.connector.IntegrityError:
        cursor.execute(f"SELECT {id_column} FROM {table} WHERE name = %s", (name,))
        return cursor.fetchone()[0]

# 2. Insert unique directors (skip true duplicates safely)
director_id = {}
directors = set()
for value in df['director'].dropna():
    for name in value.split(','):
        directors.add(name.strip())

for name in directors:
    director_id[name] = get_or_create(cursor, "directors", "director_id", name)
conn.commit()
print(f"Processed {len(directors)} directors")

# 3. Insert unique genres (skip true duplicates safely)
genre_id = {}
genres = set()
for value in df['listed_in'].dropna():
    for name in value.split(','):
        genres.add(name.strip())

for name in genres:
    genre_id[name] = get_or_create(cursor, "genres", "genre_id", name)
conn.commit()
print(f"Processed {len(genres)} genres")

# 4. Link titles to directors
for _, row in df.iterrows():
    if pd.notna(row['director']):
        seen_ids = set()
        for name in row['director'].split(','):
            name = name.strip()
            did = director_id[name]
            if did not in seen_ids:
                seen_ids.add(did)
                cursor.execute(
                    "INSERT INTO title_directors (show_id, director_id) VALUES (%s, %s)",
                    (row['show_id'], did)
                )
conn.commit()
print("Linked titles to directors")

# 5. Link titles to genres
for _, row in df.iterrows():
    if pd.notna(row['listed_in']):
        seen_ids = set()
        for name in row['listed_in'].split(','):
            name = name.strip()
            gid = genre_id[name]
            if gid not in seen_ids:
                seen_ids.add(gid)
                cursor.execute(
                    "INSERT INTO title_genres (show_id, genre_id) VALUES (%s, %s)",
                    (row['show_id'], gid)
                )
conn.commit()
print("Linked titles to genres")

cursor.close()
conn.close()
print("All done!")