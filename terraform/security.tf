resource "aws_security_group" "k3s" {
  name   = "${var.project}-k3s-sg"
  vpc_id = aws_vpc.main.id

  ingress {
    description = "SSH from my IP only"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.my_ip_cidr, "197.46.255.190/32"]
  }

  ingress {
    description = "Kubernetes API from my IP only"
    from_port   = 6443
    to_port     = 6443
    protocol    = "tcp"
    cidr_blocks = [var.my_ip_cidr, "197.46.255.190/32"]
  }

  ingress {
    description = "HTTP for the dashboard"
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    description = "Dashboard NodePort"
    from_port   = 30080
    to_port     = 30080
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1" # the server may reach anywhere
    cidr_blocks = ["0.0.0.0/0"]
  }
}
