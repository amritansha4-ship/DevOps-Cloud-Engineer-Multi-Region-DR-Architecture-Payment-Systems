#!/usr/bin/env python3
import sys
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List
from datetime import datetime


class RunbookType(Enum):
    REGION_FAILURE = "Region Failure"
    SPLIT_BRAIN = "Split-Brain"
    PEAK_LOAD = "Peak Load Failover"


@dataclass
class RunbookStep:
    step_number: int
    description: str
    estimated_time_min: int
    responsible_team: str
    is_automated: bool = False


@dataclass
class Runbook:
    id: str
    name: str
    type: RunbookType
    priority: int
    steps: List[RunbookStep]
    pre_requisites: List[str]
    post_validation: List[str]


class DRRunbookManager:
    def __init__(self):
        self.runbooks: List[Runbook] = []
        self._initialize_runbooks()

    def _initialize_runbooks(self):
        self.runbooks = [
            self._create_region_failure_primary(),
            self._create_region_failure_secondary(),
            self._create_region_failure_aurora_failover(),
            self._create_region_failure_dynamodb_failover(),
            self._create_region_failure_redis_promotion(),
            self._create_region_failure_kafka_failover(),
            self._create_split_brain_detection(),
            self._create_split_brain_resolution_aurora(),
            self._create_split_brain_resolution_dynamodb(),
            self._create_peak_load_traffic_shift(),
            self._create_peak_load_scale_up(),
            self._create_post_failover_validation()
        ]

    def _create_region_failure_primary(self) -> Runbook:
        return Runbook(
            id="RB-001",
            name="Primary Region Complete Failure - Full Failover",
            type=RunbookType.REGION_FAILURE,
            priority=1,
            pre_requisites=[
                "Health checks configured in both regions",
                "DNS failover configured (Route53)",
                "Global databases/replicas in sync",
                "Monitoring dashboards accessible"
            ],
            steps=[
                RunbookStep(1, "Confirm primary region failure via CloudWatch/Synthetics", 5, "SRE", True),
                RunbookStep(2, "Initiate Aurora Global Database failover", 2, "DBE", True),
                RunbookStep(3, "Promote ElastiCache Global Datastore secondary", 1, "SRE", True),
                RunbookStep(4, "Failover Kafka cluster links", 2, "SRE", True),
                RunbookStep(5, "Update Route53 to shift 100% traffic to secondary", 1, "DevOps", True),
                RunbookStep(6, "Monitor application health in secondary region", 10, "SRE", False),
                RunbookStep(7, "Notify stakeholders of failover completion", 5, "DevOps", False)
            ],
            post_validation=[
                "API response times < 500ms",
                "Database connections healthy",
                "Transaction success rate > 99.9%",
                "No data loss reported"
            ]
        )

    def _create_region_failure_secondary(self) -> Runbook:
        return Runbook(
            id="RB-002",
            name="Secondary Region Failure - Remediation",
            type=RunbookType.REGION_FAILURE,
            priority=2,
            pre_requisites=[
                "Primary region healthy",
                "Cross-region replication paused",
                "Alerting configured"
            ],
            steps=[
                RunbookStep(1, "Isolate secondary region (stop traffic)", 2, "SRE", True),
                RunbookStep(2, "Pause cross-region replication", 1, "DBE/SRE", True),
                RunbookStep(3, "Investigate secondary region failure cause", 30, "SRE/AWS", False),
                RunbookStep(4, "Restore secondary region infrastructure", 60, "DevOps", True),
                RunbookStep(5, "Re-establish cross-region replication", 10, "DBE/SRE", True),
                RunbookStep(6, "Validate sync status", 15, "SRE", False),
                RunbookStep(7, "Gradually reintroduce read traffic", 20, "DevOps", False)
            ],
            post_validation=[
                "Replication lag < 1 second",
                "Secondary region passing health checks",
                "All resources in desired state"
            ]
        )

    def _create_region_failure_aurora_failover(self) -> Runbook:
        return Runbook(
            id="RB-003",
            name="Aurora Global Database Failover",
            type=RunbookType.REGION_FAILURE,
            priority=1,
            pre_requisites=[
                "Aurora Global Database configured",
                "Secondary cluster available",
                "IAM permissions for failover"
            ],
            steps=[
                RunbookStep(1, "Verify secondary cluster is in-sync", 2, "DBE", True),
                RunbookStep(2, "Remove secondary from global database", 1, "DBE", True),
                RunbookStep(3, "Promote secondary cluster to standalone", 1, "DBE", True),
                RunbookStep(4, "Update application connection strings", 2, "DevOps", True),
                RunbookStep(5, "Verify write operations working", 3, "DBE/SRE", False),
                RunbookStep(6, "Monitor replication lag if re-establishing later", 5, "DBE", False)
            ],
            post_validation=[
                "Read/write operations successful",
                "Cluster status available in console",
                "Backup enabled on new primary"
            ]
        )

    def _create_region_failure_dynamodb_failover(self) -> Runbook:
        return Runbook(
            id="RB-004",
            name="DynamoDB Global Tables Failover",
            type=RunbookType.REGION_FAILURE,
            priority=1,
            pre_requisites=[
                "Global Tables V2 configured",
                "Multi-region writes enabled",
                "SDK uses regional endpoints"
            ],
            steps=[
                RunbookStep(1, "No action needed - Global Tables active-active", 0, "N/A", True),
                RunbookStep(2, "Update application to prefer secondary region endpoint", 2, "DevOps", True),
                RunbookStep(3, "Confirm writes succeeding in secondary", 3, "SRE", False),
                RunbookStep(4, "Monitor for conflict resolution events", 10, "SRE", False)
            ],
            post_validation=[
                "100% of writes succeeding",
                "Conflict metrics normal",
                "Point-in-time recovery enabled"
            ]
        )

    def _create_region_failure_redis_promotion(self) -> Runbook:
        return Runbook(
            id="RB-005",
            name="ElastiCache Global Datastore Promotion",
            type=RunbookType.REGION_FAILURE,
            priority=1,
            pre_requisites=[
                "Global Datastore configured",
                "Secondary cluster healthy",
                "Replication in-sync"
            ],
            steps=[
                RunbookStep(1, "Verify secondary cluster replication lag", 1, "SRE", True),
                RunbookStep(2, "Detach secondary from Global Datastore", 1, "SRE", True),
                RunbookStep(3, "Promote secondary to primary", 1, "SRE", True),
                RunbookStep(4, "Update application cache endpoints", 2, "DevOps", True),
                RunbookStep(5, "Warm cache if needed", 10, "SRE", False)
            ],
            post_validation=[
                "Cache hit rate > 80%",
                "No connection errors",
                "Read/write operations successful"
            ]
        )

    def _create_region_failure_kafka_failover(self) -> Runbook:
        return Runbook(
            id="RB-006",
            name="Kafka Cluster Linking Failover",
            type=RunbookType.REGION_FAILURE,
            priority=1,
            pre_requisites=[
                "Cluster links configured",
                "Mirror topics in-sync",
                "Consumer groups synced"
            ],
            steps=[
                RunbookStep(1, "Stop producers to primary cluster", 2, "DevOps", True),
                RunbookStep(2, "Verify mirror topics caught up", 2, "SRE", True),
                RunbookStep(3, "Promote mirror topics to standard", 1, "SRE", True),
                RunbookStep(4, "Switch consumers to secondary cluster", 2, "DevOps", True),
                RunbookStep(5, "Start producers to secondary cluster", 1, "DevOps", True),
                RunbookStep(6, "Monitor consumer lag", 10, "SRE", False)
            ],
            post_validation=[
                "No message loss reported",
                "Consumer lag < 1000",
                "Producers/consumers healthy"
            ]
        )

    def _create_split_brain_detection(self) -> Runbook:
        return Runbook(
            id="RB-007",
            name="Split-Brain Detection & Alerting",
            type=RunbookType.SPLIT_BRAIN,
            priority=1,
            pre_requisites=[
                "Region health checks configured",
                "Cross-region ping monitors",
                "Quorum-based systems in place"
            ],
            steps=[
                RunbookStep(1, "Check CloudWatch alarms for split-brain indicators", 2, "SRE", True),
                RunbookStep(2, "Verify inter-region connectivity status", 3, "SRE", True),
                RunbookStep(3, "Check for conflicting writes in both regions", 5, "DBE", True),
                RunbookStep(4, "Trigger split-brain alert if confirmed", 1, "SRE", True),
                RunbookStep(5, "Freeze non-essential writes in both regions", 2, "DevOps", True),
                RunbookStep(6, "Initiate resolution protocol", 1, "SRE", False)
            ],
            post_validation=[
                "Alert acknowledged",
                "Writes frozen in affected regions",
                "Root cause identified"
            ]
        )

    def _create_split_brain_resolution_aurora(self) -> Runbook:
        return Runbook(
            id="RB-008",
            name="Aurora Split-Brain Resolution",
            type=RunbookType.SPLIT_BRAIN,
            priority=1,
            pre_requisites=[
                "Split-brain detected (RB-007)",
                "Writes frozen",
                "PITR enabled"
            ],
            steps=[
                RunbookStep(1, "Identify authoritative region (last known good)", 5, "DBE", False),
                RunbookStep(2, "Take snapshot of both clusters", 10, "DBE", True),
                RunbookStep(3, "Stop all writes to non-authoritative region", 2, "DevOps", True),
                RunbookStep(4, "Rebuild Aurora Global Database from authoritative", 30, "DBE", True),
                RunbookStep(5, "Re-sync data (point-in-time if needed)", 20, "DBE", False),
                RunbookStep(6, "Gradually unfreeze writes in authoritative region", 10, "DevOps", False),
                RunbookStep(7, "Re-enable cross-region replication", 5, "DBE", True)
            ],
            post_validation=[
                "No conflicting transactions",
                "Data consistency verified",
                "Replication healthy"
            ]
        )

    def _create_split_brain_resolution_dynamodb(self) -> Runbook:
        return Runbook(
            id="RB-009",
            name="DynamoDB Split-Brain Resolution",
            type=RunbookType.SPLIT_BRAIN,
            priority=1,
            pre_requisites=[
                "Split-brain detected (RB-007)",
                "Global Tables LWW configured",
                "DynamoDB Streams enabled"
            ],
            steps=[
                RunbookStep(1, "Review conflict resolution metrics", 3, "DBE", True),
                RunbookStep(2, "Export conflicting items from both regions", 10, "DBE", True),
                RunbookStep(3, "Analyze and resolve conflicts manually if needed", 30, "DBE", False),
                RunbookStep(4, "Restore from backup if severe data inconsistency", 45, "DBE", False),
                RunbookStep(5, "Verify all items have correct timestamps", 10, "DBE", False),
                RunbookStep(6, "Resume normal operations", 5, "DevOps", False)
            ],
            post_validation=[
                "No unresolved conflicts",
                "Item counts match across regions",
                "Streams processing normally"
            ]
        )

    def _create_peak_load_traffic_shift(self) -> Runbook:
        return Runbook(
            id="RB-010",
            name="Peak Load - Gradual Traffic Shift",
            type=RunbookType.PEAK_LOAD,
            priority=2,
            pre_requisites=[
                "Both regions healthy",
                "Load balancers configured",
                "Autoscaling triggered"
            ],
            steps=[
                RunbookStep(1, "Confirm primary region CPU > 80% for 5 minutes", 2, "SRE", True),
                RunbookStep(2, "Shift 20% traffic to secondary region", 3, "DevOps", True),
                RunbookStep(3, "Monitor for 5 minutes - check error rates", 5, "SRE", False),
                RunbookStep(4, "Shift additional 30% if healthy", 3, "DevOps", True),
                RunbookStep(5, "Monitor for another 5 minutes", 5, "SRE", False),
                RunbookStep(6, "Shift remaining 50% if needed", 3, "DevOps", True),
                RunbookStep(7, "Continue monitoring until peak subsides", 30, "SRE", False)
            ],
            post_validation=[
                "Error rate < 0.1%",
                "CPU < 70% in all regions",
                "Response times normal"
            ]
        )

    def _create_peak_load_scale_up(self) -> Runbook:
        return Runbook(
            id="RB-011",
            name="Peak Load - Resource Scaling",
            type=RunbookType.PEAK_LOAD,
            priority=2,
            pre_requisites=[
                "Autoscaling configured",
                "Instance limits verified",
                "Budget alerts set"
            ],
            steps=[
                RunbookStep(1, "Trigger EC2 Auto Scaling scale-out", 2, "DevOps", True),
                RunbookStep(2, "Add Aurora read replicas", 5, "DBE", True),
                RunbookStep(3, "Scale ElastiCache cluster", 5, "SRE", True),
                RunbookStep(4, "Add Kafka brokers and expand partitions", 10, "SRE", True),
                RunbookStep(5, "Increase DynamoDB RCU/WCU", 1, "DBE", True),
                RunbookStep(6, "Verify all resources scaled successfully", 5, "SRE", False),
                RunbookStep(7, "Monitor cost dashboard", 5, "FinOps", False)
            ],
            post_validation=[
                "All resources in desired state",
                "Throughput improved",
                "Within budget thresholds"
            ]
        )

    def _create_post_failover_validation(self) -> Runbook:
        return Runbook(
            id="RB-012",
            name="Post-Failover Full Validation & Return to Normal",
            type=RunbookType.REGION_FAILURE,
            priority=1,
            pre_requisites=[
                "Failover completed",
                "Original primary region restored",
                "Replication healthy"
            ],
            steps=[
                RunbookStep(1, "Run full end-to-end test suite", 30, "QA", False),
                RunbookStep(2, "Verify transaction reconciliation", 20, "Finance/QA", False),
                RunbookStep(3, "Check all database backups", 10, "DBE", True),
                RunbookStep(4, "Validate security and compliance controls", 15, "Security", False),
                RunbookStep(5, "Re-establish original primary as secondary", 30, "SRE/DBE", True),
                RunbookStep(6, "Gradually shift traffic back to original primary", 20, "DevOps", False),
                RunbookStep(7, "Update runbooks with lessons learned", 60, "SRE", False)
            ],
            post_validation=[
                "All tests passing",
                "No discrepancies found",
                "Architecture back to desired state"
            ]
        )

    def generate_all_runbooks_report(self) -> str:
        report = []
        report.append("=" * 100)
        report.append("PRODUCTION DR RUNBOOKS - 12 RUNBOOKS FOR PAYMENT SYSTEMS")
        report.append("=" * 100)
        report.append("")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total Runbooks: {len(self.runbooks)}")
        report.append("")
        report.append("-" * 100)
        
        for rb in self.runbooks:
            total_time = sum(step.estimated_time_min for step in rb.steps)
            automated_steps = sum(1 for step in rb.steps if step.is_automated)
            report.append("")
            report.append(f"RUNBOOK {rb.id}: {rb.name}")
            report.append(f"  Type: {rb.type.value}")
            report.append(f"  Priority: {rb.priority}")
            report.append(f"  Total Estimated Time: {total_time} minutes")
            report.append(f"  Automated Steps: {automated_steps}/{len(rb.steps)}")
            report.append("")
            report.append("  PRE-REQUISITES:")
            for pr in rb.pre_requisites:
                report.append(f"    - {pr}")
            report.append("")
            report.append("  STEPS:")
            for step in rb.steps:
                auto = "[AUTO]" if step.is_automated else "[MANUAL]"
                report.append(f"    {step.step_number}. {auto} {step.description} ({step.estimated_time_min}min - {step.responsible_team})")
            report.append("")
            report.append("  POST-VALIDATION:")
            for pv in rb.post_validation:
                report.append(f"    - {pv}")
            report.append("")
            report.append("-" * 100)
        
        return "\n".join(report)

    def get_runbook_by_id(self, runbook_id: str) -> Runbook:
        for rb in self.runbooks:
            if rb.id == runbook_id:
                return rb
        return None


def main():
    manager = DRRunbookManager()
    print(manager.generate_all_runbooks_report())
    return 0


if __name__ == "__main__":
    sys.exit(main())
