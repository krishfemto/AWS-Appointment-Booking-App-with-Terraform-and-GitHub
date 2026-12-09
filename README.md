# AWS Appointment Booking App with Terraform and GitHub Actions

**Languages:** [English](README.md) | [日本語](README.jp.md)

## What is this?

This is a small appointment booking website. A customer chooses a date and an available time, enters sample contact details, and confirms the appointment. The time changes from **Available** to **Booked**.

[Open the live booking app](https://d1vaf2916iwo8y.cloudfront.net) · Use sample contact details.

A local demo is also available without an AWS account.

## How it works

[![AWS booking architecture and GitHub Actions CI/CD workflow](images/Architecture.jpeg)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/Architecture.jpeg)

1. The customer opens the booking page and chooses a date.
2. The page asks the API for the times on that date.
3. Lambda reads existing bookings from DynamoDB. The page shows each time as **Available** or **Booked**.
4. The customer selects an available time and confirms the booking.
5. Lambda tries to save the booking in DynamoDB. A conditional write allows only the first request to reserve that date and time.
6. The page shows the confirmation and marks the time **Booked**. If someone else reserved it first, the page asks the customer to choose another time.

### Example output

Before booking:

| Time | Status |
| --- | --- |
| 10:00 AM | Available |
| 10:30 AM | Available |
| 11:00 AM | Booked |

After booking 10:30 AM, the page shows **10:30 AM — Booked**. Refreshing the live AWS page keeps that result because the booking is stored in DynamoDB.

Successful booking response:

```json
{"message":"Booking confirmed.","date":"2026-12-15","time":"10:30"}
```

If the selected time was just booked by another request, the API returns `409 Conflict` and the page displays a message to choose another time.

## Tech used

- Terraform
- Amazon CloudFront and a private Amazon S3 bucket for the website
- Amazon API Gateway HTTP API
- AWS Lambda with Python
- Amazon DynamoDB
- IAM permissions limited to the app's needs
- GitHub Actions for CI/CD and OIDC for temporary AWS credentials

## CI/CD Workflow with GitHub Actions

The workflow has two parts: **CI checks the Terraform code**, and **CD deploys the app to AWS** after AWS access is configured.

1. A pull request or code push to `main` starts GitHub Actions.
2. **CI** checks Terraform formatting and validates the `infra` and `bootstrap` configurations. These checks have passed in this repository.
3. **CD** runs on `main` after a push or a manual workflow run when `DEPLOY_TO_AWS` is set to `true`.
4. Once AWS is configured, GitHub Actions uses OIDC to get temporary AWS access, runs Terraform plan and apply, uploads the website to S3, and refreshes CloudFront.

**Deployment status:** Terraform checks and AWS deployment passed in [GitHub Actions run #4](https://github.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/actions/runs/48217821932).

## Screenshots

Click an image to open it at full size.

| | |
| --- | --- |
| **1. Available times**<br>[![Available times](images/1%20Available%20times.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/1%20Available%20times.png) | **2. Booking confirmed**<br>[![Booking confirmed](images/2%20Booking%20confirmed.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/2%20Booking%20confirmed.png) |
| **3. API Gateway**<br>[![API Gateway](images/3%20API%20Gateway.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/3%20API%20Gateway.png) | **4. Lambda**<br>[![Lambda](images/4%20Lambda.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/4%20Lambda.png) |
| **5. DynamoDB**<br>[![DynamoDB](images/5%20DynamoDB.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/5%20DynamoDB.png) | **6. CloudFront**<br>[![CloudFront](images/6%20CloudFront.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/6%20CloudFront.png) |
| **7. GitHub Actions**<br>[![GitHub Actions](images/7%20GitHub%20Actions.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/7%20GitHub%20Actions.png) | **8. Terraform**<br>[![Terraform](images/8%20Terraform.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/8%20Terraform.png) |

## A few notes on how it's built

- The conditional DynamoDB write prevents two customers from booking the same date and time at once.
- The app uses a fixed sample schedule. It does not include sign-in, cancellations, payments, or email notifications.
- Local demo mode saves bookings in the current browser's local storage. Those demo bookings are not sent to AWS and are not shared with other browsers.
- When configured for AWS, the page uses API Gateway, Lambda, and DynamoDB instead.

## Running it yourself

You can view the booking flow locally without an AWS account:

```bash
python -m http.server 8080 --directory web
```

Then open `http://localhost:8080`, select a date and time, and confirm a sample booking. Refresh the page to see that the local demo booking remains in that browser.

## Notes

The AWS version creates cloud resources that may incur charges. Deploy it only in a development account, check AWS billing, and remove the app's resources when finished.

## Author

Krishna — [GitHub](https://github.com/krishfemto)
