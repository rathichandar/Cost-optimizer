#!/usr/bin/env python3
"""
AWS Cost Optimization Script
Identifies unused resources and calculates potential savings
Author: Chandar Rathi
"""

import boto3
import json
from datetime import datetime, timedelta
from tabulate import tabulate
from typing import List, Dict
import argparse

class AWSCostOptimizer:
    def __init__(self, region='us-east-1'):
        """Initialize AWS clients"""
        self.region = region
        self.ec2_client = boto3.client('ec2', region_name=region)
        self.cloudwatch = boto3.client('cloudwatch', region_name=region)
        
        self.findings = {
            'unused_ec2': [],
            'unattached_volumes': [],
            'old_snapshots': [],
            'unused_eips': [],
            'total_potential_savings': 0.0
        }
        
        print(f"✅ Connected to AWS region: {self.region}")
    
    def check_unused_ec2_instances(self):
        """Find EC2 instances with low CPU utilization"""
        print("\n🔍 Checking for underutilized EC2 instances...")
        
        try:
            instances = self.ec2_client.describe_instances(
                Filters=[{'Name': 'instance-state-name', 'Values': ['running']}]
            )
            
            instance_count = 0
            for reservation in instances['Reservations']:
                for instance in reservation['Instances']:
                    instance_count += 1
                    instance_id = instance['InstanceId']
                    instance_type = instance['InstanceType']
                    
                    print(f"   Analyzing {instance_id} ({instance_type})...")
                    
                    # Check CloudWatch metrics for last 7 days
                    cpu_utilization = self._get_average_cpu(instance_id)
                    
                    if cpu_utilization < 5.0:  # Less than 5% average CPU
                        monthly_cost = self._estimate_instance_cost(instance_type)
                        
                        self.findings['unused_ec2'].append({
                            'Instance ID': instance_id,
                            'Type': instance_type,
                            'Avg CPU %': f"{cpu_utilization:.2f}",
                            'Monthly Cost': f"${monthly_cost:.2f}",
                            'Action': 'Consider stopping or downsizing'
                        })
                        
                        self.findings['total_potential_savings'] += monthly_cost
            
            if instance_count == 0:
                print("   No running instances found")
            
            print(f"✅ Found {len(self.findings['unused_ec2'])} underutilized instances")
        
        except Exception as e:
            print(f"❌ Error checking EC2 instances: {str(e)}")
    
    def _get_average_cpu(self, instance_id: str) -> float:
        """Get average CPU utilization for last 7 days"""
        try:
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(days=7)
            
            response = self.cloudwatch.get_metric_statistics(
                Namespace='AWS/EC2',
                MetricName='CPUUtilization',
                Dimensions=[{'Name': 'InstanceId', 'Value': instance_id}],
                StartTime=start_time,
                EndTime=end_time,
                Period=86400,  # 1 day
                Statistics=['Average']
            )
            
            if response['Datapoints']:
                avg_cpu = sum(dp['Average'] for dp in response['Datapoints']) / len(response['Datapoints'])
                return avg_cpu
            
            return 0.0
        
        except Exception as e:
            print(f"   ⚠️  Could not get CPU metrics for {instance_id}")
            return 0.0
    
    def _estimate_instance_cost(self, instance_type: str) -> float:
        """Estimate monthly cost for EC2 instance type"""
        # Simplified pricing (actual prices vary by region)
        pricing_map = {
            't2.micro': 8.47,
            't2.small': 16.79,
            't2.medium': 33.87,
            't3.micro': 7.59,
            't3.small': 15.18,
            't3.medium': 30.37,
            't3.large': 60.74,
            'm5.large': 70.08,
            'm5.xlarge': 140.16,
            'm5.2xlarge': 280.32,
        }
        
        return pricing_map.get(instance_type, 50.0)  # Default estimate
    
    def check_unattached_volumes(self):
        """Find EBS volumes not attached to any instance"""
        print("\n🔍 Checking for unattached EBS volumes...")
        
        try:
            volumes = self.ec2_client.describe_volumes(
                Filters=[{'Name': 'status', 'Values': ['available']}]
            )
            
            for volume in volumes['Volumes']:
                volume_id = volume['VolumeId']
                size_gb = volume['Size']
                volume_type = volume['VolumeType']
                
                # EBS pricing: ~$0.10/GB-month for gp3
                monthly_cost = size_gb * 0.10
                
                self.findings['unattached_volumes'].append({
                    'Volume ID': volume_id,
                    'Type': volume_type,
                    'Size (GB)': size_gb,
                    'Monthly Cost': f"${monthly_cost:.2f}",
                    'Action': 'Delete if not needed'
                })
                
                self.findings['total_potential_savings'] += monthly_cost
            
            print(f"✅ Found {len(self.findings['unattached_volumes'])} unattached volumes")
        
        except Exception as e:
            print(f"❌ Error checking EBS volumes: {str(e)}")
    
    def check_old_snapshots(self):
        """Find snapshots older than 90 days"""
        print("\n🔍 Checking for old EBS snapshots...")
        
        try:
            snapshots = self.ec2_client.describe_snapshots(OwnerIds=['self'])
            
            if not snapshots['Snapshots']:
                print("   No snapshots found")
                return
            
            cutoff_date = datetime.now(snapshots['Snapshots'][0]['StartTime'].tzinfo) - timedelta(days=90)
            
            for snapshot in snapshots['Snapshots']:
                if snapshot['StartTime'] < cutoff_date:
                    snapshot_id = snapshot['SnapshotId']
                    size_gb = snapshot['VolumeSize']
                    age_days = (datetime.now(snapshot['StartTime'].tzinfo) - snapshot['StartTime']).days
                    
                    # Snapshot pricing: ~$0.05/GB-month
                    monthly_cost = size_gb * 0.05
                    
                    self.findings['old_snapshots'].append({
                        'Snapshot ID': snapshot_id,
                        'Size (GB)': size_gb,
                        'Age (days)': age_days,
                        'Monthly Cost': f"${monthly_cost:.2f}",
                        'Action': 'Review retention policy'
                    })
                    
                    self.findings['total_potential_savings'] += monthly_cost
            
            print(f"✅ Found {len(self.findings['old_snapshots'])} old snapshots")
        
        except Exception as e:
            print(f"❌ Error checking snapshots: {str(e)}")
    
    def check_unused_elastic_ips(self):
        """Find Elastic IPs not associated with running instances"""
        print("\n🔍 Checking for unused Elastic IPs...")
        
        try:
            addresses = self.ec2_client.describe_addresses()
            
            for address in addresses['Addresses']:
                if 'InstanceId' not in address:
                    # Unused EIP costs ~$3.60/month
                    monthly_cost = 3.60
                    
                    self.findings['unused_eips'].append({
                        'Allocation ID': address.get('AllocationId', 'N/A'),
                        'Public IP': address.get('PublicIp', 'N/A'),
                        'Monthly Cost': f"${monthly_cost:.2f}",
                        'Action': 'Release if not needed'
                    })
                    
                    self.findings['total_potential_savings'] += monthly_cost
            
            print(f"✅ Found {len(self.findings['unused_eips'])} unused Elastic IPs")
        
        except Exception as e:
            print(f"❌ Error checking Elastic IPs: {str(e)}")
    
    def generate_report(self, output_format='console'):
        """Generate comprehensive cost optimization report"""
        print("\n" + "="*80)
        print("📊 AWS COST OPTIMIZATION REPORT")
        print("="*80)
        print(f"Region: {self.region}")
        print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        # Underutilized EC2 Instances
        if self.findings['unused_ec2']:
            print("\n🖥️  UNDERUTILIZED EC2 INSTANCES (< 5% CPU)")
            print(tabulate(self.findings['unused_ec2'], headers='keys', tablefmt='grid'))
        else:
            print("\n🖥️  UNDERUTILIZED EC2 INSTANCES: None found ✅")
        
        # Unattached EBS Volumes
        if self.findings['unattached_volumes']:
            print("\n💾 UNATTACHED EBS VOLUMES")
            print(tabulate(self.findings['unattached_volumes'], headers='keys', tablefmt='grid'))
        else:
            print("\n💾 UNATTACHED EBS VOLUMES: None found ✅")
        
        # Old Snapshots
        if self.findings['old_snapshots']:
            print("\n📸 OLD EBS SNAPSHOTS (>90 days)")
            print(tabulate(self.findings['old_snapshots'], headers='keys', tablefmt='grid'))
        else:
            print("\n📸 OLD EBS SNAPSHOTS: None found ✅")
        
        # Unused Elastic IPs
        if self.findings['unused_eips']:
            print("\n🌐 UNUSED ELASTIC IPs")
            print(tabulate(self.findings['unused_eips'], headers='keys', tablefmt='grid'))
        else:
            print("\n🌐 UNUSED ELASTIC IPs: None found ✅")
        
        # Summary
        print("\n" + "="*80)
        print("💰 POTENTIAL MONTHLY SAVINGS")
        print("="*80)
        print(f"Total Estimated Savings: ${self.findings['total_potential_savings']:.2f}/month")
        print(f"Annual Projection: ${self.findings['total_potential_savings'] * 12:.2f}/year")
        print("="*80)
        
        # Save to JSON
        if output_format == 'json':
            self._save_json_report()
    
    def _save_json_report(self):
        """Save findings to JSON file"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"cost_optimization_report_{timestamp}.json"
        
        report_data = {
            'generated_at': datetime.now().isoformat(),
            'region': self.region,
            'findings': self.findings
        }
        
        with open(filename, 'w') as f:
            json.dump(report_data, f, indent=2)
        
        print(f"\n📄 Report saved to: {filename}")
    
    def run_full_audit(self):
        """Run all optimization checks"""
        print("\n🚀 Starting AWS Cost Optimization Audit...")
        print(f"Region: {self.region}")
        print("="*80)
        
        self.check_unused_ec2_instances()
        self.check_unattached_volumes()
        self.check_old_snapshots()
        self.check_unused_elastic_ips()
        
        self.generate_report(output_format='json')


def main():
    parser = argparse.ArgumentParser(
        description='AWS Cost Optimization Tool - Find unused resources and save money!',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cost_optimizer.py
  python cost_optimizer.py --region us-west-2
  python cost_optimizer.py --region eu-west-1 --profile production
        """
    )
    parser.add_argument('--region', default='us-east-1', help='AWS region to audit (default: us-east-1)')
    parser.add_argument('--profile', default='default', help='AWS profile to use (default: default)')
    
    args = parser.parse_args()
    
    # Set AWS profile if specified
    if args.profile != 'default':
        boto3.setup_default_session(profile_name=args.profile)
    
    try:
        optimizer = AWSCostOptimizer(region=args.region)
        optimizer.run_full_audit()
        
        print("\n✨ Audit completed successfully!")
        print("💡 Tip: Review the JSON report for detailed findings")
        
    except Exception as e:
        print(f"\n❌ Error running audit: {str(e)}")
        print("Make sure your AWS credentials are configured correctly.")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())