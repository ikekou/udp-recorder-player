"""タイミング測定ヘルパー

テスト時の時間精度測定用ユーティリティ
"""

import time
from typing import List, Tuple
from dataclasses import dataclass


@dataclass
class TimingMeasurement:
    """タイミング測定結果"""
    expected_interval: float
    actual_interval: float
    error: float
    error_percentage: float


def measure_timing_accuracy(timestamps: List[float], 
                          expected_intervals: List[float],
                          tolerance: float = 0.01) -> List[TimingMeasurement]:
    """タイミング精度を測定
    
    Args:
        timestamps: 実際のタイムスタンプリスト
        expected_intervals: 期待される間隔リスト
        tolerance: 許容誤差（秒）
    
    Returns:
        測定結果のリスト
    """
    measurements = []
    
    for i in range(len(expected_intervals)):
        if i + 1 < len(timestamps):
            actual_interval = timestamps[i + 1] - timestamps[i]
            expected_interval = expected_intervals[i]
            error = abs(actual_interval - expected_interval)
            error_percentage = (error / expected_interval) * 100 if expected_interval > 0 else 0
            
            measurements.append(TimingMeasurement(
                expected_interval=expected_interval,
                actual_interval=actual_interval,
                error=error,
                error_percentage=error_percentage
            ))
    
    return measurements


def assert_timing_accuracy(timestamps: List[float], 
                         expected_intervals: List[float],
                         tolerance: float = 0.01):
    """タイミング精度をアサート
    
    Args:
        timestamps: 実際のタイムスタンプリスト
        expected_intervals: 期待される間隔リスト
        tolerance: 許容誤差（秒）
    
    Raises:
        AssertionError: 精度が許容範囲を超えた場合
    """
    measurements = measure_timing_accuracy(timestamps, expected_intervals, tolerance)
    
    for i, measurement in enumerate(measurements):
        assert measurement.error <= tolerance, (
            f"Timing error at interval {i}: "
            f"expected {measurement.expected_interval}s, "
            f"got {measurement.actual_interval}s "
            f"(error: {measurement.error}s, {measurement.error_percentage:.2f}%)"
        )


class PrecisionTimer:
    """高精度タイマー"""
    
    def __init__(self):
        self.start_time = None
        self.lap_times = []
    
    def start(self):
        """タイマー開始"""
        self.start_time = time.time()
        self.lap_times = [self.start_time]
    
    def lap(self) -> float:
        """ラップタイム記録"""
        current_time = time.time()
        self.lap_times.append(current_time)
        return current_time - self.start_time
    
    def get_intervals(self) -> List[float]:
        """各ラップ間の間隔を取得"""
        intervals = []
        for i in range(1, len(self.lap_times)):
            intervals.append(self.lap_times[i] - self.lap_times[i-1])
        return intervals
    
    def get_timestamps(self) -> List[float]:
        """全タイムスタンプを取得"""
        return self.lap_times.copy()
