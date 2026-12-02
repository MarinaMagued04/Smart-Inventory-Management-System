
variable "region" {
  type    = string
  default = "eu-north-1" # Stockholm
}

variable "project" {
  type    = string
  default = "smart-inventory"
}

variable "vpc_cidr" {
  type    = string
  default = "10.0.0.0/16"
}

variable "instance_type" {
  type    = string
  default = "t3.small"
}

variable "my_ip_cidr" {
  type = string
}

variable "public_key_path" {
  type = string
}

variable "ecr_repos" {
  type    = list(string)
  default = ["inventory", "alerts", "dashboard"]
}
