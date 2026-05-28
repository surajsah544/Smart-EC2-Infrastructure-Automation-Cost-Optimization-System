# Smart EC2 Infrastructure Automation & Cost Optimization System

## Project Overview

One of the most common problems in cloud environments is leaving unused EC2 instances running unnecessarily, which increases AWS costs.

This project automates EC2 cost optimization using AWS serverless services. The system automatically identifies idle development EC2 instances, sends alerts, stops unused instances, restarts them during office hours, and stores activity logs in DynamoDB.

---

# Features

* Automatically detects idle EC2 instances
* Stops unused development servers
* Protects production servers using tags
* Sends email alerts before shutdown
* Automatically restarts servers during office hours
* Stores automation history in DynamoDB
* Creates monitoring logs in CloudWatch
* Runs automatically using EventBridge schedules

---

# AWS Services Used

* AWS Lambda
* Amazon EC2
* Amazon EventBridge
* Amazon CloudWatch
* Amazon SNS
* Amazon DynamoDB
* AWS IAM

---

# Architecture Workflow

EventBridge Scheduler
↓
Triggers Lambda Function
↓
Lambda checks EC2 CPU utilization
↓
Ignores Production Servers
↓
Sends SNS Email Alert
↓
Stops Idle EC2 Instances
↓
Stores Logs in DynamoDB
↓
CloudWatch stores execution logs

---

# Project Architecture Diagram

![Architecture Diagram](architecture/workflow-diagram.png)

---

# Tags Used

## Development Server

| Key         | Value       |
| ----------- | ----------- |
| Environment | Development |
| AutoStop    | True        |
| AutoStart   | True        |

---

## Production Server

| Key         | Value      |
| ----------- | ---------- |
| Environment | Production |

Production servers are excluded from automation.

---

# DynamoDB Table Structure

## Table Name

EC2OptimizationLogs

| Attribute        | Purpose           |
| ---------------- | ----------------- |
| InstanceId       | EC2 Instance ID   |
| Timestamp        | Action time       |
| InstanceName     | Name of instance  |
| CPUUtilization   | CPU usage         |
| Action           | STARTED / STOPPED |
| EstimatedSavings | Estimated savings |

---

# Lambda Functions

## 1. ec2-auto-stop

This Lambda function:

* Detects running EC2 instances
* Checks CPU utilization using CloudWatch
* Sends SNS alerts
* Stops idle development instances
* Saves records in DynamoDB

---

## 2. ec2-auto-start

This Lambda function:

* Finds stopped EC2 instances
* Starts instances with AutoStart=True tag
* Stores startup records in DynamoDB

---

# EventBridge Schedules

## Auto Stop Schedule

```bash id="r1m4xq"
rate(1 hour)
```

Runs every hour.

---

## Auto Start Schedule

```bash id="0nq9ax"
cron(30 3 * * ? *)
```

Runs daily at 9:00 AM IST.

---

# IAM Permissions Required

* AmazonEC2FullAccess
* AmazonSNSFullAccess
* AmazonDynamoDBFullAccess
* CloudWatchFullAccess

---

# How to Run the Project

## Step 1

Create Ubuntu EC2 instances.

---

## Step 2

Add required EC2 tags.

---

## Step 3

Create SNS topic and email subscription.

---

## Step 4

Create DynamoDB table.

---

## Step 5

Create IAM role and attach policies.

---

## Step 6

Deploy Lambda functions.

---

## Step 7

Create EventBridge schedules.

---

# Testing

## Idle Instance

Expected Result:

* SNS email sent
* EC2 instance stopped
* Record stored in DynamoDB

---

## Auto Start

Expected Result:

* EC2 instance starts automatically at 9 AM IST

---

# Future Improvements

* Slack notifications
* Terraform deployment
* Grafana dashboard
* QuickSight analytics
* Multi-region support
* AI-based optimization
* AWS Systems Manager integration

---

# Project Outcome

This project demonstrates:

* AWS serverless automation
* Cloud cost optimization
* Event-driven architecture
* Monitoring and logging
* Infrastructure governance
* Real-world DevOps practices

---

# Author

Suraj Sah

AWS Cloud & DevOps Enthusiast
