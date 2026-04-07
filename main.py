from pathlib import Path
from google.cloud import storage
from google.api_core.retry import Retry
import os
from tqdm import tqdm


BUCKET_NAME = "netflix-dev-raw-netflix-movie-n-user"
LOCAL_DATA_DIR = Path("data/netflix-prize")
CREDENTIALS_PATH = os.getenv(
    "GOOGLE_APPLICATION_CREDENTIALS", "keys/netflix-movie-n-user-03c148240116.json"
)


def check_prerequisites():
    errors = []

    if not LOCAL_DATA_DIR.exists():
        errors.append(
            f"Data directory not found: {LOCAL_DATA_DIR}\n"
            "Please download Netflix Prize data from Kaggle:\n"
            "  https://www.kaggle.com/datasets/netflix-inc/netflix-prize-data\n"
            "  - combined_data_1.txt to combined_data_4.txt\n"
            "  - movie_titles.csv\n"
            "  - qualifying.txt\n"
            "  - probe.txt\n"
            "Place all files in: data/netflix-prize/"
        )
    elif not any(LOCAL_DATA_DIR.iterdir()):
        errors.append(f"Data directory is empty: {LOCAL_DATA_DIR}")

    if not Path(CREDENTIALS_PATH).exists():
        errors.append(
            f"Credentials file not found: {CREDENTIALS_PATH}\n"
            "Please download your GCP service account JSON key."
        )

    if errors:
        raise FileNotFoundError("\n\n".join(errors))


def format_size(size_bytes: int) -> str:
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.2f} TB"


def upload_to_gcs(
    local_path: Path, bucket_name: str, gcs_client: storage.Client
) -> str:
    file_size = local_path.stat().st_size
    print(f"\nUploading {local_path.name} ({format_size(file_size)})")

    bucket = gcs_client.bucket(bucket_name)
    blob = bucket.blob(local_path.name)

    chunk_size = 5 * 1024 * 1024  # 5MB
    blob.chunk_size = chunk_size

    retry = Retry(deadline=600)

    with open(local_path, "rb") as f:
        with blob.open("wb", retry=retry) as blob_file:
            with tqdm(
                total=file_size,
                unit="B",
                unit_scale=True,
                desc=local_path.name,
            ) as pbar:
                while True:
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break

                    blob_file.write(chunk)
                    pbar.update(len(chunk))

    print("Done")
    return f"gs://{bucket_name}/{local_path.name}"


def upload_netflix_data():
    print("=" * 50)
    print("Netflix Prize Data Upload to GCS")
    print("=" * 50)

    check_prerequisites()

    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(Path(CREDENTIALS_PATH).resolve())
    print(f"\nUsing credentials: {CREDENTIALS_PATH}")
    print(f"Uploading to bucket: {BUCKET_NAME}")
    print(f"Source directory: {LOCAL_DATA_DIR}\n")

    client = storage.Client()

    files = sorted([f for f in LOCAL_DATA_DIR.iterdir() if f.is_file()])
    print(f"Found {len(files)} file(s) to upload:\n")

    uploaded = []
    for file_path in files:
        gcs_uri = upload_to_gcs(file_path, BUCKET_NAME, client)
        uploaded.append(gcs_uri)

    print(f"\n{'=' * 50}")
    print(f"Upload complete! Total files: {len(uploaded)}")
    print(f"{'=' * 50}")


def main():
    upload_netflix_data()


if __name__ == "__main__":
    main()
