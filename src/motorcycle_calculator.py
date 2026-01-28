"""电动摩托车动力匹配计算模块."""

from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class MotorParams:
    """电机参数."""

    power: float  # 功率 (kW)
    torque: float  # 扭矩 (N·m)
    speed: float  # 转速 (rpm)
    efficiency: float  # 效率 (%)


@dataclass
class BatteryParams:
    """电池参数."""

    capacity: float  # 容量 (kWh)
    voltage: float  # 电压 (V)
    current: float  # 放电电流 (A)
    range: float  # 续航 (km)
    weight: float  # 重量 (kg)


class MotorcycleCalculator:
    """电动摩托车动力匹配计算器."""

    def __init__(self):
        """初始化计算器."""
        # 默认参数
        self.default_motorcycle_weight = 120  # kg
        self.default_air_coefficient = 0.5
        self.default_rolling_resistance = 0.015
        self.default_motor_efficiency = 0.90
        self.default_battery_efficiency = 0.95
        self.default_transmission_efficiency = 0.95

    def match_powertrain(
        self,
        max_speed: float,
        range_km: float,
        rider_weight: float = 75,
        motorcycle_weight: float = None,
        air_coefficient: float = None,
        rolling_resistance: float = None,
        motor_efficiency: float = None,
        battery_efficiency: float = None,
        transmission_efficiency: float = None,
        acceleration_time: float = 5.0,
        battery_voltage: float = 48,
        motor_type: str = "mid",
        front_wheel_size: float = 17,
        rear_wheel_size: float = 17,
        wheelbase: float = None,
        body_length: float = None,
        body_width: float = None,
        body_height: float = None,
        seat_height: float = None,
        ground_clearance: float = None,
    ) -> Dict[str, Any]:
        """
        进行完整的动力匹配计算.

        Args:
            max_speed: 最高车速 (km/h)
            range_km: 续航里程 (km)
            rider_weight: 骑手重量 (kg)
            motorcycle_weight: 摩托车整备质量 (kg)
            air_coefficient: 空气阻力系数
            rolling_resistance: 滚动阻力系数
            motor_efficiency: 电机效率 (0-1)
            battery_efficiency: 电池效率 (0-1)
            transmission_efficiency: 传动效率 (0-1)
            acceleration_time: 加速时间到最高速 (s)
            battery_voltage: 电池电压 (V)
            motor_type: 电机类型 ('mid', 'hub', 'side')
            front_wheel_size: 前轮尺寸 (英寸)
            rear_wheel_size: 后轮尺寸 (英寸)
            wheelbase: 轴距 (mm)
            body_length: 车身长 (mm)
            body_width: 车身宽 (mm)
            body_height: 车身高 (mm)
            seat_height: 座高 (mm)
            ground_clearance: 离地间隙 (mm)

        Returns:
            Dict[str, Any]: 包含电机和电池参数的字典
        """
        # 使用自定义参数或默认值
        mw = motorcycle_weight if motorcycle_weight is not None else self.default_motorcycle_weight
        ac = air_coefficient if air_coefficient is not None else self.default_air_coefficient
        rr = rolling_resistance if rolling_resistance is not None else self.default_rolling_resistance
        me = motor_efficiency if motor_efficiency is not None else self.default_motor_efficiency
        be = battery_efficiency if battery_efficiency is not None else self.default_battery_efficiency
        te = transmission_efficiency if transmission_efficiency is not None else self.default_transmission_efficiency

        # 根据电机类型调整效率
        me = self._adjust_efficiency_by_motor_type(me, motor_type)
        
        # 根据轮径调整滚动阻力系数（大轮子滚动阻力更小）
        rr = self._adjust_rolling_resistance_by_wheel_size(rr, rear_wheel_size)

        # 计算电机功率（传入轮径参数）
        rated_power, max_power = self._calculate_motor_power(
            max_speed, mw, ac, rr, me, te, acceleration_time, rear_wheel_size, motor_type
        )
        motor_params = self._create_motor_params(rated_power, max_power, me)

        # 计算电池参数
        battery_params = self._calculate_battery_params(
            max_speed, range_km, rider_weight, mw, ac, rr, me, be, te, battery_voltage
        )

        # 计算制动距离
        brake_distance = self._calculate_brake_distance(max_speed, mw + battery_params.weight + rider_weight)

        # 计算线束和空开参数
        wiring_params = self._calculate_wiring_params(max_power, battery_voltage)

        return {
            "motor": {
                "rated_power_kw": motor_params.power,
                "max_power_kw": max_power,
                "torque_nm": motor_params.torque,
                "speed_rpm": motor_params.speed,
                "efficiency_percent": motor_params.efficiency,
            },
            "battery": {
                "capacity_kwh": battery_params.capacity,
                "voltage_v": battery_params.voltage,
                "current_a": battery_params.current,
                "range_km": battery_params.range,
                "weight_kg": battery_params.weight,
            },
            "performance": {
                "total_weight_kg": mw + battery_params.weight + rider_weight,
                "acceleration_0_100_s": round((max_speed / 3.6) / (max_power / (mw * 0.01)), 2),
                "brake_distance_m": brake_distance,
            },
            "dimensions": {
                "wheelbase_mm": wheelbase if wheelbase is not None else 1400,
                "body_length_mm": body_length if body_length is not None else 2000,
                "body_width_mm": body_width if body_width is not None else 800,
                "body_height_mm": body_height if body_height is not None else 1100,
                "seat_height_mm": seat_height if seat_height is not None else 750,
                "ground_clearance_mm": ground_clearance if ground_clearance is not None else 150,
                "front_wheel_size_inch": front_wheel_size,
                "rear_wheel_size_inch": rear_wheel_size,
            },
            "wiring": wiring_params,
        }

    def _calculate_motor_power(
        self,
        max_speed: float,
        motorcycle_weight: float,
        air_coefficient: float,
        rolling_resistance: float,
        motor_efficiency: float,
        transmission_efficiency: float,
        acceleration_time: float,
        wheel_size_inch: float = 17,
        motor_type: str = "mid",
    ) -> tuple:
        """计算所需电机功率，返回(额定功率, 最大功率)."""
        v_max = max_speed / 3.6  # 转换为 m/s

        # 计算空气阻力功率
        air_power = (
            0.5 * 1.225 * air_coefficient * 0.5 * v_max**3 / 1000
        )

        # 计算滚动阻力功率
        rolling_power = (
            motorcycle_weight * 9.8 * rolling_resistance * v_max / 1000
        )

        # 计算轮子转动惯量影响（大轮子惯量更大，加速需要更多能量）
        # 轮径影响系数：基准17英寸，每增大1英寸增加约3%能量需求
        wheel_inertia_factor = 1.0 + (wheel_size_inch - 17) * 0.03
        
        # 计算加速所需功率（考虑轮子转动惯量）
        acceleration_power = (
            motorcycle_weight * v_max / acceleration_time / 1000 * wheel_inertia_factor
        )
        
        # 轮毂电机额外考虑簧下质量影响
        if motor_type == "hub":
            # 轮毂电机增加簧下质量，大轮影响更显著
            hub_penalty = 1.0 + (wheel_size_inch - 17) * 0.02
            acceleration_power *= hub_penalty

        # 额定功率（巡航功率 = 克服阻力）
        cruise_power = (air_power + rolling_power) / (
            motor_efficiency * transmission_efficiency
        )
        
        # 加上安全余量（不设硬性最低值，让计算更准确）
        rated_power = max(cruise_power * 1.1, 0.5)  # 10%余量，最低0.5kW
        
        # 最大功率 = 额定功率的2倍
        peak_power = rated_power * 2

        return rated_power, peak_power

    def _create_motor_params(
        self, rated_power: float, max_power: float, motor_efficiency: float
    ) -> MotorParams:
        """创建电机参数对象，基于额定功率."""
        rated_speed = 4000  # rpm
        torque = (rated_power * 1000 * 60) / (2 * 3.14159 * rated_speed)

        return MotorParams(
            power=round(rated_power, 2),
            torque=round(torque, 2),
            speed=rated_speed,
            efficiency=round(motor_efficiency * 100, 1),
        )

    def _calculate_battery_params(
        self,
        max_speed: float,
        range_km: float,
        rider_weight: float,
        motorcycle_weight: float,
        air_coefficient: float,
        rolling_resistance: float,
        motor_efficiency: float,
        battery_efficiency: float,
        transmission_efficiency: float,
        battery_voltage: float,
    ) -> BatteryParams:
        """计算电池参数."""
        total_weight = motorcycle_weight + rider_weight

        # 计算平均行驶功率（假设平均速度为最高速的60%）
        avg_speed = max_speed * 0.6
        avg_speed_ms = avg_speed / 3.6

        # 计算阻力功率
        air_power = (
            0.5 * 1.225 * air_coefficient * 0.5 * avg_speed_ms**3 / 1000
        )
        rolling_power = (
            total_weight * 9.8 * rolling_resistance * avg_speed_ms / 1000
        )

        # 总平均功率
        avg_power = (air_power + rolling_power) / (
            motor_efficiency * transmission_efficiency
        )

        # 所需能量（考虑效率）
        required_energy = (
            avg_power * (range_km / avg_speed) / battery_efficiency
        )

        # 电池参数
        capacity = required_energy  # kWh

        # 计算放电电流（假设2小时放电）
        discharge_time = 2  # hours
        current = (capacity * 1000) / discharge_time  # A

        # 电池重量估算（约3.5 kg/kWh）
        battery_weight = capacity * 3.5

        return BatteryParams(
            capacity=round(capacity, 2),
            voltage=battery_voltage,
            current=round(current, 2),
            range=range_km,
            weight=round(battery_weight, 2),
        )

    def _adjust_rolling_resistance_by_wheel_size(self, base_resistance: float, wheel_size_inch: float) -> float:
        """
        根据轮径调整滚动阻力系数.
        
        大轮子的优势：
        - 接地面积变形更小，滚动阻力更低
        - 每转行驶距离更长，单位距离转数少
        
        基准：17英寸，每增大1英寸降低约1.5%滚动阻力
        
        Args:
            base_resistance: 基础滚动阻力系数
            wheel_size_inch: 轮子尺寸 (英寸)
            
        Returns:
            float: 调整后的滚动阻力系数
        """
        # 轮径影响因子（17英寸为基准）
        size_factor = 1.0 - (wheel_size_inch - 17) * 0.015
        adjusted = base_resistance * size_factor
        
        # 确保在合理范围内（0.008-0.025）
        return max(0.008, min(adjusted, 0.025))

    def _adjust_efficiency_by_motor_type(self, base_efficiency: float, motor_type: str) -> float:
        """
        根据电机类型调整效率.
        
        Args:
            base_efficiency: 基础效率
            motor_type: 电机类型 ('mid', 'hub', 'side')
            
        Returns:
            float: 调整后的效率
        """
        # 不同电机类型的效率特性
        efficiency_adjustments = {
            'mid': 1.0,      # 中置电机效率最高（基准）
            'hub': 0.95,     # 轮毂电机，直驱但有轮毂电机特性
            'side': 0.90,    # 侧挂电机，需要链传，效率较低
        }
        
        adjustment = efficiency_adjustments.get(motor_type, 1.0)
        adjusted = base_efficiency * adjustment
        
        # 确保效率在合理范围内
        return min(adjusted, 0.98)

    def _calculate_brake_distance(self, max_speed_kmh: float, total_weight_kg: float) -> float:
        """
        计算制动距离.
        
        基于制动物理学：
        - 假设制动减速度为 0.8g （典型电动摩托车制动性能）
        - 从最高车速制动到完全停止
        
        公式: d = v² / (2 * a)
        其中: v = 速度 (m/s), a = 减速度 (m/s²)
        
        Args:
            max_speed_kmh: 最高车速 (km/h)
            total_weight_kg: 总重量 (kg)
            
        Returns:
            float: 制动距离 (m)
        """
        # 转换速度为 m/s
        v_ms = max_speed_kmh / 3.6
        
        # 制动减速度（考虑重量影响，重摩托车制动效果略差）
        # 基础减速度：0.8g（8m/s²）
        # 根据重量调整：越重减速度越小
        base_deceleration = 8.0  # m/s²
        
        # 重量影响因子（100-300kg范围内）
        weight_factor = 1.0 - (total_weight_kg - 100) / 1000  # 最多降低10%
        weight_factor = max(weight_factor, 0.92)  # 确保不低于0.92
        
        deceleration = base_deceleration * weight_factor
        
        # 计算制动距离
        brake_distance = (v_ms ** 2) / (2 * deceleration)
        
        return round(brake_distance, 2)

    def _calculate_wiring_params(self, max_power_kw: float, battery_voltage: float) -> dict:
        """
        计算线束参数和空开规格.
        
        根据电机最大功率和电池电压计算最大电流，
        然后根据电流选择合适的线径和空开规格。
        
        线径选择原则：
        - 铜线安全载流量约为 5-8A/mm²
        - 考虑1.5倍安全系数
        
        空开选择原则：
        - 选择大于最大电流1.25倍的标准规格
        
        Args:
            max_power_kw: 电机最大功率 (kW)
            battery_voltage: 电池电压 (V)
            
        Returns:
            dict: 包含最大电流、线径和空开规格的字典
        """
        # 计算最大电流（考虑10%余量）
        max_current = (max_power_kw * 1000 / battery_voltage) * 1.1
        
        # 线径计算：使用6A/mm²的安全载流量
        wire_cross_section = max_current / 6.0
        
        # 标准线径规格 (mm²): 1, 1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120
        standard_wire_sizes = [1, 1.5, 2.5, 4, 6, 10, 16, 25, 35, 50, 70, 95, 120, 150, 185, 240]
        recommended_wire_size = min([size for size in standard_wire_sizes if size >= wire_cross_section], default=240)
        
        # 空开规格选择：1.25倍电流的标准规格
        breaker_current = max_current * 1.25
        # 标准空开规格 (A): 16, 20, 25, 32, 40, 50, 63, 80, 100, 125, 160, 200, 225, 250
        standard_breaker_ratings = [16, 20, 25, 32, 40, 50, 63, 80, 100, 125, 160, 200, 225, 250, 315, 400]
        recommended_breaker = min([rating for rating in standard_breaker_ratings if rating >= breaker_current], default=400)
        
        # 根据电压选择绝缘等级
        if battery_voltage <= 48:
            insulation_type = "PVC (300/500V)"
            wire_type = "BV/BVR"
        elif battery_voltage <= 72:
            insulation_type = "PVC (450/750V)"
            wire_type = "BV/BVR"
        elif battery_voltage <= 100:
            insulation_type = "XLPE (0.6/1kV)"
            wire_type = "YJV"
        else:
            insulation_type = "XLPE (1.8/3kV)"
            wire_type = "YJV"
        
        return {
            "max_current_a": round(max_current, 1),
            "wire_size_mm2": recommended_wire_size,
            "wire_type": wire_type,
            "insulation_type": insulation_type,
            "breaker_rating_a": recommended_breaker,
            "breaker_type": "DC" if battery_voltage <= 100 else "AC/DC",
        }
