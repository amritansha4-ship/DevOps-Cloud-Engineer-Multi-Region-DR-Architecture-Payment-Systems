#!/usr/bin/env python3
import sys
from dataclasses import dataclass
from typing import Dict, List


@dataclass
class RegionConfig:
    name: str
    instance_type: str
    instance_count: int
    storage_gb: int


@dataclass
class AWSCost:
    ec2_hourly: float
    rds_monthly: float
    dynamodb_read: float
    dynamodb_write: float
    s3_gb_monthly: float
    data_transfer_out_gb: float
    elasticache_hourly: float
    kafka_hourly: float


class CostEstimator:
    def __init__(self):
        self.aws_pricing = AWSCost(
            ec2_hourly=0.40,
            rds_monthly=350.0,
            dynamodb_read=0.25,
            dynamodb_write=1.25,
            s3_gb_monthly=0.023,
            data_transfer_out_gb=0.09,
            elasticache_hourly=0.25,
            kafka_hourly=0.30
        )

    def estimate_active_active_cost(self, primary_region: RegionConfig, secondary_region: RegionConfig,
                                      months: int = 12) -> Dict:
        ec2_cost = (primary_region.instance_count + secondary_region.instance_count) * \
                   self.aws_pricing.ec2_hourly * 730 * months
        rds_cost = 2 * self.aws_pricing.rds_monthly * months
        elasticache_cost = 2 * 3 * self.aws_pricing.elasticache_hourly * 730 * months
        kafka_cost = 2 * 6 * self.aws_pricing.kafka_hourly * 730 * months
        storage_cost = (primary_region.storage_gb + secondary_region.storage_gb) * \
                       self.aws_pricing.s3_gb_monthly * months
        data_transfer_cost = 1000 * 0.02 * months

        total = ec2_cost + rds_cost + elasticache_cost + kafka_cost + storage_cost + data_transfer_cost

        return {
            "architecture": "Active-Active",
            "ec2": round(ec2_cost, 2),
            "rds": round(rds_cost, 2),
            "elasticache": round(elasticache_cost, 2),
            "kafka": round(kafka_cost, 2),
            "storage": round(storage_cost, 2),
            "data_transfer": round(data_transfer_cost, 2),
            "total": round(total, 2)
        }

    def estimate_active_passive_cost(self, primary_region: RegionConfig, secondary_region: RegionConfig,
                                       months: int = 12) -> Dict:
        ec2_cost = (primary_region.instance_count + (secondary_region.instance_count * 0.3)) * \
                   self.aws_pricing.ec2_hourly * 730 * months
        rds_cost = self.aws_pricing.rds_monthly * months + (self.aws_pricing.rds_monthly * 0.5 * months)
        elasticache_cost = 3 * self.aws_pricing.elasticache_hourly * 730 * months
        kafka_cost = 6 * self.aws_pricing.kafka_hourly * 730 * months
        storage_cost = (primary_region.storage_gb + secondary_region.storage_gb) * \
                       self.aws_pricing.s3_gb_monthly * months
        data_transfer_cost = 1000 * 0.01 * months

        total = ec2_cost + rds_cost + elasticache_cost + kafka_cost + storage_cost + data_transfer_cost

        return {
            "architecture": "Active-Passive",
            "ec2": round(ec2_cost, 2),
            "rds": round(rds_cost, 2),
            "elasticache": round(elasticache_cost, 2),
            "kafka": round(kafka_cost, 2),
            "storage": round(storage_cost, 2),
            "data_transfer": round(data_transfer_cost, 2),
            "total": round(total, 2)
        }

    def generate_comparison_report(self, primary: RegionConfig, secondary: RegionConfig) -> str:
        aa_cost = self.estimate_active_active_cost(primary, secondary)
        ap_cost = self.estimate_active_passive_cost(primary, secondary)

        report = []
        report.append("=" * 80)
        report.append("COST ESTIMATION COMPARISON: ACTIVE-ACTIVE vs ACTIVE-PASSIVE")
        report.append("=" * 80)
        report.append("")
        report.append(f"Primary Region: {primary.name} ({primary.instance_count}x {primary.instance_type})")
        report.append(f"Secondary Region: {secondary.name} ({secondary.instance_count}x {secondary.instance_type})")
        report.append("")
        report.append(f"{'Cost Component':<25} {'Active-Active (USD)':<20} {'Active-Passive (USD)':<20} {'Savings':<10}")
        report.append("-" * 80)

        components = ['ec2', 'rds', 'elasticache', 'kafka', 'storage', 'data_transfer']
        for comp in components:
            aa_val = aa_cost[comp]
            ap_val = ap_cost[comp]
            savings = aa_val - ap_val
            report.append(
                f"{comp.upper():<25} ${aa_val:<20.2f} ${ap_val:<20.2f} ${savings:<10.2f}"
            )
        report.append("-" * 80)
        total_savings = aa_cost['total'] - ap_cost['total']
        report.append(
            f"{'TOTAL (12 months)':<25} ${aa_cost['total']:<20.2f} ${ap_cost['total']:<20.2f} ${total_savings:<10.2f}"
        )
        report.append("")
        report.append(f"Active-Passive is {((total_savings / aa_cost['total']) * 100):.1f}% cheaper annually")
        report.append("")
        report.append("=" * 80)

        return "\n".join(report)


def main():
    primary = RegionConfig(
        name="us-east-1 (N. Virginia)",
        instance_type="c5.2xlarge",
        instance_count=8,
        storage_gb=2000
    )
    secondary = RegionConfig(
        name="us-west-2 (Oregon)",
        instance_type="c5.2xlarge",
        instance_count=8,
        storage_gb=2000
    )

    estimator = CostEstimator()
    print(estimator.generate_comparison_report(primary, secondary))

    return 0


if __name__ == "__main__":
    sys.exit(main())
