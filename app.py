from flask import Flask, render_template, request, jsonify

from src.llm.llm import call_llm

from flask import Flask

app = Flask(
    __name__,
    template_folder="web/templates",
    static_folder="web/static"
)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_input = data.get("message", "")

    if not user_input:
        return jsonify({"error": "Empty message"}), 400

    try:
        response = call_llm(user_input)
        return jsonify({
            "response": response
        })
    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)