terraform {
  required_version = ">= 1.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }

  backend "local" {
    path = "terraform.tfstate"
  }
}

provider "google" {
  project     = var.project_id
  region      = var.region
  credentials = file("keys/netflix-movie-n-user-03c148240116.json")
}

variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "region" {
  description = "GCP Region"
  type        = string
  default     = "us-central1"
}

variable "environment" {
  description = "Environment (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "bucket_prefix" {
  description = "Prefix for bucket names"
  type        = string
  default     = "netflix"
}

variable "lifecycle_rules" {
  description = "Enable lifecycle rules for data expiration"
  type        = bool
  
  default     = true
}

locals {
  common_labels = {
    project     = "netflix-movie-n-user"
    environment = var.environment
    managed_by  = "terraform"
  }
}

resource "google_storage_bucket" "raw_data" {
  name          = "${var.bucket_prefix}-${var.environment}-raw-${var.project_id}"
  location      = var.region
  storage_class = "STANDARD"

  labels = local.common_labels

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      age = 90
    }
    action {
      type = "Delete"
    }
  }

  lifecycle_rule {
    condition {
      age = 30
    }
    action {
      type          = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }

  lifecycle_rule {
    condition {
      age = 60
    }
    action {
      type          = "SetStorageClass"
      storage_class = "COLDLINE"
    }
  }
}

resource "google_storage_bucket" "staging" {
  name          = "${var.bucket_prefix}-${var.environment}-staging-${var.project_id}"
  location      = var.region
  storage_class = "STANDARD"

  labels = local.common_labels

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      age = 30
    }
    action {
      type = "Delete"
    }
  }
}

resource "google_storage_bucket" "warehouse" {
  name          = "${var.bucket_prefix}-${var.environment}-warehouse-${var.project_id}"
  location      = var.region
  storage_class = "STANDARD"

  labels = local.common_labels

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  lifecycle_rule {
    condition {
      age = 365
    }
    action {
      type          = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }
}

resource "google_storage_bucket" "logs" {
  name          = "${var.bucket_prefix}-${var.environment}-logs-${var.project_id}"
  location      = var.region
  storage_class = "STANDARD"

  labels = merge(local.common_labels, { type = "logs" })

  uniform_bucket_level_access = true

  lifecycle_rule {
    condition {
      age = 180
    }
    action {
      type = "Delete"
    }
  }
}

resource "google_storage_bucket_iam_member" "bigquery_staging" {
  bucket = google_storage_bucket.staging.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${var.bigquery_service_account}"
}

resource "google_storage_bucket_iam_member" "bigquery_warehouse" {
  bucket = google_storage_bucket.warehouse.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${var.bigquery_service_account}"
}

variable "bigquery_service_account" {
  description = "BigQuery service account email"
  type        = string
  sensitive   = true
}

output "raw_bucket" {
  description = "Raw data bucket name"
  value       = google_storage_bucket.raw_data.name
}

output "staging_bucket" {
  description = "Staging bucket name"
  value       = google_storage_bucket.staging.name
}

output "warehouse_bucket" {
  description = "Warehouse bucket name"
  value       = google_storage_bucket.warehouse.name
}

output "logs_bucket" {
  description = "Logs bucket name"
  value       = google_storage_bucket.logs.name
}
