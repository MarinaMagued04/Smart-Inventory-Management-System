output "ecr_repository_urls" {
  value = { for k, r in aws_ecr_repository.repos : k => r.repository_url }
}

output "ec2_public_ip" {
  value = aws_instance.k3s.public_ip
}

output "vpc_id" {
  value = aws_vpc.main.id
}

output "artifacts_bucket" {
  value = aws_s3_bucket.artifacts.bucket
}
