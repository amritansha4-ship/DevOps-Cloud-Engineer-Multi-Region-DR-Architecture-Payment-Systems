#!/usr/bin/env python3
import sys
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Tuple


class ArchitectureType(Enum):
    ACTIVE_ACTIVE = "Active-Active"
    ACTIVE_PASSIVE = "Active-Passive"


@dataclass
class ArchitectureMetric:
    name: str
    active_active_score: float
    active_passive_score: float
    weight: float
    description: str


class DREvaluation:
    def __init__(self):
        self.metrics = [
            ArchitectureMetric(
                "RTO (Recovery Time Objective)",
                1.0,
                0.6,
                0.25,
                "Time to restore service after failure"
            ),
            ArchitectureMetric(
                "RPO (Recovery Point Objective)",
                1.0,
                0.5,
                0.20,
                "Data loss tolerance"
            ),
            ArchitectureMetric(
                "Cost",
                0.5,
                1.0,
                0.15,
                "Infrastructure and operational costs"
            ),
            ArchitectureMetric(
                "Complexity",
                0.6,
                1.0,
                0.10,
                "Implementation and maintenance complexity"
            ),
            ArchitectureMetric(
                "Performance",
                1.0,
                0.7,
                0.15,
                "Latency and throughput during normal operation"
            ),
            ArchitectureMetric(
                "Scalability",
                1.0,
                0.8,
                0.10,
                "Ability to scale horizontally across regions"
            ),
            ArchitectureMetric(
                "Data Consistency",
                0.7,
                1.0,
                0.05,
                "Data consistency guarantees"
            ),
        ]

    def calculate_scores(self) -> Tuple[float, float]:
        aa_total = 0.0
        ap_total = 0.0

        for metric in self.metrics:
            aa_total += metric.active_active_score * metric.weight
            ap_total += metric.active_passive_score * metric.weight

        return aa_total, ap_total

    def generate_comparison_report(self) -> str:
        report = []
        report.append("=" * 80)
        report.append("MULTI-REGION DR ARCHITECTURE EVALUATION: ACTIVE-ACTIVE vs ACTIVE-PASSIVE")
        report.append("=" * 80)
        report.append("")

        aa_score, ap_score = self.calculate_scores()

        report.append(f"{'Metric':<40} {'Active-Active':<15} {'Active-Passive':<15} {'Weight':<10}")
        report.append("-" * 80)
        for metric in self.metrics:
            report.append(
                f"{metric.name:<40} {metric.active_active_score:<15.2f} {metric.active_passive_score:<15.2f} {metric.weight:<10.2f}"
            )
        report.append("-" * 80)
        report.append(
            f"{'WEIGHTED SCORE':<40} {aa_score:<15.2f} {ap_score:<15.2f}"
        )
        report.append("")

        if aa_score > ap_score:
            report.append("RECOMMENDATION: Active-Active Architecture is recommended for payment systems")
        else:
            report.append("RECOMMENDATION: Active-Passive Architecture is recommended for payment systems")
        report.append("")
        report.append("=" * 80)
        report.append("")
        report.append("ACTIVE-ACTIVE ARCHITECTURE DETAILS:")
        report.append("- Traffic routed to both regions simultaneously")
        report.append("- Read/write operations in both regions")
        report.append("- Automatic failover with near-zero RTO")
        report.append("- Higher infrastructure costs")
        report.append("- Requires conflict resolution mechanisms")
        report.append("- Better user experience with lower latency")
        report.append("")
        report.append("ACTIVE-PASSIVE ARCHITECTURE DETAILS:")
        report.append("- Only primary region handles traffic")
        report.append("- Secondary region on standby (warm/cold)")
        report.append("- Manual or semi-automatic failover")
        report.append("- Lower infrastructure costs")
        report.append("- Simpler implementation")
        report.append("- Higher RTO/RPO compared to active-active")
        report.append("")
        report.append("=" * 80)

        return "\n".join(report)

    def export_to_markdown(self, filename: str) -> None:
        with open(filename, 'w') as f:
            f.write(self.generate_comparison_report())
        print(f"Report exported to {filename}")


def main():
    evaluator = DREvaluation()
    print(evaluator.generate_comparison_report())

    evaluator.export_to_markdown("architecture_evaluation_report.txt")

    return 0


if __name__ == "__main__":
    sys.exit(main())
