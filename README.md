# AWS Cost Optimizer 💰

A simple Python tool that helps you find unused AWS resources and save money on your cloud bills. Perfect for beginners who want to optimize their AWS costs!

## 📖 What Does This Tool Do?

This tool automatically scans your AWS account and finds resources that are costing you money but aren't being used effectively. It checks for:

1. **Underutilized EC2 Instances** - Virtual servers that are running but barely using any CPU (less than 5% usage)
2. **Unattached EBS Volumes** - Storage disks that aren't connected to any server
3. **Old Snapshots** - Backup copies older than 90 days that you might not need
4. **Unused Elastic IPs** - Static IP addresses that aren't being used

After scanning, it shows you:
- Which resources are wasting money
- How much you could save each month
- Recommended actions for each resource

## 🎯 Why Should You Use This?

- **Save Money**: Find resources you're paying for but not using
- **Easy to Use**: Just run one command and get a detailed report
- **Beginner Friendly**: No complex setup required
- **Automated**: Scans everything automatically - no manual checking needed

## 📋 Prerequisites

Before you start, make sure you have:

1. **Python 3.7 or higher** installed on your computer
   - Check by running: `python --version` or `python3 --version`
   - Download from: [python.org](https://www.python.org/downloads/)

2. **An AWS Account** with:
   - Access to EC2, CloudWatch, and EBS services
   - AWS credentials configured (see setup below)

3. **Basic Terminal/Command Line knowledge**
   - Don't worry if you're new to this - we'll guide you!

## 🚀 Installation

### Step 1: Clone or Download This Project

If you have git installed:
```bash
git clone <repository-url>
cd cost-optimizer
```

Or simply download the project folder to your computer.

### Step 2: Create a Virtual Environment (Recommended)

A virtual environment keeps your project's dependencies separate from other Python projects.

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You'll know it's activated when you see `(venv)` at the start of your command line.

### Step 3: Install Required Packages

```bash
pip install -r requirements.txt
```

This installs:
- `boto3` - AWS SDK for Python
- `tabulate` - For nice table formatting
- `python-dotenv` - For environment variables

## ⚙️ AWS Credentials Setup

Before running the tool, you need to configure your AWS credentials so the tool can access your AWS account.

### Option 1: AWS CLI (Recommended for Beginners)

1. **Install AWS CLI** if you haven't already:
   - Download from: [aws.amazon.com/cli](https://aws.amazon.com/cli/)

2. **Configure your credentials:**
   ```bash
   aws configure
   ```

3. **Enter your credentials when prompted:**
   - AWS Access Key ID: `[Your Access Key]`
   - AWS Secret Access Key: `[Your Secret Key]`
   - Default region: `us-east-1` (or your preferred region)
   - Default output format: `json`

### Option 2: Environment Variables

Set these in your terminal:

**On Windows (PowerShell):**
```powershell
$env:AWS_ACCESS_KEY_ID="your-access-key"
$env:AWS_SECRET_ACCESS_KEY="your-secret-key"
$env:AWS_DEFAULT_REGION="us-east-1"
```

**On Mac/Linux:**
```bash
export AWS_ACCESS_KEY_ID="your-access-key"
export AWS_SECRET_ACCESS_KEY="your-secret-key"
export AWS_DEFAULT_REGION="us-east-1"
```

### Option 3: AWS Credentials File

Create a file at `~/.aws/credentials` (or `C:\Users\YourName\.aws\credentials` on Windows):

```ini
[default]
aws_access_key_id = YOUR_ACCESS_KEY
aws_secret_access_key = YOUR_SECRET_KEY
```

## 🎮 How to Use

### Basic Usage

Run the tool with default settings (scans `us-east-1` region):

```bash
python cost_optimizer.py
```

### Specify a Different AWS Region

```bash
python cost_optimizer.py --region us-west-2
```

### Use a Different AWS Profile

If you have multiple AWS accounts configured:

```bash
python cost_optimizer.py --profile production
```

### Combine Options

```bash
python cost_optimizer.py --region eu-west-1 --profile staging
```

## 📊 Understanding the Output

When you run the tool, you'll see detailed output in your terminal and a JSON report file will be generated.

### 1. Console Output Example

Here's what the actual output looks like when you run the script:

```
✅ Connected to AWS region: us-east-1

🚀 Starting AWS Cost Optimization Audit...
Region: us-east-1
================================================================================

🔍 Checking for underutilized EC2 instances...
   Analyzing i-1234567890abcdef0 (t3.micro)...
✅ Found 0 underutilized instances

🔍 Checking for unattached EBS volumes...
✅ Found 1 unattached volumes

🔍 Checking for old EBS snapshots...
✅ Found 0 old snapshots

🔍 Checking for unused Elastic IPs...
✅ Found 0 unused Elastic IPs

================================================================================
📊 AWS COST OPTIMIZATION REPORT
================================================================================
Region: us-east-1
Generated: 2025-12-03 19:52:47
================================================================================

🖥️  UNDERUTILIZED EC2 INSTANCES: None found ✅

💾 UNATTACHED EBS VOLUMES
+--------------------------+------+-----------+---------------+----------------------+
| Volume ID                | Type | Size (GB) | Monthly Cost  | Action               |
+==========================+======+===========+===============+======================+
| vol-0b7a74cfb80216c2a    | gp3  | 22        | $2.20         | Delete if not needed |
+--------------------------+------+-----------+---------------+----------------------+

📸 OLD EBS SNAPSHOTS: None found ✅

🌐 UNUSED ELASTIC IPs: None found ✅

================================================================================
💰 POTENTIAL MONTHLY SAVINGS
================================================================================
Total Estimated Savings: $2.20/month
Annual Projection: $26.40/year
================================================================================

📄 Report saved to: cost_optimization_report_20251203_195247.json

✨ Audit completed successfully!
💡 Tip: Review the JSON report for detailed findings
```

### 2. JSON Report File

The tool automatically saves a detailed JSON report file named:
```
cost_optimization_report_YYYYMMDD_HHMMSS.json
```

This file contains all the findings in a structured format that you can:
- Share with your team
- Import into other tools
- Keep for records

### Example JSON Report

Here's an example of what the JSON report looks like:

```json
{
  "generated_at": "2025-12-03T19:52:47.657526",
  "region": "us-east-1",
  "findings": {
    "unused_ec2": [],
    "unattached_volumes": [
      {
        "Volume ID": "vol-0b7a74cfb80216c2a",
        "Type": "gp3",
        "Size (GB)": 22,
        "Monthly Cost": "$2.20",
        "Action": "Delete if not needed"
      }
    ],
    "old_snapshots": [],
    "unused_eips": [],
    "total_potential_savings": 2.2
  }
}
```

**Note:** If no issues are found, the arrays will be empty and `total_potential_savings` will be `0.0`, which is actually a good sign!

## 🔍 What to Do With the Results

After running the tool, review each finding:

### Underutilized EC2 Instances
- **Action**: Consider stopping instances you don't need, or downsizing to a smaller instance type
- **Caution**: Make sure the instance isn't needed before stopping it!

### Unattached EBS Volumes
- **Action**: Delete volumes that aren't needed (but backup important data first!)
- **Cost**: You're paying for storage even when it's not attached

### Old Snapshots
- **Action**: Review your backup retention policy and delete snapshots you don't need
- **Note**: Make sure you have other backups before deleting!

### Unused Elastic IPs
- **Action**: Release IPs you're not using (they cost money even when idle)
- **Warning**: Once released, you can't get the same IP back

## 🛠️ Troubleshooting

### Error: "Unable to locate credentials"
- **Solution**: Make sure your AWS credentials are configured (see AWS Credentials Setup above)

### Error: "Access Denied" or "UnauthorizedOperation"
- **Solution**: Your AWS user needs permissions for:
  - `ec2:DescribeInstances`
  - `ec2:DescribeVolumes`
  - `ec2:DescribeSnapshots`
  - `ec2:DescribeAddresses`
  - `cloudwatch:GetMetricStatistics`

### Error: "No module named 'boto3'"
- **Solution**: Make sure you activated your virtual environment and ran `pip install -r requirements.txt`

### No resources found
- **This is good!** It means you don't have any obvious waste. The tool might not find issues if:
  - You're already optimized
  - You don't have resources in the scanned region
  - Your resources are all being used efficiently

## 📝 Example Workflow

Here's a typical workflow for using this tool:

1. **First Time Setup:**
   ```bash
   # Navigate to project folder
   cd cost-optimizer
   
   # Create virtual environment
   python -m venv venv
   venv\Scripts\activate  # Windows
   # or: source venv/bin/activate  # Mac/Linux
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Configure AWS credentials
   aws configure
   ```

2. **Run the Audit:**
   ```bash
   python cost_optimizer.py --region us-east-1
   ```

3. **Review the Report:**
   - Check the console output
   - Open the generated JSON file
   - Note resources that can be optimized

4. **Take Action:**
   - Review each finding carefully
   - Verify resources aren't needed
   - Delete/stop resources through AWS Console or CLI
   - Re-run the tool to verify savings

5. **Schedule Regular Audits:**
   - Run this monthly to catch new waste
   - Track your savings over time

## 🔒 Security Notes

- **Never commit AWS credentials** to version control
- **Use IAM roles** when running on EC2 instances (more secure than access keys)
- **Limit permissions** - only grant the minimum permissions needed
- **Rotate credentials** regularly

## 📚 Additional Resources

- [AWS Cost Optimization Best Practices](https://aws.amazon.com/pricing/cost-optimization/)
- [AWS Boto3 Documentation](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html)
- [Python Virtual Environments Guide](https://docs.python.org/3/tutorial/venv.html)

## 🤝 Contributing

Found a bug or want to add a feature? Feel free to contribute!

## 📄 License

This project is open source and available for personal and commercial use.

## 👤 Author

Created by Chandar Rathi

---

**Happy Cost Optimizing! 💰✨**

