resource "aws_ecr_repository" "repos" {
  for_each     = toset(var.ecr_repos) # one repository per name
  name         = "${var.project}/${each.key}"
  force_delete = true # destroy works even if images exist

  image_scanning_configuration {
    scan_on_push = true
  }
}
