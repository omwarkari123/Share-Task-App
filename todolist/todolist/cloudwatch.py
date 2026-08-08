"""
CloudWatch integration module for EKS monitoring
Provides utilities for CloudWatch logs, metrics, and alarms
"""
import logging
import json
import boto3
from datetime import datetime
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class CloudWatchMetrics:
    """
    Helper class for sending custom metrics to CloudWatch
    """
    
    def __init__(self, namespace: str = 'TodoApp/EKS', region: str = 'ap-south-1'):
        self.namespace = namespace
        self.region = region
        try:
            self.client = boto3.client('cloudwatch', region_name=region)
        except Exception as e:
            logger.error(f"Failed to initialize CloudWatch metrics client: {e}")
            self.client = None
    
    def put_metric_data(self, metric_name: str, value: float, unit: str = 'Count',
                       dimensions: Optional[Dict[str, str]] = None):
        """
        Send a custom metric to CloudWatch
        
        Args:
            metric_name: Name of the metric
            value: Metric value
            unit: Unit of measurement (Count, Seconds, Bytes, etc.)
            dimensions: Optional dictionary of dimension names and values
        """
        if not self.client:
            return
        
        try:
            metric_data = {
                'MetricName': metric_name,
                'Value': value,
                'Unit': unit,
                'Timestamp': datetime.utcnow()
            }
            
            if dimensions:
                metric_data['Dimensions'] = [
                    {'Name': k, 'Value': v} for k, v in dimensions.items()
                ]
            
            self.client.put_metric_data(
                Namespace=self.namespace,
                MetricData=[metric_data]
            )
            logger.debug(f"Sent metric {metric_name}={value} to CloudWatch")
        except Exception as e:
            logger.error(f"Failed to send metric to CloudWatch: {e}")


class CloudWatchAlarms:
    """
    Helper class for managing CloudWatch alarms
    """
    
    def __init__(self, region: str = 'ap-south-1'):
        self.region = region
        try:
            self.client = boto3.client('cloudwatch', region_name=region)
        except Exception as e:
            logger.error(f"Failed to initialize CloudWatch alarms client: {e}")
            self.client = None
    
    def create_alarm(self, alarm_name: str, metric_name: str, namespace: str,
                    threshold: float, comparison_operator: str = 'GreaterThanThreshold',
                    evaluation_periods: int = 1, period: int = 300,
                    statistic: str = 'Average', alarm_actions: Optional[list] = None):
        """
        Create a CloudWatch alarm
        
        Args:
            alarm_name: Name of the alarm
            metric_name: CloudWatch metric name
            namespace: CloudWatch namespace
            threshold: Alarm threshold value
            comparison_operator: Comparison operator (GreaterThanThreshold, LessThanThreshold, etc.)
            evaluation_periods: Number of periods to evaluate
            period: Period in seconds
            statistic: Statistic to use (Average, Sum, Maximum, Minimum, SampleCount)
            alarm_actions: List of SNS topic ARNs or other action ARNs
        """
        if not self.client:
            return
        
        try:
            params = {
                'AlarmName': alarm_name,
                'MetricName': metric_name,
                'Namespace': namespace,
                'Threshold': threshold,
                'ComparisonOperator': comparison_operator,
                'EvaluationPeriods': evaluation_periods,
                'Period': period,
                'Statistic': statistic,
            }
            
            if alarm_actions:
                params['AlarmActions'] = alarm_actions
            
            self.client.put_metric_alarm(**params)
            logger.info(f"Created alarm: {alarm_name}")
        except Exception as e:
            logger.error(f"Failed to create alarm: {e}")


class CloudWatchLogs:
    """
    Helper class for CloudWatch Logs operations
    """
    
    def __init__(self, log_group: str = '/aws/eks/todolist-app', region: str = 'ap-south-1'):
        self.log_group = log_group
        self.region = region
        try:
            self.client = boto3.client('logs', region_name=region)
        except Exception as e:
            logger.error(f"Failed to initialize CloudWatch Logs client: {e}")
            self.client = None
    
    def create_log_group(self):
        """Create a log group if it doesn't exist"""
        if not self.client:
            return
        
        try:
            self.client.create_log_group(logGroupName=self.log_group)
            logger.info(f"Created log group: {self.log_group}")
        except self.client.exceptions.ResourceAlreadyExistsException:
            logger.debug(f"Log group already exists: {self.log_group}")
        except Exception as e:
            logger.error(f"Failed to create log group: {e}")
    
    def create_metric_filter(self, filter_name: str, filter_pattern: str,
                            metric_name: str, metric_value: str = '1',
                            namespace: str = 'TodoApp/EKS'):
        """
        Create a metric filter to extract metrics from logs
        
        Args:
            filter_name: Name of the filter
            filter_pattern: Log filter pattern
            metric_name: Name of the metric to create
            metric_value: Value to assign to the metric
            namespace: CloudWatch namespace
        """
        if not self.client:
            return
        
        try:
            self.client.put_metric_filter(
                logGroupName=self.log_group,
                filterName=filter_name,
                filterPattern=filter_pattern,
                metricTransformations=[{
                    'metricName': metric_name,
                    'metricNamespace': namespace,
                    'metricValue': metric_value,
                    'defaultValue': 0
                }]
            )
            logger.info(f"Created metric filter: {filter_name}")
        except Exception as e:
            logger.error(f"Failed to create metric filter: {e}")


# Singleton instances
_metrics = None
_alarms = None
_logs = None


def get_metrics() -> CloudWatchMetrics:
    """Get or create CloudWatch metrics instance"""
    global _metrics
    if _metrics is None:
        _metrics = CloudWatchMetrics()
    return _metrics


def get_alarms() -> CloudWatchAlarms:
    """Get or create CloudWatch alarms instance"""
    global _alarms
    if _alarms is None:
        _alarms = CloudWatchAlarms()
    return _alarms


def get_logs() -> CloudWatchLogs:
    """Get or create CloudWatch logs instance"""
    global _logs
    if _logs is None:
        _logs = CloudWatchLogs()
    return _logs
