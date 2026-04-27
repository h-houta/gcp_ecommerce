terraform {
  required_version = ">= 1.7"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.30"
    }
  }

  # Uncomment to use GCS backend for team use:
  # backend "gcs" {
  #   bucket = "ecommerce-terraform-state"
  #   prefix = "ecommerce-gcp-pipeline/terraform.tfstate"
  # }
}

provider "google" {
  project               = var.gcp_project
  region                = var.gcp_region
  user_project_override = true
  billing_project       = var.gcp_project

  default_labels = {
    project     = var.project_label
    environment = var.environment
    managed_by  = "terraform"
  }
}

data "google_project" "current" {}
