output "website_url" {
  description = "Public URL for the appointment booking website."
  value       = "https://${aws_cloudfront_distribution.website.domain_name}"
}

output "website_bucket" {
  description = "Private S3 bucket used to store website files."
  value       = aws_s3_bucket.website.bucket
}

output "cloudfront_distribution_id" {
  description = "CloudFront distribution ID for cache invalidations."
  value       = aws_cloudfront_distribution.website.id
}

output "api_url" {
  description = "HTTP API endpoint used by the website."
  value       = aws_apigatewayv2_api.booking.api_endpoint
}

output "bookings_table_name" {
  description = "DynamoDB table storing reservations."
  value       = aws_dynamodb_table.bookings.name
}
