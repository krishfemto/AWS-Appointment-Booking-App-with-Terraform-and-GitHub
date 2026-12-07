variable "aws_region" {
  description = "AWS region for this environment."
  type        = string
  default     = "ap-northeast-1"
}

variable "environment" {
  description = "Environment name used in resource names and tags."
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "prod"], var.environment)
    error_message = "environment must be dev or prod."
  }
}

variable "project_name" {
  description = "Short lowercase prefix for AWS resource names."
  type        = string
  default     = "slotly-booking"

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,24}$", var.project_name))
    error_message = "Use 3-25 lowercase letters, numbers, or hyphens; start with a letter."
  }
}
