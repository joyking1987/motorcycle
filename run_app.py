"""精简版电动摩托车应用."""
import sys
import traceback
from pathlib import Path

# 配置路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from flask import Flask, render_template, request, jsonify

# 导入计算器
from motorcycle_calculator import MotorcycleCalculator

# 创建Flask应用
TEMPLATES_DIR = Path(__file__).parent / 'templates'
app = Flask(__name__, template_folder=str(TEMPLATES_DIR))

# 初始化计算器
calculator = MotorcycleCalculator()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/calculate", methods=["POST"])
def calculate():
    try:
        print("[API] 收到请求")
        data = request.json
        print(f"[API] 数据: {data}")
        
        if not data:
            print("[API] 错误: 无数据")
            return jsonify({"error": "没有数据"}), 400

        # 必填参数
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
        
        print(f"[API] 参数: speed={max_speed}, range={range_km}, weight={rider_weight}")

        # 验证输入
        if not (0 < max_speed <= 200):
            print("[API] 错误: 车速超出范围")
            return jsonify({"error": "最高车速应在1-200 km/h之间"}), 400
        if not (0 < range_km <= 500):
            print("[API] 错误: 续航超出范围")
            return jsonify({"error": "续航里程应在1-500 km之间"}), 400
        if not (0 < rider_weight <= 200):
            print("[API] 错误: 体重超出范围")
            return jsonify({"error": "骑手重量应在1-200 kg之间"}), 400

        # 计算
        print("[API] 开始计算...")
        
        # 新增参数
        motor_type = data.get("motor_type", "mid")
        front_wheel_size = float(data.get("front_wheel_size", 17))
        rear_wheel_size = float(data.get("rear_wheel_size", 17))
        
        # 车身尺寸参数
        wheelbase = float(data.get("wheelbase")) if data.get("wheelbase") else None
        body_length = float(data.get("body_length")) if data.get("body_length") else None
        body_width = float(data.get("body_width")) if data.get("body_width") else None
        body_height = float(data.get("body_height")) if data.get("body_height") else None
        seat_height = float(data.get("seat_height")) if data.get("seat_height") else None
        ground_clearance = float(data.get("ground_clearance")) if data.get("ground_clearance") else None
        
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
            motor_type=motor_type,
            front_wheel_size=front_wheel_size,
            rear_wheel_size=rear_wheel_size,
            wheelbase=wheelbase,
            body_length=body_length,
            body_width=body_width,
            body_height=body_height,
            seat_height=seat_height,
            ground_clearance=ground_clearance,
        )
        
        print(f"[API] 计算完成: {result}")
        return jsonify(result)

    except Exception as e:
        print(f"[API] 异常: {e}")
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    import os
    port = int(os.environ.get('PORT', 8150))
    print(f"启动应用...")
    try:
        from waitress import serve
        print(f"Serving on http://127.0.0.1:{port}")
        serve(app, host='127.0.0.1', port=port, _quiet=True)
    except Exception as e:
        print(f"错误: {e}")
        app.run(debug=False, host='127.0.0.1', port=port, use_reloader=False)
