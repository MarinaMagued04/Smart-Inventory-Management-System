terraform {
  required_version = ">= 1.5.0" # minimum Terraform version
  required_providers {
    aws = {
      source  = "hashicorp/aws" # where to download the AWS plugin
      version = "~> 5.0"        # any 5.x release
    }
  }
}

provider "aws" {
  region = var.region # every resource goes in this region
  default_tags {      # tags added to every resource
    tags = {
      Project   = var.project
      ManagedBy = "terraform"
    }
  }
}
