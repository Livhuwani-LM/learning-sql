# Netflix Dataset — MySQL Edition

A follow-up to my original [Netflix data cleaning project](#) (pandas/Python), this version loads the cleaned dataset into a normalized **MySQL** database instead of working from a single flat CSV, then uses SQL to answer the same kinds of questions a flat-file/pandas approach would.

## Why this project

The original project cleaned and explored the data entirely in pandas. This version asks: what changes when the data lives in a proper relational database instead of one big spreadsheet? The answer is mostly about *structure* — a single title can have multiple genres and multiple directors, and a flat CSV has to repeat data or cram multiple values into one cell to represent that. A relational database lets you model that properly.

## Database design

Five tables, normalized around the many-to-many relationships in the data:

- **titles** — one row per show/movie (show_id, type, title, cast, country, date_added, release_year, rating, duration, description)
- **genres** — every unique genre, one row each
- **directors** — every unique director, one row each
- **title_genres** — junction table linking titles to genres (a title can have several genres)
- **title_directors** — junction table linking titles to directors (a title can have several directors, or none)

This avoids duplicating genre/director names across thousands of rows and makes it possible to ask questions like "which genre appears most often" with a simple `JOIN` + `GROUP BY`, instead of parsing comma-separated text every time.

## Tech stack

- **MySQL 8.0** — database
- **Python 3.14** — data loading
- **pandas** — reading and reshaping the cleaned CSV before insert
- **mysql-connector-python** — Python ↔ MySQL connection

## Project structure

```
.
├── load_netflix_data.py    # Loads the cleaned CSV into MySQL
├── schema.sql              # CREATE TABLE statements for all 5 tables
├── queries.sql             # Analysis queries used for the findings below
└── README.md
```

## Setup

1. Install MySQL Server and create a database:
   ```sql
   CREATE DATABASE netflix_db;
   ```
2. Run `schema.sql` to create the tables.
3. Install the Python dependencies:
   ```
   pip install pandas mysql-connector-python
   ```
4. Update the password and CSV path in `load_netflix_data.py`, then run:
   ```
   python load_netflix_data.py
   ```

The script clears out old data and reloads everything fresh each time it runs, so it's safe to re-run.

## Dataset

~8,800 Netflix titles (movies and TV shows), with around 5,000 unique directors and 42 distinct genres, sourced from the standard Kaggle Netflix Movies and TV Shows dataset.

## Findings

**Most common genres:**

| Genre | Titles |
|---|---|
| International Movies | 2,752 |
| Dramas | 2,427 |
| Comedies | 1,674 |
| International TV Shows | 1,351 |
| Documentaries | 869 |

**Most prolific directors:**

| Director | Titles |
|---|---|
| Rajiv Chilaka | 22 |
| Jan Suter | 21 |
| Raúl Campos | 19 |
| Marcus Raboy | 16 |
| Suhas Kadav | 16 |

International content dominates the catalogue by a wide margin, and the top directors are mostly known for high-volume animated/kids series (Rajiv Chilaka directs the *Chhota Bheem* franchise) rather than auteur filmmakers — a single hit series can produce far more "titles" than one feature film, which skews this kind of count.

## Challenges & what I learned

A few real data-quality issues came up while loading this, each a useful lesson in working with messy real-world data:

- **Missing values becoming the string `"nan"`** — pandas' `NaN` doesn't always convert cleanly to SQL `NULL`; values had to be checked and converted individually right before insertion.
- **Accent-insensitive duplicate names** — MySQL's default collation treats `"Polański"` and `"Polanski"` as the same value for uniqueness, even though Python sees them as different strings. This caused duplicate-key errors that needed a "look up the existing row instead of failing" fallback.
- **Repeated values within a single row** — a few titles listed the same director or genre twice in one field, which needed de-duplicating before inserting into the junction tables.

## Possible next steps

- Normalize `cast` and `country` into their own tables (currently kept as plain text)
- Build a small dashboard (e.g. with Python + matplotlib, or a BI tool) on top of the analysis queries
- Compare query performance against the equivalent pandas operations on the flat CSV
