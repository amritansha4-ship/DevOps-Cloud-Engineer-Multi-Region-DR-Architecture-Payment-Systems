#!/usr/bin/env python3
import sys
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List


class KafkaReplicationType(Enum):
    MIRROR_MAKER_2 = "MirrorMaker 2.0"
    CROSS_REGION_CLUSTER_LINKING = "Cluster Linking"


@dataclass
class KafkaConfig:
    cluster_name: str
    primary_region: str
    secondary_regions: List[str]
    broker_type: str
    broker_count: int
    kafka_version: str
    storage_gb: int
    replication_factor: int = 3


class KafkaReplicationManager:
    def __init__(self):
        self.supported_regions = [
            "us-east-1", "us-east-2", "us-west-1", "us-west-2",
            "eu-west-1", "eu-west-2", "ap-southeast-1", "ap-southeast-2"
        ]

    def generate_mirror_maker_config(self, config: KafkaConfig) -> Dict:
        return {
            "architecture": "MirrorMaker 2.0 (MM2)",
            "primary_cluster": {
                "region": config.primary_region,
                "cluster_name": f"{config.cluster_name}-primary",
                "broker_type": config.broker_type,
                "broker_count": config.broker_count,
                "kafka_version": config.kafka_version,
                "storage_gb": config.storage_gb,
                "replication_factor": config.replication_factor
            },
            "secondary_clusters": [
                {
                    "region": region,
                    "cluster_name": f"{config.cluster_name}-secondary-{region}",
                    "broker_type": config.broker_type,
                    "broker_count": config.broker_count
                } for region in config.secondary_regions
            ],
            "replication_type": "Active-Active or Active-Passive",
            "replication_lag": "< 5 seconds",
            "failover_time": "< 2 minutes",
            "rto": "< 3 minutes",
            "rpo": "< 10 seconds",
            "features": [
                "Topic configuration sync",
                "Consumer group offset sync",
                "ACL sync",
                "Active-Active support",
                "Circuit breaker protection"
            ],
            "data_consistency": "At-least-once delivery",
            "supports_idempotency": True,
            "complexity": "High"
        }

    def generate_cluster_linking_config(self, config: KafkaConfig) -> Dict:
        return {
            "architecture": "MSK Cluster Linking",
            "primary_cluster": {
                "region": config.primary_region,
                "cluster_name": f"{config.cluster_name}-primary",
                "broker_type": config.broker_type,
                "broker_count": config.broker_count,
                "kafka_version": config.kafka_version,
                "storage_gb": config.storage_gb,
                "replication_factor": config.replication_factor
            },
            "secondary_clusters": [
                {
                    "region": region,
                    "cluster_name": f"{config.cluster_name}-secondary-{region}",
                    "broker_type": config.broker_type,
                    "broker_count": config.broker_count
                } for region in config.secondary_regions
            ],
            "replication_type": "Active-Passive with mirror topics",
            "replication_lag": "< 2 seconds",
            "failover_time": "< 1 minute",
            "rto": "< 2 minutes",
            "rpo": "< 5 seconds",
            "features": [
                "Mirror topics (read-only)",
                "Failover topics promotion",
                "Consumer group sync",
                "Lower latency than MM2",
                "Managed service"
            ],
            "data_consistency": "At-least-once delivery",
            "supports_exactly_once": "With idempotent producers",
            "complexity": "Medium"
        }

    def compare_replication_strategies(self, config: KafkaConfig) -> str:
        report = []
        report.append("=" * 80)
        report.append("KAFKA CROSS-REGION REPLICATION STRATEGIES")
        report.append("=" * 80)
        report.append("")
        report.append(f"Primary Region: {config.primary_region}")
        report.append(f"Secondary Regions: {', '.join(config.secondary_regions)}")
        report.append("")
        
        mm2 = self.generate_mirror_maker_config(config)
        cluster_link = self.generate_cluster_linking_config(config)
        
        report.append(f"{'Feature':<30} {'MirrorMaker 2.0':<25} {'Cluster Linking':<25}")
        report.append("-" * 80)
        report.append(f"{'Replication Lag':<30} {mm2['replication_lag']:<25} {cluster_link['replication_lag']:<25}")
        report.append(f"{'Failover Time':<30} {mm2['failover_time']:<25} {cluster_link['failover_time']:<25}")
        report.append(f"{'RTO':<30} {mm2['rto']:<25} {cluster_link['rto']:<25}")
        report.append(f"{'RPO':<30} {mm2['rpo']:<25} {cluster_link['rpo']:<25}")
        report.append(f"{'Active-Active':<30} {'Yes':<25} {'Limited':<25}")
        report.append(f"{'Cost':<30} {'Medium':<25} {'Lower':<25}")
        report.append(f"{'Complexity':<30} {'High':<25} {'Medium':<25}")
        report.append("")
        report.append("RECOMMENDATION: MSK Cluster Linking for payment systems (lower latency, managed)")
        report.append("")
        report.append("=" * 80)
        
        return "\n".join(report)


def main():
    config = KafkaConfig(
        cluster_name="payment-kafka",
        primary_region="us-east-1",
        secondary_regions=["us-west-2"],
        broker_type="kafka.m5.large",
        broker_count=6,
        kafka_version="3.5.1",
        storage_gb=1000,
        replication_factor=3
    )
    
    manager = KafkaReplicationManager()
    print(manager.compare_replication_strategies(config))
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
