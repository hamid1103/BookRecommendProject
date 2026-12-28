## The goal is to keep the script, api, model and dockerimage as light as possible
## This helps save costs when hosting the ML model.
import joblib
import os
from flask import Flask, request

# import NLP preprocessing
from preprocessing import preprocess

# load joblib model
jobmodel = joblib.load("model/recommender.joblib")

# check environment variables (port & secret key)
    # Use defaults if incorrect or non-existent
port = os.getenv('PORT', 8080) #Todo: Port verification
secret = os.getenv('SECRET', "pastaN00dl3!")

# TODO: define prediction function
def recommender(text):
    return "Placeholder"

# start flask api
app = Flask(__name__)

# register API route (secured with secret key in auth header)
@app.route("/api/recommend", methods=["POST"])
def recommend():
    if request.method == 'POST':
        # TODO: Authentication security review
        authHeader = request.headers.get('Authorization')
        if authHeader == secret:
            # TODO: Get request body and parse, then return as json
            return recommender(request.json.get("text"))
        else:
            return 401
    else:
        return 405

if __name__ == "__main__":
    app.run(debug=True, port=port,)