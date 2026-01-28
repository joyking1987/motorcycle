"""调试版本的Flask应用."""

import os
import sys
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from flask import Flask, render_template, request, jsonify

# 路径配置
PROJECT_ROOT = Path(__file__).parent
TEMPLATES_DIR = PROJECT_ROOT / 'templates'

print(f"项目根目录: {PROJECT_ROOT}")
print(f"模板目录: {TEMPLATES_DIR}")
print(f"模板目录存在: {TEMPLATES_DIR.exists()}")

# 检查index.html是否存在
index_path = TEMPLATES_DIR / 'index.html'
print(f"index.html路径: {index_path}")
print(f"index.html存在: {index_path.exists()}")

# 尝试导入计算器
try:
    from motorcycle_calculator import MotorcycleCalculator
    calc = MotorcycleCalculator()
    print("✓ 计算器导入成功")
except Exception as e:
    print(f"✗ 计算器导入失败: {e}")
    calc = None

# 创建Flask应用
app = Flask(__name__, template_folder=str(TEMPLATES_DIR))

@app.route("/test", methods=["GET"])
def test():
    """测试计算器."""
    try:
        result = calc.match_powertrain(120, 150, 75)
        return jsonify({"success": True, "result": result}), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/", methods=["GET"])
def index():
    """主页."""
    try:
        print("尝试加载index.html...")
        html = render_template("index.html")
        print("✓ index.html加载成功")
        return html
    except Exception as e:
        print(f"✗ 加载失败: {e}")
        return f"<h1>错误</h1><p>{str(e)}</p>", 500

@app.route("/api/calculate", methods=["POST"])
def calculate():
    """计算动力匹配参数."""
    try:
        print(f"接收到请求: {request.content_type}")
        
        if not calc:
            return jsonify({"error": "计算器未初始化"}), 500

        data = request.get_json()
        print(f"JSON数据: {data}")
        
        if not data:
            return jsonify({"error": "没有JSON数据"}), 400

        max_speed = float(data.get("max_speed", 100))
        range_km = float(data.get("range", 100))
        rider_weight = float(data.get("rider_weight", 75))

        print(f"参数: 速度={max_speed}, 续航={range_km}, 重量={rider_weight}")

        # 验证输入
        if max_speed <= 0 or max_speed > 200:
            return jsonify({"error": "最高车速应在1-200 km/h之间"}), 400

        if range_km <= 0 or range_km > 500:
            return jsonify({"error": "续航里程应在1-500 km之间"}), 400

        if rider_weight <= 0 or rider_weight > 200:
            return jsonify({"error": "骑手重量应在1-200 kg之间"}), 400

        # 进行计算
        print("开始计算...")
        result = calc.match_powertrain(max_speed, range_km, rider_weight)
        print(f"✓ 计算完成: {result}")
        
        return jsonify(result), 200

    except ValueError as e:
        print(f"✗ 数值错误: {e}")
        return jsonify({"error": f"数值错误: {str(e)}"}), 400
    except Exception as e:
        print(f"✗ 计算错误: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"计算错误: {str(e)}"}), 500

if __name__ == "__main__":
    print("\n========== 启动Flask调试服务器 ==========")
    app.run(debug=True, host="127.0.0.1", port=5000)
