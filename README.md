# AWS Appointment Booking App with Terraform and GitHub Actions

An interactive appointment booking website. A visitor chooses an available time, enters sample contact details, and confirms the booking. The app saves the reservation in DynamoDB; the selected time then appears as **Booked**, including after a page refresh.

This portfolio project demonstrates Terraform-managed AWS infrastructure and a GitHub Actions deployment workflow. It is intentionally different from a visitor counter or service-status page: the main result is a real booking transaction.

## What the user sees

1. Select a date and choose an available time.
2. Enter a name and email, then confirm.
3. See a booking confirmation and the time marked **Booked**.
4. Refresh the page; the booking remains saved.
5. If another request has already reserved that time, the app explains that it is no longer available.

Example API results:

```json
{"message":"Booking confirmed.","date":"2026-12-15","time":"10:30"}
```

If the same slot has already been reserved, the API returns `409 Conflict` and the page asks the visitor to choose another time.

## Architecture

```mermaid
flowchart LR
    Browser["Browser: booking page"] -->|"HTTPS"| CloudFront["CloudFront"]
    CloudFront -->|"static files"| S3["Private S3 website bucket"]
    Browser -->|"booking API request"| API["API Gateway HTTP API"]
    API --> Lambda["Python Lambda"]
    Lambda -->|"read or reserve slot"| DynamoDB["DynamoDB bookings table"]
    Lambda -->|"confirmation or unavailable"| API
    API --> Browser
```

Terraform creates the private website bucket, CloudFront distribution, HTTP API, Lambda function, DynamoDB table, IAM permissions, and Lambda log group. The Lambda uses a conditional DynamoDB write so two requests cannot reserve the same date and time.

This is a portfolio demo with a fixed sample schedule. It does not include sign-in, cancellations, payments, or email notifications. Use sample contact details rather than real personal information.

### Deployment workflow

```mermaid
flowchart LR
    Change["Code change"] --> PR["Pull request"]
    PR --> Checks["GitHub Actions: fmt and validate"]
    Checks --> Merge["Review and merge"]
    Merge --> Apply["Terraform apply"]
    Apply --> Publish["Publish Lambda and website"]
    Publish --> Live["Updated booking app"]
```

The workflow checks Terraform formatting and validity on pull requests. After a change is merged into `main`, GitHub Actions deploys only when the repository variable `DEPLOY_TO_AWS` is set to `true`. It then assumes an AWS role using OIDC, displays the Terraform plan in the Actions log, applies it, uploads the website, and refreshes the CloudFront cache. The run summary shows the deployed website URL.

## Technologies

- Terraform and the AWS provider
- Amazon S3 and CloudFront for private static website hosting
- Amazon API Gateway HTTP API and AWS Lambda (Python 3.12)
- Amazon DynamoDB with on-demand capacity and conditional writes
- GitHub Actions with AWS OIDC authentication

## Run the website locally

Local demo mode works in a browser without AWS. It stores demo bookings in that browser's local storage; cloud deployment uses DynamoDB instead.

From the repository root:

```bash
python -m http.server 8080 --directory web
```

Open `http://localhost:8080`. Choose a future date, reserve a time, and refresh to see the saved demo booking.

## Deploy to AWS

Deployment creates billable AWS resources. Use a personal development account, set a billing alert, and destroy the app when you finish experimenting.

### Prerequisites

- Terraform 1.10 or later
- AWS CLI with credentials for a development account
- An AWS role that trusts your GitHub repository through GitHub OIDC
- A globally unique S3 bucket name for Terraform state

### 1. Create the remote state bucket once

```bash
cd bootstrap
terraform init
terraform apply -var="state_bucket_name=your-unique-state-bucket-name"
cd ..
```

The bootstrap bucket has versioning, encryption, and public access blocked. Keep it after destroying the application because it contains Terraform state.

### 2. Initialize and apply the app infrastructure

```bash
cd infra
terraform init \
  -backend-config="bucket=your-unique-state-bucket-name" \
  -backend-config="key=slotly/dev/terraform.tfstate" \
  -backend-config="region=ap-northeast-1" \
  -backend-config="encrypt=true" \
  -backend-config="use_lockfile=true"
terraform plan -var="aws_region=ap-northeast-1" -var="environment=dev"
terraform apply -var="aws_region=ap-northeast-1" -var="environment=dev"
```

### 3. Upload the website

```bash
API_URL="$(terraform output -raw api_url)"
SITE_BUCKET="$(terraform output -raw website_bucket)"
DISTRIBUTION_ID="$(terraform output -raw cloudfront_distribution_id)"
printf 'window.APP_CONFIG = { apiBaseUrl: "%s" };\n' "$API_URL" > ../web/config.js
aws s3 sync ../web/ "s3://${SITE_BUCKET}" --delete
aws cloudfront create-invalidation --distribution-id "$DISTRIBUTION_ID" --paths "/*"
terraform output -raw website_url
```

### 4. Configure GitHub Actions

Add these repository secrets:

- `AWS_ROLE_TO_ASSUME`: IAM role ARN that trusts this repository's GitHub OIDC identity.
- `TF_STATE_BUCKET`: the state bucket created in step 1.

Add these repository variables (optional defaults are shown):

- `AWS_REGION`: `ap-northeast-1`
- `ENVIRONMENT`: `dev`
- `DEPLOY_TO_AWS`: `true` only after AWS OIDC and the Terraform state bucket are configured; otherwise omit it.

Start with the trust policy example in [`docs/github-oidc-trust-policy.json`](docs/github-oidc-trust-policy.json), replacing `ACCOUNT_ID`, `OWNER`, and `REPO`. Configure the IAM role to allow only this repository's `main` branch. Give that role only the AWS permissions needed to manage this project's resources and state. The workflow deploys after changes are merged into `main`.

## Screenshots

Add real screenshots from the running app to [`docs/screenshots/`](docs/screenshots/):

1. `01-available-times.png` — date selected, available time slots shown.
2. `02-booking-confirmed.png` — confirmation and the chosen slot marked booked.
3. `03-refresh-persistence.png` — same slot remains booked after refreshing.
4. `04-github-actions.png` — successful checks and deployment run.

The repository should contain screenshots of the actual app after implementation and deployment, not generated mockups.

## Cleanup

```bash
cd infra
terraform destroy -var="aws_region=ap-northeast-1" -var="environment=dev"
```

The remote state bucket is separate and protected from accidental deletion. Empty and remove it only when you no longer need the Terraform state history.

## Resume description

> Built a serverless appointment booking app on AWS using Terraform to provision CloudFront, S3, API Gateway, Lambda, DynamoDB, and least-privilege IAM. Implemented conditional booking writes to prevent double reservations and automated Terraform validation and deployment with GitHub Actions and OIDC.

Use this description after the project is implemented and the deployment workflow has been demonstrated.
