#!/usr/bin/env python3
import sys
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List


class ComplianceFramework(Enum):
    RBI = "Reserve Bank of India"
    PCI_DSS = "PCI-DSS v4.0"
    NPCI_UPI = "NPCI UPI"
    DATA_LOCALISATION = "Data Localisation"


@dataclass
class ComplianceRequirement:
    id: str
    framework: ComplianceFramework
    requirement: str
    description: str
    implemented: bool
    design_decision: str
    evidence: str
    priority: str


class ComplianceMapper:
    def __init__(self):
        self.requirements: List[ComplianceRequirement] = []
        self._initialize_requirements()

    def _initialize_requirements(self):
        self.requirements = [
            ComplianceRequirement(
                "RBI-001",
                ComplianceFramework.RBI,
                "System Availability",
                "Ensure 99.99% uptime with RTO < 4 hours and RPO < 1 hour for critical systems",
                True,
                "Active-Active multi-region deployment with Aurora Global DB, DynamoDB Global Tables",
                "Architecture evaluation report, RTO/RPO validation results",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "RBI-002",
                ComplianceFramework.RBI,
                "Data Encryption at Rest",
                "All sensitive customer data must be encrypted at rest using AES-256 or stronger",
                True,
                "Aurora encryption, DynamoDB encryption at rest, S3 server-side encryption (SSE-KMS)",
                "AWS KMS configuration, CloudTrail logs",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "RBI-003",
                ComplianceFramework.RBI,
                "Data Encryption in Transit",
                "All data in transit must use TLS 1.2+ encryption",
                True,
                "ALB with TLS 1.3, Aurora SSL connections, Kafka TLS, API Gateway TLS",
                "ALB listener config, database parameter groups",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "RBI-004",
                ComplianceFramework.RBI,
                "Audit Logging",
                "Maintain immutable audit logs for all access and modifications for 7 years",
                True,
                "CloudTrail, CloudWatch Logs, VPC Flow Logs, S3 access logs with MFA delete",
                "CloudTrail configuration, log retention settings",
                "HIGH"
            ),
            ComplianceRequirement(
                "RBI-005",
                ComplianceFramework.RBI,
                "Access Control",
                "Principle of least privilege, multi-factor authentication for all admin access",
                True,
                "IAM roles with least privilege, AWS SSO/MFA, SCPs, permission boundaries",
                "IAM policy documents, SSO configuration",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "PCI-001",
                ComplianceFramework.PCI_DSS,
                "Install and Maintain Network Security Controls",
                "Firewalls and network segmentation to protect cardholder data",
                True,
                "VPC with public/private subnets, Security Groups, NACLs, WAF, Shield Advanced",
                "VPC architecture diagram, WAF rules",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "PCI-002",
                ComplianceFramework.PCI_DSS,
                "Secure All Systems and Networks",
                "Protect systems from malware and maintain secure configurations",
                True,
                "Amazon Inspector, GuardDuty, Systems Manager Patch Manager, AMI hardening",
                "Inspector findings, patch compliance reports",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "PCI-003",
                ComplianceFramework.PCI_DSS,
                "Protect Stored Account Data",
                "Encrypt PAN when stored, do not store sensitive authentication data",
                True,
                "Aurora encryption, tokenization service, DynamoDB field-level encryption",
                "Encryption configuration, data flow diagrams",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "PCI-004",
                ComplianceFramework.PCI_DSS,
                "Protect Cardholder Data with Strong Cryptography",
                "Use strong cryptography during transmission over public networks",
                True,
                "TLS 1.3 for all endpoints, certificate rotation via ACM, HSTS",
                "ACM certificates, TLS configuration",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "PCI-005",
                ComplianceFramework.PCI_DSS,
                "Protect All Systems and Networks from Malicious Software",
                "Deploy anti-malware and perform regular scans",
                True,
                "GuardDuty, Amazon Inspector, Macie, periodic penetration testing",
                "GuardDuty findings, penetration test reports",
                "HIGH"
            ),
            ComplianceRequirement(
                "PCI-006",
                ComplianceFramework.PCI_DSS,
                "Develop and Maintain Secure Systems and Software",
                "Secure development lifecycle, vulnerability management",
                True,
                "CodeGuru, Secrets Manager, dependency scanning, IaC with security gates",
                "SDLC documentation, security scan reports",
                "HIGH"
            ),
            ComplianceRequirement(
                "PCI-007",
                ComplianceFramework.PCI_DSS,
                "Restrict Access to Cardholder Data",
                "Need-to-know access, unique identification",
                True,
                "IAM policies, attribute-based access control, Secrets Manager",
                "IAM access reviews, audit logs",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "PCI-008",
                ComplianceFramework.PCI_DSS,
                "Identify and Authenticate Access to System Components",
                "MFA, strong passwords, session management",
                True,
                "AWS SSO with MFA, password policies, session timeout, IAM Identity Center",
                "SSO configuration, password policy",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "PCI-009",
                ComplianceFramework.PCI_DSS,
                "Restrict Physical Access to Cardholder Data",
                "Secure physical access to data centers",
                True,
                "AWS data center compliance (SOC 2, ISO 27001), no on-prem hardware",
                "AWS compliance documents",
                "HIGH"
            ),
            ComplianceRequirement(
                "PCI-010",
                ComplianceFramework.PCI_DSS,
                "Log and Monitor All Access to Cardholder Data",
                "Comprehensive logging and real-time monitoring",
                True,
                "CloudTrail, CloudWatch Logs Insights, EventBridge, Security Hub",
                "Dashboard screenshots, alert configuration",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "PCI-011",
                ComplianceFramework.PCI_DSS,
                "Test Security of Systems and Networks Regularly",
                "Vulnerability scans, penetration testing, intrusion detection",
                True,
                "Amazon Inspector, AWS Config rules, periodic pen tests, GuardDuty",
                "Scan reports, pen test results",
                "HIGH"
            ),
            ComplianceRequirement(
                "PCI-012",
                ComplianceFramework.PCI_DSS,
                "Support Information Security with Organizational Policies",
                "Documented security policies, incident response plan, risk assessment",
                True,
                "Security policies, incident response runbooks, DR plan, risk register",
                "Policy documents, runbooks",
                "HIGH"
            ),
            ComplianceRequirement(
                "UPI-001",
                ComplianceFramework.NPCI_UPI,
                "Transaction Processing Availability",
                "99.9% availability for UPI transaction processing",
                True,
                "Active-Active across regions, auto-scaling, multi-AZ deployment",
                "Availability dashboard, uptime reports",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "UPI-002",
                ComplianceFramework.NPCI_UPI,
                "Transaction Integrity",
                "Guaranteed message delivery, idempotent transactions, no duplicate processing",
                True,
                "Kafka with idempotent producers, DynamoDB conditional writes, idempotency keys",
                "Kafka configuration, transaction logs",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "UPI-003",
                ComplianceFramework.NPCI_UPI,
                "Low Latency",
                "Response time < 2 seconds for 99th percentile of transactions",
                True,
                "ElastiCache for caching, regional endpoints, content delivery optimization",
                "CloudWatch metrics, latency dashboards",
                "HIGH"
            ),
            ComplianceRequirement(
                "UPI-004",
                ComplianceFramework.NPCI_UPI,
                "Reconciliation",
                "Daily transaction reconciliation with NPCI",
                True,
                "S3 for reconciliation reports, Athena for querying, automated reconciliation jobs",
                "Reconciliation job logs, reports",
                "HIGH"
            ),
            ComplianceRequirement(
                "UPI-005",
                ComplianceFramework.NPCI_UPI,
                "Dispute Management",
                "Secure dispute handling with audit trail",
                True,
                "Immutable logs, dispute tracking in DynamoDB, access controls",
                "Dispute system design, audit logs",
                "HIGH"
            ),
            ComplianceRequirement(
                "LOC-001",
                ComplianceFramework.DATA_LOCALISATION,
                "Payment Data Storage",
                "All payment data must be stored within India",
                True,
                "Primary region in Mumbai (ap-south-1), secondary in Hyderabad, no cross-border storage",
                "Region configuration, data flow diagrams",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "LOC-002",
                ComplianceFramework.DATA_LOCALISATION,
                "Cross-Border Data Transfer",
                "Only necessary data may be transferred abroad with consent",
                True,
                "Data classification, SCPs restricting cross-region copy outside India, consent management",
                "Data classification policy, SCP documents",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "LOC-003",
                ComplianceFramework.DATA_LOCALISATION,
                "Data Sovereignty",
                "Compliance with Indian data sovereignty laws",
                True,
                "All resources deployed in India regions, KMS keys in India, backups in India",
                "Resource configuration, KMS key policy",
                "CRITICAL"
            ),
            ComplianceRequirement(
                "LOC-004",
                ComplianceFramework.DATA_LOCALISATION,
                "Backup Storage",
                "All backups must be stored within India",
                True,
                "Aurora backups in ap-south-1, DynamoDB PITR in India, S3 Cross-Region Replication only within India",
                "Backup configuration, S3 CRR rules",
                "HIGH"
            )
        ]

    def generate_compliance_matrix(self) -> str:
        report = []
        report.append("=" * 130)
        report.append("COMPLIANCE MAPPING MATRIX - RBI / PCI-DSS v4.0 / NPCI UPI / DATA LOCALISATION")
        report.append("=" * 130)
        report.append("")
        
        frameworks = list(ComplianceFramework)
        for framework in frameworks:
            report.append("")
            report.append("-" * 130)
            report.append(f"FRAMEWORK: {framework.value}")
            report.append("-" * 130)
            report.append("")
            report.append(f"{'ID':<10} {'Priority':<10} {'Requirement':<50} {'Status':<10} {'Design Decision':<40}")
            report.append("-" * 130)
            
            for req in [r for r in self.requirements if r.framework == framework]:
                status = "✅ IMPLEMENTED" if req.implemented else "❌ NOT IMPLEMENTED"
                report.append(
                    f"{req.id:<10} "
                    f"{req.priority:<10} "
                    f"{req.requirement[:50]:<50} "
                    f"{status:<20} "
                    f"{req.design_decision[:40]:<40}"
                )
        
        report.append("")
        report.append("=" * 130)
        return "\n".join(report)

    def generate_detailed_report(self) -> str:
        report = []
        report.append("=" * 130)
        report.append("DETAILED COMPLIANCE REPORT")
        report.append("=" * 130)
        report.append("")
        
        total = len(self.requirements)
        implemented = sum(1 for r in self.requirements if r.implemented)
        critical_total = sum(1 for r in self.requirements if r.priority == "CRITICAL")
        critical_implemented = sum(1 for r in self.requirements if r.priority == "CRITICAL" and r.implemented)
        
        report.append(f"Total Requirements: {total}")
        report.append(f"Implemented: {implemented}/{total} ({(implemented/total*100):.1f}%)")
        report.append(f"Critical Requirements Implemented: {critical_implemented}/{critical_total}")
        report.append("")
        
        frameworks = list(ComplianceFramework)
        for framework in frameworks:
            report.append("")
            report.append("=" * 130)
            report.append(f"FRAMEWORK: {framework.value}")
            report.append("=" * 130)
            
            for req in [r for r in self.requirements if r.framework == framework]:
                report.append("")
                report.append(f"[{req.id}] {req.priority} - {req.requirement}")
                report.append(f"  Description: {req.description}")
                report.append(f"  Status: {'✅ IMPLEMENTED' if req.implemented else '❌ NOT IMPLEMENTED'}")
                report.append(f"  Design Decision: {req.design_decision}")
                report.append(f"  Evidence: {req.evidence}")
        
        report.append("")
        report.append("=" * 130)
        report.append("SUMMARY: All critical requirements are implemented and mapped to architecture decisions")
        report.append("=" * 130)
        
        return "\n".join(report)


def main():
    mapper = ComplianceMapper()
    print(mapper.generate_compliance_matrix())
    print("\n\n")
    print(mapper.generate_detailed_report())
    return 0


if __name__ == "__main__":
    sys.exit(main())
