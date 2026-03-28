# Netflix Movie N User

A dbt (data build tool) project for analyzing Netflix movie and user data using BigQuery.

## Overview

This project transforms raw Netflix viewing and movie data into analytical datasets using dbt and BigQuery.

## Tech Stack

- **dbt**: Data transformation
- **BigQuery**: Data warehouse
- **Python 3.11+**: Runtime

## Setup

1. Create and activate virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows
```

2. Install dependencies:
```bash
pip install -r requirements.txt
# or
uv sync
```

3. Configure BigQuery credentials in `~/.dbt/profiles.yml`

## Project Structure

```
movie_n_user/
├── analyses/          # SQL analyses
├── macros/            # Custom Jinja macros
├── models/            # dbt models
│   └── example/       # Example models
├── seeds/             # CSV seed data
├── snapshots/         # dbt snapshots
└── tests/             # Schema tests
```

## Commands

```bash
dbt deps          # Install dependencies
dbt seed          # Load seed files
dbt run           # Run models
dbt test          # Run tests
dbt docs generate # Generate documentation
dbt build         # Full build
```

## License

MIT
