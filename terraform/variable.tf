variable "region" {
  description = "AWS Region"
  default     = "ap-south-1"
}

variable "instance_type" {
  description = "EC2 instance type for Jenkins"
  default     = "t3.medium"  # t3.micro is too small for Jenkins + Docker builds
}

variable "key_name" {
  description = "EC2 key pair name for SSH access (optional). If empty, no key pair will be associated."
  type        = string
  default     = ""
}

variable "eks_cluster_name" {
  description = "EKS Cluster Name"
  default     = "todolist-cluster"
}

variable "eks_cluster_region" {
  description = "EKS Cluster Region"
  default     = "ap-south-1"
}

variable "domain_name" {
  description = "Custom domain name for Route 53 (e.g., share-task.xyz)"
  type        = string
  default     = "share-task.xyz"
}

variable "ingress_lb_dns_name" {
  description = "DNS name of the ingress load balancer that serves the application"
  type        = string
  default     = "ac652c5b8c6604be28f579f644e6e12a-373f85aae2ba97a2.elb.ap-south-1.amazonaws.com"
}

variable "ingress_lb_zone_id" {
  description = "Canonical hosted zone ID of the ingress load balancer for Route 53 alias records"
  type        = string
  default     = "ZVDDRBQ08TROA"
}
