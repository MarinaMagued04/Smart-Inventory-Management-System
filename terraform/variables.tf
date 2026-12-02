variable "region" {
  type    = string
  default = "eu-north-1" # Stockholm
}

variable "project" {
  type    = string
  default = "smart-inventory" # prefix for all resource names
}

variable "vpc_cidr" {
  type    = string
  default = "10.0.0.0/16" # private address range of the network
}

variable "instance_type" {
  type    = string
  default = "t3.small" # small size, suited to the Free Plan
}

variable "my_ip_cidr" {
  type = string # read from terraform.tfvars
}

variable "public_key_path" {
  type = string # path to your .pub file
}

variable "ecr_repos" {
  type    = list(string)
  default = ["inventory", "alerts", "dashboard"]
}
