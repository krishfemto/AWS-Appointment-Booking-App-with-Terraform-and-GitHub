variable "aws_region" {
  description = "Region for the Terraform state bucket."
  type        = string
  default     = "ap-northeast-1"
}

variable "state_bucket_name" {
  description = "Globally unique name for the remote state bucket."
  type        = string
}
