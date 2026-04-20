#!/usr/bin/env python3
from flask import Flask, render_template, jsonify
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from architecture.architecture_evaluation import DREvaluation
from architecture.cost_estimator import CostEstimator, RegionConfig
from database.aurora_replication import AuroraReplicationManager, AuroraConfig
from database.dynamodb_replication import DynamoDBReplicationManager, DynamoDBTableConfig
from cache_messaging.redis_replication import RedisReplicationManager, RedisConfig
from cache_messaging.kafka_replication import KafkaReplicationManager, KafkaConfig
from runbooks.dr_runbooks import DRRunbookManager
from validation.rto_rpo_validation import RTORPOValidator
from compliance.compliance_mapping import ComplianceMapper

app = Flask(__name__)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/architecture')
def get_architecture():
    evaluator = DREvaluation()
    aa_score, ap_score = evaluator.calculate_scores()
    
    return jsonify({
        'active_active_score': aa_score,
        'active_passive_score': ap_score,
        'recommendation': 'Active-Active' if aa_score > ap_score else 'Active-Passive'
    })


@app.route('/api/cost')
def get_cost():
    estimator = CostEstimator()
    primary = RegionConfig("ap-south-1 (Mumbai)", "c5.2xlarge", 8, 2000)
    secondary = RegionConfig("ap-south-2 (Hyderabad)", "c5.2xlarge", 8, 2000)
    aa_cost = estimator.estimate_active_active_cost(primary, secondary)
    ap_cost = estimator.estimate_active_passive_cost(primary, secondary)
    
    return jsonify({
        'active_active': aa_cost,
        'active_passive': ap_cost
    })


@app.route('/api/rto_rpo')
def get_rto_rpo():
    validator = RTORPOValidator()
    validator.run_all_simulations()
    results = validator.export_results_to_dict()
    return jsonify(results)


@app.route('/api/compliance')
def get_compliance():
    mapper = ComplianceMapper()
    requirements = []
    for req in mapper.requirements:
        requirements.append({
            'id': req.id,
            'framework': req.framework.value,
            'requirement': req.requirement,
            'implemented': req.implemented,
            'priority': req.priority,
            'design_decision': req.design_decision
        })
    
    total = len(requirements)
    implemented = sum(1 for r in requirements if r['implemented'])
    
    return jsonify({
        'requirements': requirements,
        'total': total,
        'implemented': implemented,
        'percentage': (implemented / total * 100) if total > 0 else 0
    })


@app.route('/api/runbooks')
def get_runbooks():
    manager = DRRunbookManager()
    runbooks = []
    for rb in manager.runbooks:
        steps = []
        for step in rb.steps:
            steps.append({
                'step_number': step.step_number,
                'description': step.description,
                'estimated_time_min': step.estimated_time_min,
                'responsible_team': step.responsible_team,
                'is_automated': step.is_automated
            })
        
        runbooks.append({
            'id': rb.id,
            'name': rb.name,
            'type': rb.type.value,
            'priority': rb.priority,
            'steps': steps,
            'pre_requisites': rb.pre_requisites,
            'post_validation': rb.post_validation
        })
    
    return jsonify({'runbooks': runbooks})


@app.route('/api/database')
def get_database():
    aurora_manager = AuroraReplicationManager()
    aurora_config = AuroraConfig(
        "payment-db", "ap-south-1", "ap-south-2",
        "db.r6g.xlarge", 3, "15.4", 1000, 35
    )
    aurora_global = aurora_manager.generate_aurora_global_db_config(aurora_config)
    
    dynamo_manager = DynamoDBReplicationManager()
    dynamo_config = DynamoDBTableConfig(
        "payment-transactions", "ap-south-1", ["ap-south-2"],
        1000, 500, "PAY_PER_REQUEST", True
    )
    dynamo_global = dynamo_manager.generate_global_tables_config(dynamo_config)
    
    return jsonify({
        'aurora': aurora_global,
        'dynamodb': dynamo_global
    })


@app.route('/api/cache_messaging')
def get_cache_messaging():
    redis_manager = RedisReplicationManager()
    redis_config = RedisConfig(
        "payment-cache", "ap-south-1", "ap-south-2",
        "cache.r6g.xlarge", 3, "7.1", True, True
    )
    redis_global = redis_manager.generate_global_datastore_config(redis_config)
    
    kafka_manager = KafkaReplicationManager()
    kafka_config = KafkaConfig(
        "payment-kafka", "ap-south-1", ["ap-south-2"],
        "kafka.m5.large", 6, "3.5.1", 1000, 3
    )
    kafka_link = kafka_manager.generate_cluster_linking_config(kafka_config)
    
    return jsonify({
        'redis': redis_global,
        'kafka': kafka_link
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
