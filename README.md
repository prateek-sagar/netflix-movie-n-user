# Netflix Movie N User

Data pipeline for analyzing Netflix Prize movie and user data using Google Cloud Platform.

## Overview

This project ingests Netflix Prize data, loads it to Google Cloud Storage and BigQuery, and transforms it into analytical datasets using dbt.

## Data Source

The [Netflix Prize dataset](https://www.netflixprize.com/) contains:
- 100 million+ movie ratings
- 17,770 movies
- 480,189 users

## Architecture

```
Netflix Prize Data → GCS (main.py) → BigQuery (load.py) → dbt Transformations
```

## Tech Stack

- **Python 3.11+**: Data loading and orchestration
- **PySpark**: ETL processing
- **Terraform**: Infrastructure as code (GCS buckets)
- **GCS**: Data lake storage
- **BigQuery**: Data warehouse
- **dbt**: Data transformations

## Setup

1. Create and activate virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows
```

2. Install dependencies:
```bash
uv sync
```

3. Download Netflix Prize data from Kaggle:
   - combined_data_1.txt to combined_data_4.txt
   - movie_titles.csv
   - qualifying.txt
   - probe.txt
   - Place in: `data/netflix-prize/`

4. Configure GCP credentials:
   - Place service account JSON key in `keys/`
   - Set `GOOGLE_APPLICATION_CREDENTIALS` env var

## Workflow

### 1. Upload to GCS
```bash
python main.py
```

### 2. Load to BigQuery
```bash
python load.py
```

### 3. dbt Transformations
```bash
cd movie_n_user
dbt deps          # Install dependencies
dbt seed          # Load seed files
dbt run           # Run models
dbt test          # Run tests
dbt docs generate # Generate documentation
dbt build         # Full build
```

## Infrastructure (Terraform)

Create GCS buckets for data storage:
```bash
terraform init
terraform plan
terraform apply
```

Buckets created:
- `netflix-{env}-raw`: Raw Netflix Prize data
- `netflix-{env}-staging`: Intermediate data
- `netflix-{env}-warehouse`: Transformed data
- `netflix-{env}-logs`: Pipeline logs

## Project Structure

```
netflix-movie-n-user/
├── main.py              # GCS upload script
├── load.py              # BigQuery load script (PySpark)
├── main.tf              # Terraform infrastructure
├── data/                # Netflix Prize data
├── keys/                # GCP credentials
└── movie_n_user/        # dbt project
    ├── models/          # dbt models
    ├── macros/          # Custom Jinja macros
    ├── seeds/           # CSV seed data
    └── tests/           # Schema tests
```

## BigQuery Schema

- **netflix_raw.movies**: movie_id, year, title
- **netflix_raw.ratings**: movie_id, customer_id, rating, date

## License

MIT
