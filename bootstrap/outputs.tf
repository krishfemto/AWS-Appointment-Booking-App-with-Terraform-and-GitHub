output "state_bucket_name" {
  description = "Use this bucket name when initializing the main Terraform backend."
  value       = aws_s3_bucket.terraform_state.bucket
}
