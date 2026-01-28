"""测试Flask与计算器的整合."""
import sys
sys.path.insert(0, 'src')

from flask import Flask, render_template, request, jsonify
from motorcycle_calculator import MotorcycleCalculator

TEMPLATES_DIR = 'templates'
app = Flask(__name__, template_folder=TEMPLATES_DIR)
calculator = MotorcycleCalculator()

@app.route("/api/calculate", methods=["POST"])
def calculate():
    try:
        data = request.json
        max_speed = float(data.get("max_speed", 100))
        range_km = float(data.get("range", 100))
        rider_weight = float(data.get("rider_weight", 75))
        
        # 可选参数
        motorcycle_weight = data.get("motorcycle_weight")
        motorcycle_weight = float(motorcycle_weight) if motorcycle_weight else None
        
        air_coefficient = data.get("air_coefficient")
        air_coefficient = float(air_coefficient) if air_coefficient else None
        
        rolling_resistance = data.get("rolling_resistance")
        rolling_resistance = float(rolling_resistance) if rolling_resistance else None
        
        motor_efficiency = data.get("motor_efficiency")
        motor_efficiency = float(motor_efficiency) / 100 if motor_efficiency else None
        
        battery_efficiency = data.get("battery_efficiency")
        battery_efficiency = float(battery_efficiency) / 100 if battery_efficiency else None
        
        transmission_efficiency = data.get("transmission_efficiency")
        transmission_efficiency = float(transmission_efficiency) / 100 if transmission_efficiency else None
        
        acceleration_time = float(data.get("acceleration_time", 5.0))
        battery_voltage = float(data.get("battery_voltage", 48))
        
        result = calculator.match_powertrain(
            max_speed,
            range_km,
            rider_weight,
            motorcycle_weight=motorcycle_weight,
            air_coefficient=air_coefficient,
            rolling_resistance=rolling_resistance,
            motor_efficiency=motor_efficiency,
            battery_efficiency=battery_efficiency,
            transmission_efficiency=transmission_efficiency,
            acceleration_time=acceleration_time,
            battery_voltage=battery_voltage,
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# 测试
if __name__ == "__main__":
    with app.test_client() as client:
        print("=" * 60)
        print("测试1: 基本参数")
        print("=" * 60)
        response = client.post('/api/calculate', json={
            'max_speed': 100, 
            'range': 100, 
            'rider_weight': 75
        })
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json
            print(f"电机功率: {data['motor']['power_kw']} kW")
            print(f"电池容量: {data['battery']['capacity_kwh']} kWh")
            print(f"整车重量: {data['summary']['total_weight_kg']} kg")
        else:
            print(f"错误: {response.json}")

        print("\n" + "=" * 60)
        print("测试2: 自定义参数")
        print("=" * 60)
        response = client.post('/api/calculate', json={
            'max_speed': 120,
            'range': 150,
            'rider_weight': 80,
            'motorcycle_weight': 150,
            'air_coefficient': 0.6,
            'rolling_resistance': 0.018,
            'motor_efficiency': 92,
            'battery_efficiency': 96,
            'transmission_efficiency': 96,
            'acceleration_time': 4.0,
            'battery_voltage': 60
        })
        print(f"状态码: {response.status_code}")
        if response.status_code == 200:
            data = response.json
            print(f"电机功率: {data['motor']['power_kw']} kW")
            print(f"电池容量: {data['battery']['capacity_kwh']} kWh")
            print(f"电池电压: {data['battery']['voltage_v']} V")
            print(f"整车重量: {data['summary']['total_weight_kg']} kg")
        else:
            print(f"错误: {response.json}")
    
    print("\n✓ 所有测试完成!")
