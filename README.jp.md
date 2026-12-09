# AWS 予約アプリ｜Terraform と GitHub Actions

**Languages:** [English](README.md) | [日本語](README.jp.md)

## 概要

日付と空いている時間を選び、サンプルの連絡先を入力して予約するデモアプリです。予約が完了すると、選んだ時間の表示が **Available** から **Booked** に変わります。

[デモを開く](https://d1vaf2916iwo8y.cloudfront.net)

## 仕組み

[![AWS の構成と GitHub Actions の CI/CD](images/Architecture.jpeg)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/Architecture.jpeg)

1. CloudFront が非公開の S3 バケットから予約ページを配信します。
2. 日付を選ぶと、API Gateway 経由で Python の Lambda 関数が DynamoDB の予約状況を取得します。
3. 予約確定時は、DynamoDB の条件付き書き込みで同じ日時への二重予約を防ぎます。すでに予約済みの場合、API は `409 Conflict` を返します。

## GitHub Actions の CI/CD

- **CI** は `infra` と `bootstrap` の Terraform コードの書式と構成を検証します。
- **CD** は `DEPLOY_TO_AWS=true` の場合、`main` へのプッシュまたは手動実行で動作します。OIDC で AWS の一時認証情報を取得し、Terraform の plan と apply を実行します。その後、サイトを S3 にアップロードし、CloudFront のキャッシュを無効化します。

[実行結果 #4](https://github.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/actions/runs/48217821932)

## スクリーンショット

画像をクリックすると、元のサイズで表示できます。

| | |
| --- | --- |
| **1. 予約可能な時間**<br>[![Available times](images/1%20Available%20times.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/1%20Available%20times.png) | **2. 予約完了**<br>[![Booking confirmed](images/2%20Booking%20confirmed.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/2%20Booking%20confirmed.png) |
| **3. API Gateway**<br>[![API Gateway](images/3%20API%20Gateway.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/3%20API%20Gateway.png) | **4. Lambda**<br>[![Lambda](images/4%20Lambda.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/4%20Lambda.png) |
| **5. DynamoDB**<br>[![DynamoDB](images/5%20DynamoDB.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/5%20DynamoDB.png) | **6. CloudFront**<br>[![CloudFront](images/6%20CloudFront.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/6%20CloudFront.png) |
| **7. GitHub Actions**<br>[![GitHub Actions](images/7%20GitHub%20Actions.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/7%20GitHub%20Actions.png) | **8. Terraform**<br>[![Terraform](images/8%20Terraform.png)](https://raw.githubusercontent.com/krishfemto/AWS-Appointment-Booking-App-with-Terraform-and-GitHub/main/images/8%20Terraform.png) |

## ローカルで実行する

```bash
python -m http.server 8080 --directory web
```

`http://localhost:8080` を開きます。ローカルデモの予約はブラウザー内に保存されます。AWS 版では DynamoDB に保存されます。

## 補足

予約枠はデモ用の固定スケジュールです。ログイン、キャンセル、決済、メール通知には対応していません。AWS にデプロイすると利用料金が発生する場合があります。

## 作成者

Krishna — [GitHub](https://github.com/krishfemto)
