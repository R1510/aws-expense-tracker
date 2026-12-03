# AWS Expense Tracker

Serverless personal expense tracker on AWS — built as a resume project while learning cloud fundamentals.

## Architecture (Phase 1)

```
Client (curl / Postman / simple HTML)
        │
        ▼
   API Gateway  ──►  Lambda (Python)  ──►  DynamoDB
                           │
                           └──► CloudWatch Logs
```

**Later (optional):** S3 receipt uploads, Cognito auth, Terraform/CDK, GitHub Actions.

## What this proves on a resume

- API Gateway + Lambda (serverless APIs)
- DynamoDB (NoSQL data modeling)
- IAM least-privilege roles
- CloudWatch logging
- Clear, documented architecture decisions

## Prerequisites

1. [AWS Free Tier](https://aws.amazon.com/free/) account
2. [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html) installed and configured (`aws configure`)
3. Python 3.11+
4. (Optional) [Terraform](https://developer.hashicorp.com/terraform/install) for Phase 2

## Project layout

```
aws-expense-tracker/
├── src/
│   └── lambda/
│       ├── handler.py      # API entrypoint
│       ├── expenses.py     # create / list / get / delete
│       └── requirements.txt
├── infra/                  # Phase 2: Terraform (optional)
├── scripts/
│   └── deploy_manual.md    # Step-by-step AWS Console / CLI deploy
├── docs/
│   └── architecture.md
└── README.md
```

## Learning path

| Phase | Goal | Services |
|-------|------|----------|
| **1** | Working API | Lambda, API Gateway, DynamoDB, IAM, CloudWatch |
| **2** | Receipt images | S3 + pre-signed URLs |
| **3** | Auth | Cognito |
| **4** | Professional deploy | Terraform + GitHub Actions |

Start with Phase 1 only — finish and understand it before adding more.

## API (Phase 1)

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/expenses` | Create expense |
| `GET` | `/expenses` | List expenses |
| `GET` | `/expenses/{id}` | Get one expense |
| `DELETE` | `/expenses/{id}` | Delete expense |

### Create body example

```json
{
  "amount": 250.50,
  "category": "food",
  "description": "Lunch",
  "date": "2026-08-26"
}
```

## End-to-end test (recommended first)

1. Install AWS CLI and run `aws configure`
2. Follow **`scripts/TEST_E2E.md`**
3. Or run the Windows deploy script (creates resources + smoke test):

```powershell
cd C:\Users\KondapaneniRenuka\Projects\aws-expense-tracker
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\deploy_phase1.ps1
```

Push to GitHub only after POST/GET/DELETE work against your API URL.

## Resume bullet (draft)

> Built and deployed a serverless expense tracker on AWS using API Gateway, Lambda, DynamoDB, and IAM, with CloudWatch logging and documented architecture.
