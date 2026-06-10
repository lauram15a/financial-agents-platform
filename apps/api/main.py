from fastapi import FastAPI
from src.bootstrap import build_system

app = FastAPI()

executor = build_system()


@app.get("/kyc-risk/{entity_id}")
def run(entity_id: str):

    return executor.run(
        use_case="kyc_risk",
        entity_id=entity_id
    )