#!/usr/bin/env python3
import sys
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List


class DynamoDBReplicationType(Enum):
    GLOBAL_TABLES_V2 = "Global Tables V2"
    CROSS_REGION_REPLICATION = "Cross-Region Replication (CRR)"


@dataclass
class DynamoDBTableConfig:
    table_name: str
    primary_region: str
    secondary_regions: List[str]
    read_capacity_units: int
    write_capacity_units: int
    billing_mode: str = "PAY_PER_REQUEST"
    point_in_time_recovery: bool = True


class DynamoDBReplicationManager:
    def __init__(self):
        self.supported_regions = [
            "us-east-1", "us-east-2", "us-west-1", "us-west-2",
            "eu-west-1", "eu-west-2", "ap-southeast-1", "ap-southeast-2"
        ]

    def generate_global_tables_config(self, config: DynamoDBTableConfig) -> Dict:
        return {
            "architecture": "Global Tables V2",
            "table_name": config.table_name,
            "primary_region": config.primary_region,
            "replica_regions": config.secondary_regions,
            "billing_mode": config.billing_mode,
            "point_in_time_recovery": config.point_in_time_recovery,
            "replication_type": "Active-Active",
            "consistency_model": "Eventually Consistent Reads, Strongly Consistent Writes",
            "replication_lag": "< 1 second",
            "failover_time": "< 10 seconds",
            "rto": "< 1 minute",
            "rpo": "< 5 seconds",
            "conflict_resolution": "Last Writer Wins (LWW) with timestamps",
            "supports_transactions": True,
            "supports_streams": True
        }

    def generate_crr_config(self, config: DynamoDBTableConfig) -> Dict:
        return {
            "architecture": "Cross-Region Replication (CRR)",
            "table_name": config.table_name,
            "primary_region": config.primary_region,
            "replica_regions": config.secondary_regions,
            "billing_mode": config.billing_mode,
            "replication_type": "Active-Passive",
            "consistency_model": "Eventually Consistent",
            "replication_lag": "< 1 minute",
            "failover_time": "5-15 minutes",
            "rto": "5-15 minutes",
            "rpo": "< 1 minute",
            "uses_dynamodb_streams": True,
            "uses_lambda_for_replication": True
        }

    def compare_replication_strategies(self, config: DynamoDBTableConfig) -> str:
        report = []
        report.append("=" * 80)
        report.append("DYNAMODB CROSS-REGION REPLICATION STRATEGIES")
        report.append("=" * 80)
        report.append("")
        report.append(f"Table Name: {config.table_name}")
        report.append(f"Primary Region: {config.primary_region}")
        report.append(f"Secondary Regions: {', '.join(config.secondary_regions)}")
        report.append("")
        
        global_tables = self.generate_global_tables_config(config)
        crr = self.generate_crr_config(config)
        
        report.append(f"{'Feature':<30} {'Global Tables V2':<25} {'Cross-Region Replication':<25}")
        report.append("-" * 80)
        report.append(f"{'Replication Type':<30} {global_tables['replication_type']:<25} {crr['replication_type']:<25}")
        report.append(f"{'Replication Lag':<30} {global_tables['replication_lag']:<25} {crr['replication_lag']:<25}")
        report.append(f"{'Failover Time':<30} {global_tables['failover_time']:<25} {crr['failover_time']:<25}")
        report.append(f"{'RTO':<30} {global_tables['rto']:<25} {crr['rto']:<25}")
        report.append(f"{'RPO':<30} {global_tables['rpo']:<25} {crr['rpo']:<25}")
        report.append(f"{'Conflict Resolution':<30} {'LWW with Timestamps':<25} {'N/A (Passive)':<25}")
        report.append(f"{'Cost':<30} {'Higher':<25} {'Lower':<25}")
        report.append(f"{'Complexity':<30} {'Low':<25} {'Medium':<25}")
        report.append("")
        report.append("RECOMMENDATION: DynamoDB Global Tables V2 for payment systems (active-active, low RTO/RPO)")
        report.append("")
        report.append("=" * 80)
        
        return "\n".join(report)


def main():
    config = DynamoDBTableConfig(
        table_name="payment-transactions",
        primary_region="us-east-1",
        secondary_regions=["us-west-2", "eu-west-1"],
        read_capacity_units=1000,
        write_capacity_units=500,
        billing_mode="PAY_PER_REQUEST",
        point_in_time_recovery=True
    )
    
    manager = DynamoDBReplicationManager()
    print(manager.compare_replication_strategies(config))
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
