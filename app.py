from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

UNITS = {
    "length": {
        "label": "길이",
        "base": "m",
        "units": {"mm": 0.001, "cm": 0.01, "m": 1, "km": 1000, "in": 0.0254, "ft": 0.3048},
    },
    "weight": {
        "label": "무게",
        "base": "g",
        "units": {"mg": 0.001, "g": 1, "kg": 1000, "t": 1_000_000, "oz": 28.349523125, "lb": 453.59237},
    },
    "temperature": {
        "label": "온도",
        "units": {"c": "섭씨 (°C)", "f": "화씨 (°F)", "k": "켈빈 (K)"},
    },
}


def convert_temperature(value, from_unit, to_unit):
    celsius = {"c": value, "f": (value - 32) * 5 / 9, "k": value - 273.15}[from_unit]
    return {"c": celsius, "f": celsius * 9 / 5 + 32, "k": celsius + 273.15}[to_unit]


@app.route("/")
def index():
    return render_template("index.html", unit_data=UNITS)


@app.post("/convert")
def convert():
    data = request.get_json(silent=True) or {}
    category = data.get("category")
    from_unit = data.get("from_unit")
    to_unit = data.get("to_unit")

    try:
        value = float(data.get("value"))
    except (TypeError, ValueError):
        return jsonify(error="숫자로 된 값을 입력해 주세요."), 400

    if category not in UNITS:
        return jsonify(error="지원하지 않는 단위 종류입니다."), 400

    config = UNITS[category]
    if from_unit not in config["units"] or to_unit not in config["units"]:
        return jsonify(error="지원하지 않는 단위입니다."), 400

    if category == "temperature":
        result = convert_temperature(value, from_unit, to_unit)
    else:
        result = value * config["units"][from_unit] / config["units"][to_unit]

    return jsonify(result=result)


if __name__ == "__main__":
    app.run(debug=True)
