#!/usr/bin/env python3
import sys
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List


class AuroraReplicationType(Enum):
    CROSS_REGION_READ_REPLICA = "Cross-Region Read Replica"
    GLOBAL_DATABASE = "Aurora Global Database"


@dataclass
class AuroraConfig:
    cluster_identifier: str
    primary_region: str
    secondary_region: str
    instance_class: str
    instance_count: int
    engine_version: str
    storage_gb: int
    backup_retention_days: int


class AuroraReplicationManager:
    def __init__(self):
        self.supported_regions = [
            "us-east-1", "us-east-2", "us-west-1", "us-west-2",
            "eu-west-1", "eu-west-2", "ap-southeast-1", "ap-southeast-2"
        ]

    def generate_aurora_global_db_config(self, config: AuroraConfig) -> Dict:
        return {
            "architecture": "Aurora Global Database",
            "primary_cluster": {
                "region": config.primary_region,
                "cluster_identifier": f"{config.cluster_identifier}-primary",
                "instance_class": config.instance_class,
                "instance_count": config.instance_count,
                "engine": "aurora-postgresql",
                "engine_version": config.engine_version,
                "backup_retention_period": config.backup_retention_days
            },
            "secondary_clusters": [
                {
                    "region": config.secondary_region,
                    "cluster_identifier": f"{config.cluster_identifier}-secondary",
                    "instance_class": config.instance_class,
                    "instance_count": config.instance_count,
                    "is_writer": False
                }
            ],
            "replication_lag": "< 1 second",
            "failover_time": "< 30 seconds",
            "rto": "< 1 minute",
            "rpo": "< 5 seconds"
        }

    def generate_read_replica_config(self, config: AuroraConfig) -> Dict:
        return {
            "architecture": "Cross-Region Read Replica",
            "primary_cluster": {
                "region": config.primary_region,
                "cluster_identifier": f"{config.cluster_identifier}-primary",
                "instance_class": config.instance_class,
                "instance_count": config.instance_count,
                "engine": "aurora-postgresql",
                "engine_version": config.engine_version
            },
            "read_replicas": [
                {
                    "region": config.secondary_region,
                    "cluster_identifier": f"{config.cluster_identifier}-replica",
                    "instance_class": config.instance_class,
                    "promotion_tier": 1
                }
            ],
            "replication_lag": "< 5 seconds",
            "failover_time": "5-15 minutes",
            "rto": "5-15 minutes",
            "rpo": "< 1 minute"
        }

    def compare_replication_strategies(self, config: AuroraConfig) -> str:
        report = []
        report.append("=" * 80)
        report.append("AURORA POSTGRESQL CROSS-REGION REPLICATION STRATEGIES")
        report.append("=" * 80)
        report.append("")
        report.append(f"Primary Region: {config.primary_region}")
        report.append(f"Secondary Region: {config.secondary_region}")
        report.append("")
        
        global_db = self.generate_aurora_global_db_config(config)
        read_replica = self.generate_read_replica_config(config)
        
        report.append(f"{'Feature':<30} {'Global Database':<25} {'Read Replica':<25}")
        report.append("-" * 80)
        report.append(f"{'Replication Lag':<30} {global_db['replication_lag']:<25} {read_replica['replication_lag']:<25}")
        report.append(f"{'Failover Time':<30} {global_db['failover_time']:<25} {read_replica['failover_time']:<25}")
        report.append(f"{'RTO':<30} {global_db['rto']:<25} {read_replica['rto']:<25}")
        report.append(f"{'RPO':<30} {global_db['rpo']:<25} {read_replica['rpo']:<25}")
        report.append(f"{'Cost':<30} {'Higher':<25} {'Lower':<25}")
        report.append(f"{'Complexity':<30} {'Medium':<25} {'Low':<25}")
        report.append("")
        report.append("RECOMMENDATION: Aurora Global Database for payment systems (meets RTO/RPO requirements)")
        report.append("")
        report.append("=" * 80)
        
        return "\n".join(report)


def main():
    config = AuroraConfig(
        cluster_identifier="payment-db",
        primary_region="us-east-1",
        secondary_region="us-west-2",
        instance_class="db.r6g.xlarge",
        instance_count=3,
        engine_version="15.4",
        storage_gb=1000,
        backup_retention_days=35
    )
    
    manager = AuroraReplicationManager()
    print(manager.compare_replication_strategies(config))
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
