import os
from pathlib import Path
from dataclasses import dataclass

from pyspark.sql import SparkSession, DataFrame
from pyspark.sql.functions import (
    when, regexp_replace, split, col,
    last, monotonically_increasing_id, to_date
)
from pyspark.sql.window import Window


# -------------------------
# CONFIG
# -------------------------
@dataclass
class Config:
    project_id: str
    dataset_id: str
    data_dir: Path
    credentials_path: str


# -------------------------
# SPARK SESSION FACTORY
# -------------------------
class SparkFactory:

    @staticmethod
    def create(app_name: str = "NetflixLoader") -> SparkSession:
        return (
            SparkSession.builder
            .appName(app_name)
            .config(
                "spark.jars.packages",
                "com.google.cloud.spark:spark-4.0-bigquery:0.44.1"
            )
            .getOrCreate()
        )


# -------------------------
# PARSERS
# -------------------------
class NetflixParser:

    def __init__(self, spark: SparkSession):
        self.spark = spark

    def parse_ratings(self, file_path: Path) -> DataFrame:
        df = self.spark.read.text(str(file_path))

        df = df.withColumn("index", monotonically_increasing_id())

        df = df.withColumn(
            "movie_id",
            when(col("value").endswith(":"), regexp_replace("value", ":$", "").cast("int"))
        )

        window = Window.orderBy("index").rowsBetween(Window.unboundedPreceding, 0)

        df = df.withColumn(
            "movie_id",
            last("movie_id", ignorenulls=True).over(window)
        )

        df = df.filter(
            col("value").isNotNull() &
            (col("value") != "") &
            (~col("value").endswith(":")) &
            col("value").contains(",")
        )

        df = df.withColumn("split_array", split(col("value"), ","))

        df = (
            df.withColumn("customer_id", col("split_array")[0].try_cast("int"))
              .withColumn("rating", col("split_array")[1].try_cast("int"))
              .withColumn("date", to_date(col("split_array")[2]))
              .drop("split_array", "value", "index")
        )

        return df

    def parse_movies(self, file_path: Path) -> DataFrame:
        df = (
            self.spark.read.csv(str(file_path), header=False, inferSchema=True)
            .toDF("movie_id", "year", "title")
        )

        return (
            df.withColumn("movie_id", col("movie_id").try_cast("int"))
              .withColumn("year", col("year").try_cast("int"))
        )


# -------------------------
# BIGQUERY LOADER
# -------------------------
class BigQueryLoader:

    def __init__(self, config: Config):
        self.config = config

    def write(self, df: DataFrame, table: str, mode: str = "append"):
        (
            df.write
            .format("bigquery")
            .option("project", self.config.project_id)
            .option("writeMethod", "direct")
            .mode(mode)
            .save(f"{self.config.project_id}.{self.config.dataset_id}.{table}")
        )


# -------------------------
# PIPELINE
# -------------------------
class NetflixPipeline:

    def __init__(self, config: Config):
        self.config = config
        self.spark = SparkFactory.create()
        self.parser = NetflixParser(self.spark)
        self.loader = BigQueryLoader(config)

    def load_movies(self):
        file_path = self.config.data_dir / "movie_titles.csv"

        print(f"Processing {file_path.name}")
        df = self.parser.parse_movies(file_path)

        print("Uploading movies...")
        self.loader.write(df, table="movies", mode="overwrite")

    def load_ratings(self):
        files = sorted(self.config.data_dir.glob("combined_data_*.txt"))

        for file_path in files:
            print(f"Processing {file_path.name}")
            df = self.parser.parse_ratings(file_path)

            print(f"Uploading {file_path.name}...")
            self.loader.write(df, table="ratings")

    def run(self):
        # self.load_movies()
        self.load_ratings()


# -------------------------
# ENTRY POINT
# -------------------------
def main():
    config = Config(
        project_id="netflix-movie-n-user",
        dataset_id="netflix_raw",
        data_dir=Path("data/netflix-prize"),
        credentials_path= os.getenv("GOOGLE_APPLICATION_CREDENTIALS"),
    )

    pipeline = NetflixPipeline(config)
    pipeline.run()


if __name__ == "__main__":
    main()