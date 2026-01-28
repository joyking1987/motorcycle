"""电动摩托车动力匹配Web应用."""

import os
import sys
from pathlib import Path
from flask import Flask, render_template, request, jsonify

# 获取项目路径
CURRENT_DIR = Path(__file__).parent
PROJECT_ROOT = CURRENT_DIR.parent
TEMPLATES_DIR = PROJECT_ROOT / 'templates'

# 确保可以导入motorcycle_calculator
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

try:
    from motorcycle_calculator import MotorcycleCalculator
    calculator = MotorcycleCalculator()
except ImportError as e:
    print(f"警告: 导入计算器失败 - {e}")
    calculator = None

# 创建Flask应用
app = Flask(
    __name__,
    template_folder=str(TEMPLATES_DIR),
    static_folder=None
)


@app.route("/", methods=["GET"])
def index():
    """主页."""
    try:
        return render_template("index.html")
    except Exception as e:
        return f"<h1>模板错误: {str(e)}</h1>", 500


@app.route("/api/calculate", methods=["POST"])
def calculate_route():
    """计算动力匹配参数."""
    try:
        if not calculator:
            return jsonify({"error": "计算器未初始化"}), 500

        data = request.get_json()
        if not data:
            return jsonify({"error": "没有JSON数据"}), 400

        max_speed = float(data.get("max_speed", 100))
        range_km = float(data.get("range", 100))
        rider_weight = float(data.get("rider_weight", 75))
        
        # 获取可选参数
        motorcycle_weight = float(data.get("motorcycle_weight", 120)) if data.get("motorcycle_weight") else None
        motor_type = data.get("motor_type", "mid")
        battery_voltage = float(data.get("battery_voltage", 72)) if data.get("battery_voltage") else 72
        front_wheel_size = float(data.get("front_wheel_size", 17)) if data.get("front_wheel_size") else 17
        rear_wheel_size = float(data.get("rear_wheel_size", 17)) if data.get("rear_wheel_size") else 17
        wheelbase = float(data.get("wheelbase")) if data.get("wheelbase") else None
        body_length = float(data.get("body_length")) if data.get("body_length") else None
        body_width = float(data.get("body_width")) if data.get("body_width") else None
        body_height = float(data.get("body_height")) if data.get("body_height") else None
        seat_height = float(data.get("seat_height")) if data.get("seat_height") else None
        ground_clearance = float(data.get("ground_clearance")) if data.get("ground_clearance") else None

        # 验证输入
        if max_speed <= 0 or max_speed > 200:
            return jsonify({"error": "最高车速应在1-200 km/h之间"}), 400

        if range_km <= 0 or range_km > 500:
            return jsonify({"error": "续航里程应在1-500 km之间"}), 400

        if rider_weight <= 0 or rider_weight > 200:
            return jsonify({"error": "骑手重量应在1-200 kg之间"}), 400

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
        
        return jsonify(result), 200

    except ValueError as e:
        return jsonify({"error": f"数值错误: {str(e)}"}), 400
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"计算错误: {str(e)}"}), 500


@app.errorhandler(404)
def not_found(error):
    """处理404错误."""
    return jsonify({"error": "路径未找到"}), 404


@app.errorhandler(500)
def internal_error(error):
    """处理500错误."""
    return jsonify({"error": "内部服务器错误"}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5001)
