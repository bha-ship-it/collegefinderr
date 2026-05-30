# College Compass MVP

A production-oriented, dependency-free college discovery MVP built with a Python standard-library REST API, SQLite database, and responsive vanilla frontend.

## Features

- College listing, search, filters, sorting, and pagination
- College detail page with overview, courses, placements, and reviews
- Side-by-side comparison for up to 3 colleges, including saved comparisons
- Rank-based predictor tool using database-backed cutoffs
- Lightweight auth plus saved colleges

## Run

```powershell
python seed.py
python server.py
```

Then open `http://localhost:8000`.

Demo users are optional; you can sign up from the app. Data is stored in `college_compass.db`.
