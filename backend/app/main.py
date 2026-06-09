from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.connection import engine
from app.database.schema import Base
from app.models.student_db import StudentDB  # noqa: F401 — registers students table on Base metadata
from app.routes.auth import router as auth_router
from app.routes.students import router as students_router
from app.routes.upload import router as upload_router
from app.routes.predictions import router as predictions_router
from app.routes.explanation import router as explanation_router
from app.routes.interventions import router as interventions_router
from app.routes.risk_history import router as risk_history_router
from app.routes.model_metrics import router as model_metrics_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="FAILSAFE API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router,          prefix="/auth",         tags=["auth"])
app.include_router(students_router)
app.include_router(upload_router)
app.include_router(predictions_router)
app.include_router(explanation_router)
app.include_router(interventions_router)
app.include_router(risk_history_router)
app.include_router(model_metrics_router)


@app.get("/")
def home():
    return {"message": "FAILSAFE Backend Running"}
